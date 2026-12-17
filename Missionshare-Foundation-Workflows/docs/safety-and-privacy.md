# Safety and privacy

The people these workflows serve are often in a crisis: hungry, facing eviction, fleeing violence, recently released, or sick. A mistake by an automated system can cost them food, housing or safety. This page explains the safeguards written into the contracts and what an organization still has to do itself.

## Principles

1. **AI prepares; people decide.** The AI step reads documents and fills in fields, checklists and drafts. A staff member reviews the result. Decisions that affect someone's access to food, shelter, money, legal help, health care or safety are made by a person.
2. **Limits are written down.** Every contract has "never" rules, 241 across the release. They are part of the instructions given to the model and part of what a reviewer should watch for.
3. **Nothing is hidden from the reviewer.** Every field the AI step fills in has a place on the review screen (`workbenchSectionLayout`). `python tools/commons.py check` confirms this for every contract.
4. **Checks before review.** Validation rules flag impossible or inconsistent values so the reviewer looks at them first.
5. **Prepare and hand off.** Workflows that involve a government agency, a funder or a court prepare a packet for staff to review and submit. None of them submits anything on its own.
6. **Least data.** Fields are labeled by sensitivity so a program can collect, show and store only what it needs.

## Examples of "never" rules

| Workflow | Rule |
| --- | --- |
| WF-001 Pantry pre-registration | Never auto-deny emergency food assistance or turn away a household; route missing address/residency verification to coordinator review. |
| WF-015 Housing income recertification | Never auto-terminate a lease or issue an adverse housing notice; over-income recertifications must route to Certified Occupancy Specialist review. |
| WF-016 Housing voucher pre-audit | Never auto-reject a voucher household or waive mandatory pre-1978 EPA lead-based paint disclosures. |
| WF-065 Domestic violence triage | Never auto-send SMS/emails to shared devices, sync VAWA records to shared HMIS, or delay live advocate crisis escalation. |
| WF-131 Partner finder | Never send the client's name, address or story to a directory search. Never rule a client ineligible for a service; only apply limits the partner publishes. |
| WF-093 Gift acknowledgment | Never auto-issue a tax-deductible receipt for a Donor-Advised Fund (DAF) grant distribution or omit IRC 6115 benefit valuations on quid-pro-quo gifts > $75. |

The [workflow catalog](catalog/README.md) lists the rules for every workflow.

## Preliminary results

Some workflows calculate a preliminary result, for example a household's income-eligibility status in the affordable housing pack, which can be `ELIGIBLE`, `OVER_INCOME_SAFE_HARBOR`, `INELIGIBLE` or `PENDING_VERIFICATION`. These values are drafts for a qualified person to certify. The field descriptions say so (for example "Program eligibility determination prior to human compliance certification"), and the limits in WF-015 and WF-016 forbid acting on them automatically. A program built on these contracts must not turn a preliminary result into a notice, a denial or a closed case without a person's sign-off.

## Privacy labels

Every one of the 1,694 fields has a `piiClassification` in the contract's `neo4jMappingSpec`:

| Label | Fields | Meaning | Suggested handling |
| --- | ---: | --- | --- |
| `NONE` | 1,543 | Not personal on its own (codes, counts, program dates) | Normal care |
| `SENSITIVE_PII` | 127 | Personal information such as income, household details, identity documents | Show only to staff who need it; encrypt when stored; keep out of logs |
| `REGULATED_PHI` | 19 | Health information that laws such as HIPAA may cover | Follow your health privacy obligations; prefer models that run on your own computers |
| `BUSINESS_CONTACT` | 5 | Contact details of organizations or their staff | Normal care for business contacts |

The labels describe the field, not the law. Whether HIPAA, 42 CFR Part 2, VAWA confidentiality, FERPA or a state law applies depends on your organization and program. Check with whoever handles privacy for you.

## What these specifications do not do for you

The contracts are written to make safe use easier. They cannot make it automatic. An organization using them still needs to:

- Test each workflow on its own documents and compare the results with what its staff would have entered.
- Get the consent its programs require before sending a client's documents to any AI service, and prefer models that run on its own computers for the most sensitive cases.
- Remove or mask identifiers the model does not need before sending text to a model on someone else's servers.
- Keep a person reviewing every result before it is used, and record who approved it.
- Check that its funders and regulators allow the use of AI for the task.
- Keep its own records of what was sent to a model and what came back, for as long as its policies require, and no longer.

## Testing so far

The contracts were checked against synthetic documents only: invented names, numbers and situations. No real client data was used to build or test them, and none is in this repository. The synthetic test documents are not yet published (see the [roadmap](roadmap.md)).

## Reporting a problem

If you find a rule that could harm someone, a missing safeguard, or anything in this repository that looks like real personal data, please report it privately as described in [SECURITY.md](../SECURITY.md). For other corrections, open an issue.
