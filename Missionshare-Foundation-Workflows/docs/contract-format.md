# Contract format

Every workflow in this repository is described by one **extraction contract**: a JSON object with six coordinated parts. This page explains each part using workflow WF-001, "Multilingual Pantry Pre-Registration & Dietary Triage", as the example. To see any contract in full, run `python tools/commons.py show <contractId>` or open the pack file in [`release/1.2.1/packs/`](../release/1.2.1/packs/).

## Packs

Contracts are grouped into four **packs**. Each pack file is one JSON object:

| Key | Meaning |
| --- | --- |
| `packId`, `version`, `displayName`, `description` | Identity of the pack (for example `@missionshare/pack-nonprofit-intake`, version `1.0.0`) |
| `spdxLicense` | Always `Apache-2.0` |
| `industryDomain` | The area the pack serves, such as `NONPROFIT_HUMAN_SERVICES` |
| `extractionContracts` | The contracts, described below |
| `flowTemplateIds` | Names of the step-by-step flows that use each contract in MissionShare's own runtime (one per contract). The flows themselves are not part of this release. |
| `workbenchBlueprintIds`, `decisionRuleSetIds`, `ontologyNodeLabels` | Names of the review screen design, rule set and graph node types the pack is meant to work with |
| `containsCustomerRecords`, `zeroCustomerDataCertified` | Declarations that the file holds no customer, client or beneficiary records |

## The parts of a contract

| Part | Question it answers |
| --- | --- |
| identity keys | Which workflow is this, and what documents does it read? |
| `jsonSchema` | What fields come out, and what values are allowed? |
| `facetTaxonomy` | Where in a long document packet should the program look? |
| `directiveBindings` | What should the AI step be told, shown and forbidden? |
| `validationRules` | What automatic checks run on the result? |
| `workbenchSectionLayout` | How does a person see the result on a review screen? |
| `neo4jMappingSpec` | How does each field map into a graph database, and how private is it? |

### Identity keys

```json
{
  "contractId": "npo-wf001-pantry-multilingual-triage-v1",
  "version": "1.0.0",
  "packId": "@missionshare/pack-nonprofit-intake",
  "industryDomain": "NONPROFIT_HUMAN_SERVICES",
  "targetDocumentKinds": ["PANTRY_SMS_INTAKE_FORM", "HOUSEHOLD_DIETARY_ATTESTATION"],
  "rootNodeLabel": "ProgramIntakeCase",
  "schemaSha256": "07ea5db8..."
}
```

- `contractId` is stable. A change that breaks compatibility gets a new id ending in `-v2`.
- `targetDocumentKinds` names the kinds of documents the workflow expects. The names are descriptive labels, not file formats.
- `schemaSha256` is a fingerprint of the contract's schema, so a program can tell when it changes.

### `jsonSchema`: the fields

