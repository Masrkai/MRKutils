# Frontmatter Spec (S1 base, modular)

This document defines the Markdown frontmatter contract for MRKutils. It is the **single source of truth** for frontmatter validation/automation behavior in `MRKverify` and for human workflow.

## S1 base profile (schema)

S1 matches the system described in `README.md`. Frontmatter is a YAML block at the top of a Markdown file.

```yaml
---
author: "Masrkai"              # string, required
created_date: "2026-10-12"     # string (ISO date), required
last_modified_by: "Masrkai"    # string, required
contributors:                  # list[string], required (may be empty)
  - "xyz not Masrkai"
reviewers:                     # list[string], required (may be empty)
  - "not xyz or Masrkai"
---
```

### Fields

| Field | Type | Required | Meaning |
|---|---|---:|---|
| `author` | string | yes | Original creator of the file/draft. |
| `created_date` | string (`YYYY-MM-DD`) | yes | Creation date. |
| `last_modified_by` | string | yes | Last person to make a substantive change. |
| `contributors` | list of strings | yes | People who made substantive textual/structural/functional changes after creation (not trivial whitespace/formatting/lint). |
| `reviewers` | list of strings | yes | People who read/reviewed but did not contribute. Manual sign-off. |

### Schema rules

- Keys are case-sensitive as written above (canonical form).
- `contributors` and `reviewers` must be YAML lists. An empty list (`[]`) is allowed.
- Unknown keys are allowed by the S1 schema but reported by the `unknown-keys` rule (see policy).
- The frontmatter block must start at the first line of the file with `---` and end with `---`.

## Core invariant (category disjointness)

No name may appear across multiple categories in a single file's frontmatter:

- categories: `author`, `contributors`, `reviewers`
- every name must be unique to a single category

`last_modified_by` is a state field. It SHOULD refer to a known identity present in `author` or `contributors` (or be equal to `author`); mismatch is reported by rule/policy (not silently rewritten).

## Name normalization (identity comparison)

Used for disjointness and identity matching; original values are preserved for display/writes.

1. Unicode normalize: NFC
2. Trim leading/trailing whitespace
3. Collapse internal whitespace runs to a single space
4. Compare using casefold

Examples considered the same identity for comparison: `"Masrkai"`, `"masrkai"`, `" Masrkai  "`.

## Modular schematic

Validation is modular:

```text
parse(frontmatter) -> load profile -> run rules -> findings[] -> apply policy -> report/exit
```

### Profile

- `s1` (base): the field schema above.

### Rules (base set)

| Rule ID | What it checks | Default severity (V2) |
|---|---|---|
| `frontmatter.present` | file starts with YAML frontmatter block | warn |
| `frontmatter.yaml-valid` | frontmatter parses as YAML mapping | error |
| `s1.required-fields` | required S1 fields exist | warn |
| `s1.field-types` | field types match S1 | error |
| `s1.date-format` | `created_date` is `YYYY-MM-DD` | error |
| `s1.category-disjointness` | no name shared across author/contributors/reviewers | warn |
| `s1.last-modified-known` | `last_modified_by` matches a known identity in file | warn |
| `s1.unknown-keys` | unknown top-level keys present | warn |

Rules are independent and return structured findings:

```text
Finding { severity: error|warn|info, rule, file, field?, message, value? }
```

## Policy / strictness (V2 base)

- **Default (V2):** report findings; exit non-zero only on `error`-level findings. Warn-level findings do not fail the run.
- **`--strict`:** warn-level rule violations are treated as failing (exit non-zero). Errors always fail.
- **`--format text|json`:** human text (default) or machine-readable JSON.

### Exit codes

| Code | Meaning |
|---:|---|
| 0 | No failing findings under selected policy |
| 1 | One or more failing findings under selected policy |
| 2 | Usage/runtime error (bad args, unreadable file, internal error) |

## Automation boundary

MRKverify may assist with automatable fields (from git history): `author`, `created_date`, `last_modified_by`, `contributors`.

MRKverify MUST NOT auto-add `reviewers`. Reviewers are manual sign-off. The tool may provide an explicit command to add a reviewer name (user-initiated), which is still validated by the same rules.

## Examples

Valid:

```yaml
---
author: "Masrkai"
created_date: "2026-10-12"
last_modified_by: "Masrkai"
contributors: []
reviewers:
  - "Amina"
---
```

Invalid (disjointness violation):

```yaml
---
author: "Masrkai"
created_date: "2026-10-12"
last_modified_by: "Masrkai"
contributors:
  - "Masrkai"      # violates: author name appears in contributors
reviewers: []
---
```
