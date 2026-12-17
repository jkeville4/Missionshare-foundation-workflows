# Contributing

Thank you for helping. This project exists to make nonprofit paperwork safer and lighter for the people doing it, so the most useful contributions come from people who know that work: caseworkers, intake staff, grants and finance managers, program directors, legal aid and health staff, and the volunteers and developers who support them.

Everyone taking part agrees to the [Code of Conduct](CODE_OF_CONDUCT.md).

## Never include real personal data

Do not put any real client, donor, volunteer or staff information in an issue, a comment, an example or a pull request: no names, addresses, case numbers, dates of birth, income figures or document images from real cases. Use made-up examples. If you see real personal data anywhere in this repository, report it privately as described in [SECURITY.md](SECURITY.md) instead of opening a public issue.

## Ways to help without writing code

- **Correct a workflow.** Use the "Correct a workflow" issue form. Tell us the workflow number (for example WF-012), what is wrong, and how it works in your program or under the current rules. A link to the official rule or form helps.
- **Propose a workflow.** Use the "Propose a new workflow" issue form. Describe the paperwork, who does it today, how long it takes, and what must never be automated.
- **Review safeguards.** Read the "never" rules for workflows in your field (see the [catalog](docs/catalog/README.md)) and tell us what is missing.
- **Improve the documentation.** If something was hard to understand, say so in an issue, or suggest new wording.

## Changing the files

### Setting up

```bash
git clone https://github.com/<owner>/Missionshare-Foundation-Workflows.git
cd Missionshare-Foundation-Workflows
python -m pip install jsonschema
python tools/commons.py verify
python tools/commons.py check
python -m unittest discover -s tests
```

All of these should pass before and after your change.

### Documentation and tools

Edit the files and open a pull request. Do not edit `docs/catalog/` by hand: it is generated. After changing `tools/commons.py` or a release, run:

```bash
python tools/commons.py catalog
```

### Contracts

Published release folders under `release/` never change, so their checksums stay valid. A contract change goes into the next release instead:

1. Open an issue first to agree on the change.
2. In your pull request, describe the change in the contract's own terms: which fields, rules, "never" rules or examples change, and why.
3. Keep the conventions in [docs/contract-format.md](docs/contract-format.md): money in micros, dates as `YYYY-MM-DD`, `additionalProperties: false`, a privacy label on every field, and every field on the review screen.
4. Every contract must keep at least one "never" rule. Removing or weakening one needs a clear reason in the pull request.
5. Worked examples must be synthetic and must pass the contract's own schema and rules.

The maintainers then build the next release folder with new checksums and a `CHANGELOG.md` entry. See [docs/releases-and-checksums.md](docs/releases-and-checksums.md).

### Pull request checklist

- [ ] No real personal data anywhere in the change.
- [ ] `python tools/commons.py verify` and `python tools/commons.py check` pass.
- [ ] `python -m unittest discover -s tests` passes.
- [ ] `python tools/commons.py catalog --check` passes (run `catalog` to regenerate).
- [ ] The description explains the change for a non-programmer reviewer.

## AI-assisted contributions

You may use AI tools to help draft a contribution. You are responsible for it: check every line, make sure it is accurate, and say in the pull request that AI tools helped.

## License of contributions

This project is licensed under the [Apache License 2.0](LICENSE). Unless you say otherwise, any contribution you submit is licensed under the same terms, as section 5 of the License describes. Only submit work you have the right to share.

## Questions

Open an issue. There is no question too basic.