A standard [JSON Schema, draft 2020-12](https://json-schema.org/draft/2020-12/json-schema-core). Any JSON Schema library can use it, and many AI model interfaces accept it directly as a "structured output" format.

```json
"dietaryAccommodationCode": {
  "description": "Household medical or religious nutrition requirement for box packing.",
  "enum": ["NONE_REPORTED", "DIABETIC_LOW_GLYCEMIC", "HALAL", "KOSHER", "RENAL_LOW_SODIUM", "ALLERGEN_FREE"],
  "type": "string"
}
```

Conventions used throughout:

- `additionalProperties` is `false`: a record may contain only the listed fields.
- Dates are strings in `YYYY-MM-DD` form (`"format": "date"`).
- **Money is a whole number of micros** (millionths of a dollar). Field names end in `Micros`. `$1,200.00` is `1200000000`. Whole numbers avoid rounding errors when amounts are added up for reports.
- Rates and scores often end in `Bps` (basis points): `2000` is 20%.
- The schema's `$id` (for example `https://schemas.missionshare.ai/contracts/<contractId>/1.0.0.json`) is a unique name for the schema. It is not a web address you can download from.

### `facetTaxonomy`: where to look

A document packet can be dozens of pages. A **facet** is one part of the job, with hints for finding the pages that matter. Most contracts have one facet; two have two.

```json
{
  "facetId": "pantry_multilingual_triage",
  "displayName": "Multilingual Pantry Household & Dietary Triage",
  "description": "Extracts preferred language, household size, dietary/allergy requirements, and pickup pass details.",
  "targetAttributeKeys": ["caseNumber", "programCategoryCode", "..."],
  "retrievalQueries": {
    "bm25BoostTerms": ["household", "language", "dietary", "allergy", "pantry"],
    "denseSeedQueries": ["food pantry pre-registration household size preferred language dietary allergy diabetic halal kosher"]
  },
  "gatingThresholds": { "fullCallAtOrAbove": 0.35, "lightCallBelow": 0.35, "skipBelow": 0.1 },
  "cardinality": "SINGLETON",
  "maxRowWindowSize": 1,
  "complexityTier": "LIGHT"
}
```

| Key | Meaning |
| --- | --- |
| `targetAttributeKeys` | The fields this facet fills in |
| `retrievalQueries.bm25BoostTerms` | Keywords for ordinary keyword search |
| `retrievalQueries.denseSeedQueries` | Sentences for meaning-based ("embedding") search |
| `gatingThresholds` | Relevance scores (0 to 1) a program can use to decide how much effort a page deserves: below `skipBelow`, skip it; below `lightCallBelow`, use a lighter check; at or above `fullCallAtOrAbove`, do the full extraction |
| `cardinality` | `SINGLETON` means one value per field for the whole packet. `ROW_WINDOWED` means the facet reads a table, a window of `maxRowWindowSize` rows at a time |
| `complexityTier` | A hint about how capable a model the facet needs: `LIGHT`, `STANDARD` or `FRONTIER` |

None of these hints is required. A program can ignore them and send the whole document to the model.

### `directiveBindings`: instructions for the AI step

One binding per facet:

```json
{
  "directiveId": "dir-wf001-pantry-triage-v1",
  "facetId": "pantry_multilingual_triage",
  "systemInstruction": "Normalize multilingual food-pantry pre-registration responses into structured box-packing and coordinator triage fields without denying emergency food access.",
  "attributeGuidance": {
    "householdMemberCount": "Emit integer count of household members (>= 1).",
    "preferredLanguageCode": "Emit uppercase ISO-639 language code such as EN, ES, AR, or VI."
  },
  "negativeConstraints": [
    "Never auto-deny emergency food assistance or turn away a household; route missing address/residency verification to coordinator review."
  ],
  "fewShotExamples": [
    {
      "sourceExcerpt": "Pantry Intake #PNT-2026-412 on 2026-11-16 (Spanish / ES): Family of 5, $1,200/mo income, diabetic low-sugar box requested.",
      "expectedJsonOutput": { "householdMemberCount": 5, "reportedMonthlyIncomeMicros": 1200000000, "...": "..." }
    }
  ]
}
```

| Key | Meaning |
| --- | --- |
| `systemInstruction` | The overall instruction for the facet |
| `attributeGuidance` | One instruction per field |
| `negativeConstraints` | The limits: what the AI step must never do on its own. These are the most important lines in the contract. |
| `fewShotExamples` | Worked examples. Every excerpt and value is synthetic. `python tools/commons.py check` confirms each example passes its own schema and rules. |

`python tools/commons.py prompt <contractId>` assembles these into plain instructions you can give to any model. See [Using a contract with any AI model](using-a-contract-with-any-model.md).

### `validationRules`: automatic checks

```json
{
  "ruleId": "wf001-pantry-valid-household-bounds",
  "name": "Valid Pantry Household Size & Non-Negative Income",
  "expression": "attr.householdMemberCount >= 1 && attr.reportedMonthlyIncomeMicros >= 0",
  "involvedAttributes": ["householdMemberCount", "reportedMonthlyIncomeMicros"],
  "severity": "ERROR",
  "description": "householdMemberCount must be >= 1 and reportedMonthlyIncomeMicros must be >= 0.",
  "remediationHint": "Confirm at least one household member and non-negative monthly income micros.",
  "allowTenantOverride": false
}
```

- `severity` is `ERROR` (the record cannot move on until fixed) or `WARNING` (a person should look).
- `remediationHint` tells the reviewer what to check.
- `allowTenantOverride` says whether an organization may switch the rule off for its own use. It is `false` for 184 of the 186 rules.

The expression syntax is described in [Validation rules](validation-rules.md). `python tools/commons.py validate` evaluates the rules.

### `workbenchSectionLayout`: the review screen

How the fields are grouped on the screen where a person reviews the result. Every field in the schema appears in exactly one section, so nothing the AI step produced is hidden from the reviewer; `python tools/commons.py check` confirms this.

```json
{
  "sectionId": "sec-wf001-pantry-intake",
  "label": "Pantry Household, Language & Dietary Box Triage",
  "attributeKeys": ["caseNumber", "programCategoryCode", "..."],
  "displayOrder": 1,
  "columnSpan": 2,
  "collapsible": false
}
```

### `neo4jMappingSpec`: graph mapping and privacy labels

One entry per field. It says how to store the field in a graph database (the names follow [Neo4j](https://neo4j.com/) conventions, but any database can use them) and, just as important, how private the field is.

```json
{
  "attributeKey": "reportedMonthlyIncomeMicros",
  "label": "Self-Reported Monthly Income (Micros)",
  "dataType": "INTEGER_MICROS",
  "targetNodeLabel": "ProgramIntakeCase",
  "targetProperty": "reportedMonthlyIncomeMicros",
  "temporalConversion": "NONE",
  "valueOrigin": "DOCUMENT",
  "piiClassification": "SENSITIVE_PII",
  "required": true
}
```

| Key | Values |
| --- | --- |
| `dataType` | `STRING`, `INTEGER`, `INTEGER_MICROS` (money), `NUMBER`, `BOOLEAN`, `DATE`, `DATETIME`, `ENUM` |
| `piiClassification` | `NONE`; `SENSITIVE_PII` (personal information such as income or household details); `REGULATED_PHI` (health information covered by laws such as HIPAA); `BUSINESS_CONTACT` |
| `valueOrigin` | Where the value comes from: `DOCUMENT` (read from the documents), `FLOW_CONTEXT` (supplied by the program, such as a case number already on file), `DERIVED` (calculated from other fields), `EXTERNAL_SOR` (from another system of record) |
| `temporalConversion` | `DATE`, `DATETIME` or `NONE`: how to store dates in the database |

A program that handles real client data should use `piiClassification` to decide what to mask, encrypt, keep on local machines, or leave out of logs and model prompts. See [Safety and privacy](safety-and-privacy.md).

## Versioning

- Each contract carries its own `version`. All contracts in this release are `1.0.0`.
- Each pack carries its own `version`. All packs in this release are `1.0.0`.
- The release as a whole has a version (now `1.2.1`) and a `manifest.json` with checksums. See [Releases and checksums](releases-and-checksums.md).
