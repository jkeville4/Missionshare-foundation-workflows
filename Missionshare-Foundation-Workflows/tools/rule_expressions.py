# Copyright 2026 MissionShare Foundation and MissionShare Corporation
# SPDX-License-Identifier: Apache-2.0
"""Evaluate the `validationRules[].expression` strings used in the workflow contracts.

The expressions use a small, safe syntax (no `eval`). A rule passes when its expression is
true for a record. See docs/validation-rules.md for the full description.

    attr.householdMemberCount >= 1 && attr.reportedMonthlyIncomeMicros >= 0
    (!attr.hasSevereAllergyProtocol || attr.epipenOrInhalerOnSite == true)
    length(attr.campaignId) >= 3

Supported:
  * values:      attr.<fieldName>, numbers (12, -60, 0.5), 'text' or "text", true, false
  * comparison:  ==  ===  !=  !==  <  <=  >  >=   (== and === mean the same thing)
  * logic:       &&  ||  !   and parentheses
  * arithmetic:  +  -  *     (there is no division)
  * helpers:     length(x), isDefined(x), countDefined(a, b, ...), abs(x), addMonths(date, n)

Behaviour matches the reference evaluator used to build the release:
  * Whole numbers are exact (Python int), so money in micros never rounds.
  * Text that looks like a whole or decimal number is compared as a number.
  * Other text compares as text, so YYYY-MM-DD dates compare correctly.
  * A missing field never satisfies <, <=, > or >=, so a rule that needs it fails.
  * Arithmetic with a missing or non-numeric value gives 0.
"""
from __future__ import annotations

import calendar
import math
import re

__all__ = ["RuleSyntaxError", "evaluate", "evaluate_rules"]


class RuleSyntaxError(ValueError):
    """The expression is not valid rule syntax."""


class _Missing:
    """Stands for a field that is not in the record (JavaScript `undefined`)."""

    def __repr__(self):  # pragma: no cover - debugging aid
        return "MISSING"

    def __bool__(self):
        return False


MISSING = _Missing()

_INT_TEXT = re.compile(r"^-?\d+$")
_DEC_TEXT = re.compile(r"^-?\d+\.\d+$")
_DATE_PREFIX = re.compile(r"^(\d{4})-(\d{2})-(\d{2})")

_THREE = ("===", "!==")
_TWO = ("&&", "||", "<=", ">=", "==", "!=")
_ONE = ("!", "<", ">", "+", "-", "*")
_COMPARISONS = ("<=", ">=", "<", ">", "===", "!==", "==", "!=")


def _tokenize(expr: str):
    tokens = []
    i = 0
    n = len(expr)
    while i < n:
        ch = expr[i]
        if ch.isspace():
            i += 1
            continue
        if expr[i:i + 3] in _THREE:
            tokens.append(("OP", expr[i:i + 3]))
            i += 3
            continue
        if expr[i:i + 2] in _TWO:
            tokens.append(("OP", expr[i:i + 2]))
            i += 2
            continue
        if ch in _ONE:
            prev = tokens[-1] if tokens else None
            starts_number = ch == "-" and i + 1 < n and expr[i + 1].isdigit()
            if starts_number and (prev is None or prev[0] in ("OP", "LPAREN", "COMMA")):
                end = i + 1
                while end < n and (expr[end].isdigit() or expr[end] == "."):
                    end += 1
                tokens.append(("NUMBER", expr[i:end]))
                i = end
                continue
            tokens.append(("OP", ch))
            i += 1
            continue
        if ch == "(":
            tokens.append(("LPAREN", None))
            i += 1
            continue
        if ch == ")":
            tokens.append(("RPAREN", None))
            i += 1
            continue
        if ch == ",":
            tokens.append(("COMMA", None))
            i += 1
            continue
        if ch in ("'", '"'):
            end = i + 1
            acc = []
            while end < n and expr[end] != ch:
                if expr[end] == "\\" and end + 1 < n:
                    acc.append(expr[end + 1])
                    end += 2
                else:
                    acc.append(expr[end])
                    end += 1
            if end >= n:
                raise RuleSyntaxError(f"Unterminated text in rule {expr!r}.")
            tokens.append(("STRING", "".join(acc)))
            i = end + 1
            continue
        if ch.isdigit():
            end = i
            while end < n and (expr[end].isdigit() or expr[end] == "."):
                end += 1
            tokens.append(("NUMBER", expr[i:end]))
            i = end
            continue
        if ch.isalpha() or ch == "_":
            end = i
            while end < n and (expr[end].isalnum() or expr[end] in "_."):
                end += 1
            word = expr[i:end]
            if word == "true":
                tokens.append(("BOOLEAN", True))
            elif word == "false":
                tokens.append(("BOOLEAN", False))
            elif word.startswith("attr."):
                tokens.append(("ATTR", word[len("attr."):]))
            else:
                tokens.append(("IDENT", word))
            i = end
            continue
        raise RuleSyntaxError(f"Unexpected character {ch!r} at offset {i} in rule {expr!r}.")
    tokens.append(("EOF", None))
    return tokens


