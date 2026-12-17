# Examples

Synthetic (made-up) records for trying the tools. None of them is about a real person.

| File | What it shows |
| --- | --- |
| `wf001-pantry-intake.sample.json` | A record that passes WF-001's schema and rules |
| `wf001-pantry-intake.invalid.sample.json` | A record with two problems: a dietary code the contract does not allow (`VEGAN`) and a household of zero people |

```bash
python tools/commons.py validate WF-001 examples/wf001-pantry-intake.sample.json
python tools/commons.py validate WF-001 examples/wf001-pantry-intake.invalid.sample.json
```

The second command reports both problems and exits with an error. Each contract's worked examples are another source of samples: `python tools/commons.py show <contractId>` and the pack files include them.
