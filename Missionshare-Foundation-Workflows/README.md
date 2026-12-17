# MissionShare Foundation Workflows

Open, human-supervised AI workflows for nonprofits: food pantries, housing and shelter programs, workforce and youth programs, health clinics and legal aid, and the grant reports and compliance paperwork that keep them funded.

Each workflow is a plain JSON **contract**. It says which documents to read, which fields to fill in, which checks to run, what the AI step must never do on its own, and how a staff member reviews the result. Any organization can read these contracts, adapt them, and use them with its own tools and its own choice of AI model, including models it runs on its own computers.

> **Status, December 2026.** These are pre-release specifications. They have been checked against synthetic (made-up) documents only and have not yet been used by a charity with real clients. This repository contains no customer, client or beneficiary data, and it does not include the software that runs the workflows. MissionShare Foundation, which stewards this work, is being formed and is not tax-exempt.

## At a glance

| | |
| --- | --- |
| Workflows | 176 numbered workflows (WF-001 to WF-176), plus one starter contract in each pack: 180 contracts |
| Packs | 4: intake, grants and reporting, community outreach, affordable housing |
| Built-in safeguards | 186 automatic validation rules and 241 "never" rules for the AI step |
| Format | [JSON Schema](https://json-schema.org/) (draft 2020-12) plus plain JSON, readable in any language |
| Tools | A small Python command-line tool, standard library only (`jsonschema` for two commands) |
| Current release | [1.2.1](release/1.2.1/), with SHA-256 checksums for every file |
| License | [Apache License 2.0](LICENSE) |

## Why this exists

Small human-service nonprofits spend hours re-typing intake forms, checking paperwork and assembling grant reports while the people they serve wait. Most AI tools that could help are sold per seat, run in someone else's cloud, and do not show how they decide. This project takes the opposite approach:

- **People decide.** The workflows prepare summaries, checklists and drafts for staff. Consequential decisions, such as whether someone gets food, shelter, a referral or a filing, stay with a person.
- **Everything is inspectable.** Every field, allowed value, check, model instruction and review screen is in the open files. Nothing is hidden in a service.
- **No lock-in.** The contracts are standard JSON Schema and plain JSON, so they work with any programming language and any AI model.
- **Free to reuse.** Apache-2.0 lets anyone use, change and share the work, including inside other products, as long as the license and notices are kept.

## How a workflow runs

The contracts describe each step below. A program that follows them, whether it is your own script, a nonprofit's case management system or a hosted service, does the work.

```mermaid
flowchart LR
    A["Document packet<br/>(forms, letters, receipts)"] --> B["Find the relevant pages<br/>facetTaxonomy"]
    B --> C["AI step fills in fields<br/>directiveBindings + jsonSchema"]
    C --> D["Automatic checks<br/>validationRules"]
    D --> E["Staff review screen<br/>workbenchSectionLayout"]
    E --> F{"A person decides"}
    F -->|"approve or correct"| G["Record, report or letter"]
    F -->|"something is missing"| H["Ask the client or escalate"]
```

## Quick start

You need Python 3.9 or later. Nothing else is needed for `verify`, `list`, `show`, `prompt` and `catalog`. The `validate` and `check` commands also need the `jsonschema` package.

```bash
git clone https://github.com/<owner>/Missionshare-Foundation-Workflows.git
cd Missionshare-Foundation-Workflows
pip install jsonschema                       # only for validate and check

python tools/commons.py verify               # check every release file against its SHA-256 checksum
python tools/commons.py list                 # list all 180 contracts
python tools/commons.py list housing         # list only contracts whose name mentions "housing"
python tools/commons.py show WF-001          # fields, checks and "never" rules of one workflow
python tools/commons.py validate WF-001 examples/wf001-pantry-intake.sample.json
python tools/commons.py prompt WF-001        # instructions + JSON Schema to use with any AI model
python tools/commons.py check                # self-check of all 180 contracts and their worked examples
```

Try `validate` with [`examples/wf001-pantry-intake.invalid.sample.json`](examples/wf001-pantry-intake.invalid.sample.json) to see how a record that breaks the contract is reported. Replace `<owner>` with the GitHub account that hosts this repository.

## The workflows

The full list, with what each workflow reads, what it prepares, its checks and its limits, is in the **[workflow catalog](docs/catalog/README.md)**. A few examples:

| Workflow | What it helps with |
| --- | --- |
| [WF-001](docs/catalog/pack-nonprofit-intake.md#npo-wf001-pantry-multilingual-triage-v1) Multilingual pantry pre-registration | Turns a family's form, in their own language, into a box-packing and triage record without ever turning anyone away |
| [WF-011](docs/catalog/pack-nonprofit-intake.md#npo-wf011-coordinated-entry-bed-matcher-v1) Coordinated entry pre-screen | Prepares a coordinated entry pre-screen and possible shelter bed match for a caseworker to confirm |
| [WF-012](docs/catalog/pack-nonprofit-intake.md#npo-wf012-emergency-rental-arrears-v1) Emergency rental and utility arrears | Checks whether an assistance packet is complete before it is submitted |
| [WF-022](docs/catalog/pack-grant-impact-reporting.md#npo-wf022-hud-coc-apr-caper-compiler-v1) HUD CoC APR and ESG CAPER | Gathers the figures and narrative for federal homelessness reports |
| [WF-023](docs/catalog/pack-nonprofit-intake.md#npo-wf023-wioa-eligibility-packet-v1) WIOA eligibility packet | Assembles workforce program eligibility documents and barriers |
| [WF-053](docs/catalog/pack-nonprofit-intake.md#npo-wf053-hrsa-sliding-fee-discount-v1) HRSA sliding-fee discount | Prepares a health center's sliding-fee eligibility file |
| [WF-063](docs/catalog/pack-nonprofit-intake.md#npo-wf063-lsc-screening-conflict-check-v1) Legal aid screening | Prepares income screening, issue type and a conflict check for an attorney |
| [WF-065](docs/catalog/pack-nonprofit-intake.md#npo-wf065-vawa-safe-channel-dv-triage-v1) Domestic violence safe-channel triage | Prepares shelter and legal triage while keeping survivor records off shared systems and shared devices |
| [WF-093](docs/catalog/pack-community-outreach.md#npo-wf093-irc170f8-gift-acknowledgment-v1) Gift acknowledgment | Prepares the details a donation acknowledgment needs under IRS rules, for staff to check and send |
| [WF-131](docs/catalog/pack-nonprofit-intake.md#npo-wf131-client-need-to-partner-finder-v1) Client need-to-partner finder | Pulls the service need and search filters from an intake note so a caseworker can search partner directories; the caseworker chooses |
| [WF-147](docs/catalog/pack-nonprofit-intake.md#npo-wf147-vita-free-tax-prep-intake-v1) Free tax prep (VITA) intake | Builds the intake checklist for a free tax preparation site |
| [WF-165](docs/catalog/pack-grant-impact-reporting.md#npo-wf165-small-nonprofit-monthly-close-v1) Small-nonprofit monthly close | Prepares a month-end close that respects restricted funds |

## Safeguards built into every contract

- **A person makes every consequential decision.** Workflows prepare drafts, checklists and summaries. Where one calculates a preliminary result, such as an income-eligibility status, the contract marks it as a draft for a specialist to certify; WF-015, for example, says "Never auto-terminate a lease or issue an adverse housing notice".
- **Limits on the AI step.** Each contract lists what the AI step must not do on its own, for example "Never auto-deny emergency food assistance or turn away a household". There are 241 of these "never" rules across the release.
- **Automatic checks.** 186 validation rules catch impossible or inconsistent values (such as a household of zero people) before a person reviews the record.
- **Privacy labels on every field.** Each of the 1,694 fields is labeled: 127 as sensitive personal information, 19 as regulated health information and 5 as business contact details, so a program can mask, encrypt or keep them local.
- **Exact money.** Amounts are whole numbers of millionths of a dollar ("micros"), so reports never drift by rounding.
- **Prepare and hand off.** Workflows that involve a government filing prepare the packet for staff to review and submit. None of them submits anything.
- **Synthetic examples only.** Every worked example uses made-up names and numbers.

More detail: [Safety and privacy](docs/safety-and-privacy.md).

## Documentation

| If you are... | Start here |
| --- | --- |
| Nonprofit staff deciding whether this could help | [A guide for nonprofit staff](docs/for-nonprofit-staff.md) |
| A developer or volunteer technologist | [Using a contract with any AI model](docs/using-a-contract-with-any-model.md) |
| Reviewing how a contract is built | [Contract format](docs/contract-format.md) and [Validation rules](docs/validation-rules.md) |
| Checking safety and privacy | [Safety and privacy](docs/safety-and-privacy.md) |
| Checking a release | [Releases and checksums](docs/releases-and-checksums.md) |
| Curious about what comes next | [Roadmap](docs/roadmap.md) |
| Wanting to help | [Contributing](CONTRIBUTING.md) |

## Repository layout

```text
release/1.2.1/          the released packs, exactly as published, with manifest.json checksums
  packs/                four pack files holding the 180 contracts
docs/                   guides, format reference and the generated workflow catalog
  catalog/              one page per pack (generated by tools/commons.py catalog)
examples/               synthetic sample records to try with validate
tools/commons.py        the command-line helper (verify, list, show, validate, prompt, check, catalog)
tools/rule_expressions.py   evaluator for the validation rule syntax
tests/                  unit tests for the tools (python -m unittest)
.github/                issue templates and the automated checks run on every change
```

## What this repository is not

- It is not a finished product or a hosted service. It holds specifications and small tools to read and check them.
- It does not contain the software runtime that MissionShare uses to run these workflows.
- It has not been tested with real clients. Before using a workflow with real people, an organization should test it on its own documents, review the outputs, and check it against its funders' and regulators' rules.
- It is not legal, tax or benefits advice.

## Stewardship

This project is stewarded by **MissionShare Foundation**, a Virginia nonstock corporation being formed in December 2026. The Foundation plans to apply to the IRS for 501(c)(3) status and is not tax-exempt until the IRS approves it. It does not accept donations through this repository.

The same packs are also used by **MissionShare Corporation**, a Virginia public benefit corporation being formed at the same time, in a hosted service it plans to offer. Nothing in this repository depends on that service or requires buying anything. How decisions are made here is described in [GOVERNANCE.md](GOVERNANCE.md).

## Contributing

Corrections from people who do this work every day are the most valuable contribution: a caseworker who spots a wrong eligibility rule, a grants manager who knows a report changed, a legal aid attorney who sees a missing safeguard. Open an issue, or read [CONTRIBUTING.md](CONTRIBUTING.md) to propose a change. Everyone taking part agrees to the [Code of Conduct](CODE_OF_CONDUCT.md). To report a security or privacy problem privately, see [SECURITY.md](SECURITY.md).

## License and citation

Licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for attribution and trademark notes. If you use this work in research or a report, [CITATION.cff](CITATION.cff) has the citation details, and GitHub's "Cite this repository" button formats them for you.
