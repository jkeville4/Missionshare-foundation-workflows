# Copyright 2026 MissionShare Foundation and MissionShare Corporation
# SPDX-License-Identifier: Apache-2.0
"""Unit tests for tools/rule_expressions.py. Run: python -m unittest discover -s tests"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
from rule_expressions import RuleSyntaxError, evaluate, evaluate_rules  # noqa: E402


class ComparisonTests(unittest.TestCase):
    def test_numbers(self):
        self.assertTrue(evaluate("attr.n >= 1", {"n": 1}))
        self.assertFalse(evaluate("attr.n >= 1", {"n": 0}))
        self.assertTrue(evaluate("attr.t >= -60", {"t": -60}))

    def test_large_micros_stay_exact(self):
        big = 9_007_199_254_740_993  # above the largest exact float
        self.assertTrue(evaluate("attr.a == attr.b + 1", {"a": big, "b": big - 1}))
        self.assertFalse(evaluate("attr.a == attr.b", {"a": big, "b": big - 1}))

    def test_numeric_text_compares_as_number(self):
        self.assertTrue(evaluate("attr.n > 9", {"n": "10"}))

    def test_dates_compare_as_text(self):
        self.assertTrue(evaluate("attr.a <= attr.b", {"a": "2026-01-31", "b": "2026-02-01"}))
        self.assertFalse(evaluate("attr.a <= attr.b", {"a": "2026-03-01", "b": "2026-02-01"}))

    def test_double_and_triple_equals_match(self):
        record = {"flag": True}
        self.assertTrue(evaluate("attr.flag == true", record))
        self.assertTrue(evaluate("attr.flag === true", record))
        self.assertFalse(evaluate("attr.flag != true", record))

    def test_booleans_are_strict(self):
        self.assertFalse(evaluate("attr.flag == true", {"flag": "true"}))
        self.assertFalse(evaluate("attr.flag == true", {"flag": 1}))
        self.assertFalse(evaluate("attr.n == 1", {"n": True}))

    def test_missing_field_fails_ordering(self):
        self.assertFalse(evaluate("attr.n >= 0", {}))
        self.assertFalse(evaluate("attr.n < 0", {}))
        self.assertFalse(evaluate("attr.flag == true", {}))

    def test_wrapped_values(self):
        self.assertTrue(evaluate("attr.n >= 1", {"n": {"value": 2, "confidence": 0.9}}))


class LogicAndArithmeticTests(unittest.TestCase):
    def test_and_or_not_parentheses(self):
        rule = "attr.n >= 1 && (!attr.severe || attr.epipen == true)"
        self.assertTrue(evaluate(rule, {"n": 2, "severe": False}))
        self.assertTrue(evaluate(rule, {"n": 2, "severe": True, "epipen": True}))
        self.assertFalse(evaluate(rule, {"n": 2, "severe": True, "epipen": False}))
        self.assertFalse(evaluate(rule, {"n": 0, "severe": False}))

    def test_arithmetic(self):
        self.assertTrue(evaluate("attr.total >= attr.a + attr.b", {"total": 5, "a": 2, "b": 3}))
        self.assertTrue(evaluate("attr.a * 2 == 6", {"a": 3}))
        self.assertTrue(evaluate("attr.a - attr.b == -1", {"a": 2, "b": 3}))

    def test_arithmetic_with_missing_value_is_zero(self):
        self.assertTrue(evaluate("attr.a + attr.missing == 0", {"a": "not a number"}))


class HelperTests(unittest.TestCase):
    def test_length(self):
        self.assertTrue(evaluate("length(attr.code) >= 2 && length(attr.code) <= 3", {"code": "ES"}))
        self.assertFalse(evaluate("length(attr.code) >= 2", {"code": 12}))
        self.assertFalse(evaluate("attr.code.length >= 2", {"code": "ES"}))  # wrong form: always fails

    def test_is_defined_and_count_defined(self):
        self.assertTrue(evaluate("isDefined(attr.a)", {"a": 0}))
        self.assertFalse(evaluate("isDefined(attr.a)", {"a": ""}))
        self.assertFalse(evaluate("isDefined(attr.a)", {"a": None}))
        self.assertTrue(evaluate("countDefined(attr.a, attr.b, attr.c) == 2", {"a": 1, "b": "x"}))

    def test_abs(self):
        self.assertTrue(evaluate("abs(attr.d) <= 5", {"d": -5}))

    def test_add_months_holds_to_month_end(self):
        self.assertTrue(evaluate("addMonths(attr.d, 1) == '2026-02-28'", {"d": "2026-01-31"}))
        self.assertTrue(evaluate("addMonths(attr.d, 1) == '2028-02-29'", {"d": "2028-01-31"}))
        self.assertTrue(evaluate("addMonths(attr.d, -1) == '2025-12-15'", {"d": "2026-01-15"}))
        self.assertFalse(evaluate("addMonths(attr.d, 1) >= '2000-01-01'", {"d": "not a date"}))


class SyntaxTests(unittest.TestCase):
    def test_rejects_unknown_characters_and_helpers(self):
        with self.assertRaises(RuleSyntaxError):
            evaluate("attr.a ; attr.b", {})
        with self.assertRaises(RuleSyntaxError):
            evaluate("__import__('os')", {})
        with self.assertRaises(RuleSyntaxError):
            evaluate("(attr.a >= 1", {"a": 1})
        with self.assertRaises(RuleSyntaxError):
            evaluate("attr.a >= 1 attr.b", {"a": 1})

    def test_evaluate_rules_reports_each_rule(self):
        contract = {"validationRules": [
            {"ruleId": "r1", "name": "one", "severity": "ERROR", "expression": "attr.n >= 1"},
            {"ruleId": "r2", "name": "two", "severity": "WARNING", "expression": "attr.n <= 5"},
        ]}
        results = evaluate_rules(contract, {"n": 9})
        self.assertEqual([r["passed"] for r in results], [True, False])


if __name__ == "__main__":
    unittest.main()
