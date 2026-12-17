# Using a contract with any AI model

The contracts do not depend on any particular AI company, model or programming language. This page shows the general pattern for running one workflow yourself. It is written for developers and volunteer technologists helping a nonprofit.

> This repository does not include a finished runner. The steps below are the pattern a runner follows. Test with synthetic or properly consented documents first, and keep a person reviewing every result.

## 1. Pick a contract

```bash
python tools/commons.py list pantry
python tools/commons.py show WF-001
```

## 2. Get the instructions and the schema

```bash
python tools/commons.py prompt WF-001 > wf001-prompt.txt
```

The output has two parts:

- **Instructions** assembled from the contract's `directiveBindings`: the task, field-by-field guidance, the "never" rules and a synthetic worked example.
- **The JSON Schema** the answer must match.

Many model interfaces, including several that run open-weight models on your own computer, accept a JSON Schema as a "structured output" or "response format" setting. If yours does, pass the schema there. If it does not, include the schema in the prompt and ask for JSON only. Some interfaces support only part of JSON Schema; if one rejects a keyword such as `format` or `$id`, remove that keyword from the copy you send, and keep the full schema for checking the answer in step 4.

## 3. Send the document text and the instructions to your model

A sketch in Python. `call_your_model` stands for whatever library you use; it is not a real function in this repository.

```python
import json
import subprocess

contract_id = "npo-wf001-pantry-multilingual-triage-v1"
prompt_text = subprocess.run(
    ["python", "tools/commons.py", "prompt", contract_id],
    capture_output=True, text=True, check=True,
).stdout
instructions, schema_text = prompt_text.split("===== JSON SCHEMA", 1)
schema = json.loads(schema_text.split("\n", 1)[1])

document_text = open("intake-form.txt", encoding="utf-8").read()   # text from the client's form

answer = call_your_model(
    system=instructions,
    user=document_text,
    json_schema=schema,      # if your model interface supports structured output
)
record = json.loads(answer)
```

For long packets, use the contract's `facetTaxonomy` search hints to send only the relevant pages. See [Contract format](contract-format.md#facettaxonomy-where-to-look).

**Privacy before you send anything:** if the model runs on someone else's servers, check the contract's privacy labels (`neo4jMappingSpec[].piiClassification`) and your organization's obligations first. Remove or mask identifiers the model does not need, such as Social Security numbers, phone numbers and account numbers. Running a model on your own computer keeps the documents on your own computer. See [Safety and privacy](safety-and-privacy.md).

## 4. Check the answer

Save the model's answer to a file and check it against the contract's schema and rules:

```bash
python tools/commons.py validate WF-001 answer.json
```

Or in your own Python code:

```python
from jsonschema import Draft202012Validator, FormatChecker
from tools.commons import find_contract
from tools.rule_expressions import evaluate_rules

_pack, contract = find_contract("WF-001")

errors = list(Draft202012Validator(contract["jsonSchema"], format_checker=FormatChecker()).iter_errors(record))
rule_results = evaluate_rules(contract, record)
problems = [r for r in rule_results if not r["passed"]]
```

A failed check is not the end of the line. It is something for the reviewer to see first.

## 5. Show the result to a person

Use the contract's `workbenchSectionLayout` to group the fields on the review screen, show the `remediationHint` of any failed rule, and keep the source document next to the fields so the reviewer can see where each value came from. The person approves, corrects, or sends the case back for more information. Only then should the record be used.

## Adapting a contract for your organization

- Copy the contract, give it a new `contractId` (for example with your organization's prefix) and change what you need: an extra field, a local program code, a stricter rule.
- Keep the "never" rules unless you have a strong reason, and document the reason if you remove one.
- Run `python tools/commons.py check` on your copy to make sure the examples still pass.
- If your change would help others, please propose it here. See [CONTRIBUTING.md](../CONTRIBUTING.md).