def _as_number(value):
    """Return an int or float for numeric values and numeric-looking text, else None."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return value
    if isinstance(value, str):
        text = value.strip()
        if _INT_TEXT.match(text):
            return int(text)
        if _DEC_TEXT.match(text):
            return float(text)
    return None


def _same(left, right):
    """Strict equality in the JavaScript sense: same kind of value and same value."""
    if left is MISSING or right is MISSING:
        return left is right
    if left is None or right is None:
        return left is right
    if isinstance(left, bool) or isinstance(right, bool):
        return isinstance(left, bool) and isinstance(right, bool) and left == right
    return type(left) is type(right) and left == right


def _compare(left, right, op):
    num_left = _as_number(left)
    num_right = _as_number(right)
    if num_left is not None and num_right is not None:
        cmp = (num_left > num_right) - (num_left < num_right)
    elif isinstance(left, str) and isinstance(right, str):
        cmp = (left > right) - (left < right)
    else:
        if op in ("==", "==="):
            return _same(left, right)
        if op in ("!=", "!=="):
            return not _same(left, right)
        return False
    return {
        "<": cmp < 0,
        "<=": cmp <= 0,
        ">": cmp > 0,
        ">=": cmp >= 0,
        "==": cmp == 0,
        "===": cmp == 0,
        "!=": cmp != 0,
        "!==": cmp != 0,
    }[op]


def _is_defined(value):
    return value is not MISSING and value is not None and value != ""


def _add_months(date_value, months_value):
    if not isinstance(date_value, str):
        return MISSING
    match = _DATE_PREFIX.match(date_value.strip())
    months = _as_number(months_value)
    if match is None or months is None or (isinstance(months, float) and not months.is_integer()):
        return MISSING
    year, month, day = (int(g) for g in match.groups())
    if not 1 <= month <= 12 or not 1 <= day <= 31:
        return MISSING
    total = year * 12 + (month - 1) + int(months)
    new_year, new_month0 = divmod(total, 12)
    last_day = calendar.monthrange(new_year, new_month0 + 1)[1]
    return f"{new_year:04d}-{new_month0 + 1:02d}-{min(day, last_day):02d}"


def _helper(name, args):
    first = args[0] if args else MISSING
    if name == "isDefined":
        return _is_defined(first)
    if name == "length":
        return len(first) if isinstance(first, str) else 0
    if name == "abs":
        number = _as_number(first)
        return abs(number) if number is not None else 0
    if name == "countDefined":
        return sum(1 for a in args if _is_defined(a))
    if name == "addMonths":
        return _add_months(first, args[1] if len(args) > 1 else MISSING)
    raise RuleSyntaxError(f"Unsupported helper function {name!r}.")


class _Parser:
    def __init__(self, tokens, record):
        self.tokens = tokens
        self.pos = 0
        self.record = record

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else ("EOF", None)

    def take(self):
        token = self.peek()
        self.pos += 1
        return token

    def root(self):
        value = self.or_()
        if self.peek()[0] != "EOF":
            raise RuleSyntaxError(f"Unexpected trailing {self.peek()[0]} in rule.")
        return bool(value)

    def or_(self):
        left = self.and_()
        while self.peek() == ("OP", "||"):
            self.take()
            right = self.and_()
            left = bool(left) or bool(right)
        return left

    def and_(self):
        left = self.comparison()
        while self.peek() == ("OP", "&&"):
            self.take()
            right = self.comparison()
            left = bool(left) and bool(right)
        return left

    def comparison(self):
        left = self.additive()
        kind, op = self.peek()
        if kind == "OP" and op in _COMPARISONS:
            self.take()
            right = self.additive()
            return _compare(left, right, op)
        return left

    def additive(self):
        left = self.multiplicative()
        while self.peek() in (("OP", "+"), ("OP", "-")):
            op = self.take()[1]
            right = self.multiplicative()
            a, b = _as_number(left), _as_number(right)
            if a is None or b is None:
                left = 0
            else:
                if isinstance(a, int) or isinstance(b, int):
                    a = a if isinstance(a, int) else math.floor(a + 0.5)
                    b = b if isinstance(b, int) else math.floor(b + 0.5)
                left = a + b if op == "+" else a - b
        return left

    def multiplicative(self):
        left = self.unary()
        while self.peek() == ("OP", "*"):
            self.take()
            right = self.unary()
            a, b = _as_number(left), _as_number(right)
            if a is None or b is None:
                left = 0
            elif float(a).is_integer() and float(b).is_integer():
                left = int(a) * int(b)
            else:
                left = float(a) * float(b)
        return left

    def unary(self):
        if self.peek() == ("OP", "!"):
            self.take()
            return not bool(self.unary())
        return self.primary()

    def primary(self):
        kind, value = self.take()
        if kind == "NUMBER":
            return float(value) if "." in value else int(value)
        if kind in ("STRING", "BOOLEAN"):
            return value
        if kind == "ATTR":
            raw = self.record.get(value, MISSING) if isinstance(self.record, dict) else MISSING
            if isinstance(raw, dict) and "value" in raw:
                return raw["value"]
            return raw
        if kind == "IDENT":
            if self.take()[0] != "LPAREN":
                raise RuleSyntaxError(f"Expected '(' after {value!r}.")
            args = []
            if self.peek()[0] != "RPAREN":
                args.append(self.or_())
                while self.peek()[0] == "COMMA":
                    self.take()
                    args.append(self.or_())
            if self.take()[0] != "RPAREN":
                raise RuleSyntaxError(f"Expected ')' after the arguments of {value!r}.")
            return _helper(value, args)
        if kind == "LPAREN":
            inner = self.or_()
            if self.take()[0] != "RPAREN":
                raise RuleSyntaxError("Unclosed '(' in rule.")
            return inner
        raise RuleSyntaxError(f"Unexpected {kind} in rule.")


def evaluate(expression: str, record: dict) -> bool:
    """Return True when `expression` holds for `record` (a dict of field values)."""
    return _Parser(_tokenize(expression), record).root()


def evaluate_rules(contract: dict, record: dict):
    """Check every validation rule of a contract. Returns a list of result dicts."""
    results = []
    for rule in contract.get("validationRules", []):
        results.append({
            "ruleId": rule["ruleId"],
            "name": rule["name"],
            "severity": rule["severity"],
            "passed": evaluate(rule["expression"], record),
            "description": rule.get("description", ""),
            "remediationHint": rule.get("remediationHint", ""),
        })
    return results
