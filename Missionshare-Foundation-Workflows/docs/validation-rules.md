# Validation rules

Each contract has one or more validation rules. A rule is a short expression that must be true for a record to pass. The release has 186 rules; `python tools/commons.py validate` evaluates them, and [`tools/rule_expressions.py`](../tools/rule_expressions.py) is a small, dependency-free evaluator you can copy into your own project.

```text
attr.householdMemberCount >= 1 && attr.reportedMonthlyIncomeMicros >= 0
(!attr.hasSevereAllergyProtocol || attr.epipenOrInhalerOnSite == true)
attr.cumulativeReleasedMicros <= attr.awardedAmountMicros
attr.mandatedReporterTrainingDate <= attr.launchDate
length(attr.requestedLanguageCode) >= 2 && length(attr.requestedLanguageCode) <= 3
```

## Syntax

| Element | Written as | Notes |
| --- | --- | --- |
| A field of the record | `attr.fieldName` | Field names come from the contract's `jsonSchema` |
| Numbers | `1`, `-60`, `0.5` | Whole numbers are exact, so money in micros never rounds |
| Text | `'text'` or `"text"` | |
| True and false | `true`, `false` | |
| Comparison | `==`, `===`, `!=`, `!==`, `<`, `<=`, `>`, `>=` | `==` and `===` mean the same thing |
| Logic | `&&` (and), `\|\|` (or), `!` (not), parentheses | |
| Arithmetic | `+`, `-`, `*` | There is no division; ratio checks are written as multiplications so no rounding rule is implied |
| Helpers | `length(x)`, `isDefined(x)`, `countDefined(a, b, ...)`, `abs(x)`, `addMonths(date, n)` | Only `length` is used in release 1.2.1 |

The evaluator never runs arbitrary code. Anything outside this list is a syntax error.

## How values are compared

- **Numbers** compare as numbers. Text that looks like a number (`"42"`, `"-3.5"`) is treated as a number too.
- **Other text** compares character by character, which is why dates written as `YYYY-MM-DD` compare correctly (`"2026-01-31" < "2026-02-01"`).
- **True and false** are only equal to themselves: `attr.flag == true` is false when the field holds the text `"true"` or the number `1`.
- **A missing field** never satisfies `<`, `<=`, `>` or `>=`, so a rule that needs a field fails when the field is absent. Use `isDefined(attr.x)` to make a check depend on whether a field was filled in.
- **Arithmetic** with a missing or non-numeric value gives `0`.
- `length(x)` is the number of characters in a text value, and `0` for anything else.
- `addMonths("2026-01-31", 1)` gives `"2026-02-28"`: the same day n months later, held to the last day of a shorter month.

## Severity

- `ERROR`: the record should not move forward until the problem is fixed. 185 of the 186 rules are errors.
- `WARNING`: the record can move forward, but a person should look. One rule is a warning.

Every rule has a `remediationHint` that tells the reviewer what to check, for example "Confirm at least one household member and non-negative monthly income micros."

## Writing a new rule

1. Name only fields that exist in the contract's schema, and list them in `involvedAttributes`. `python tools/commons.py check` fails if a rule names an unknown field.
2. Use `length(attr.key)`, not `attr.key.length`. The second form is read as a field literally named `key.length`, which does not exist, so the rule would always fail.
3. Make sure every worked example in the contract still passes. `python tools/commons.py check` tests this.
4. Write the `description` and `remediationHint` for the person who will see them on a review screen, not for a programmer.

## Matching the reference evaluator

The rules were written for the evaluator in MissionShare's own runtime. `tools/rule_expressions.py` follows the same rules for comparisons, missing fields and arithmetic, and the unit tests in [`tests/`](../tests/) cover those cases. If you find an expression where the two disagree, please open an issue.
