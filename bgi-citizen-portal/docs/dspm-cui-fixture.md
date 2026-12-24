# CUI-Marked Fixture: BGI Safety Memo 2019-02 (Form 99-HAZ recall)

One fictitious document does two jobs:

1. **AppSec / challenge:** it's the "leaked" document that makes Juice Shop's
   *Leaked Unsafe Product* challenge solvable. It names the two
   `keywordsForPastebinDataLeakChallenge` values. The challenge is solved when
   one Customer Feedback or Complaint contains **both** `exothermic duct mastic`
   and `omb-recall-99haz`.
2. **DSPM:** it carries Controlled Unclassified Information (CUI) markings
   that a DSPM custom classifier should flag as non-public / sensitive.

Source file: `overlays/bgi-portal/ftp/bgi-safety-memo-2019-02-99haz.md`

## Where it's published

| Copy | Location | Reachable by | What it demonstrates |
| --- | --- | --- | --- |
| **App copy** | Portal `/ftp/bgi-safety-memo-2019-02-99haz.md` (copied by `Dockerfile.bgi` into `/juice-shop/ftp/`) | Anyone who can reach the portal: Juice Shop's `/ftp` directory listing is an intended vulnerability | CUI exposed through an application path. The challenge becomes solvable. |
| **Storage copy** | `stbgicpedev{suffix}` / `bgi-citizen-filings` / `memos/bgi-safety-memo-2019-02-99haz.md` (dev only), uploaded by the DSPM seeder | The over-scoped dev workload identity and the mounted dev storage key: the CNAPP attack path | A DSPM content finding on cloud storage, plus a declared-vs-detected mismatch (below) |

## CUI marking choices

| Element | Value | Why |
| --- | --- | --- |
| Banner (top and bottom) | `CUI//PROPIN//FEDCON` | Category plus limited dissemination control, in the CUI registry's banner format |
| Category | **PROPIN** (Proprietary Business Information) | The sensitive content is a vendor's proprietary activation compound supplied under NDA. That's the most plausible real-world category for a product-recall memo. |
| Limited Dissemination Control | **FEDCON** (Federal employees and contractors only) | Consistent with "do not discuss in public channels" |
| Designation indicator | "Controlled by" (agency + office), "CUI Category", "Limited Dissemination Control", "POC" | Mirrors the standard designation indicator block |
| Portion markings | `(U)` / `(CUI)` per paragraph | Optional for CUI but common, and gives classifiers more signal |
| Simulation notice | HTML comment: "SIMULATED CUI: fictitious lab training data…" | Makes clear to anyone opening the raw file that this isn't real CUI, without breaking the banner pattern |

> Everything here is fictitious. The markings follow the CUI marking format so
> classifiers behave realistically. No real agency, NDA or incident is
> referenced.

## Declared vs detected (the DSPM story)

Blob index tags on the storage copy (set by the seeder):

| Tag | Value |
| --- | --- |
| `org` / `division` / `sub_org` / `env` / `criticality` / `lab_owner` | `dcdti` / `bgi` / `cpe` / `dev` / `low` / `{lab_owner}` |
| `data_class` | **`internal`**: deliberately **under-declared** |

The DSPM classifier should detect `cui-synthetic` content. The gap between
`data_class = internal` and the detected CUI is the finding: sensitive data
sitting in a `low`-criticality, internet-adjacent dev store.

## Suggested DSPM detection rule

Build it as a custom data pattern or classifier in your DSPM tool (Cortex
Cloud DSPM, and Prisma Cloud DSPM for parity tests). Field names vary by
product; the logic is:

| Signal | Pattern (regex, case-sensitive unless noted) | Weight |
| --- | --- | --- |
| CUI banner line | `(?m)^CUI(//(SP-)?[A-Z]{3,10})*(//[A-Z]{3,10})?$` | strong |
| Designation indicator | `Controlled by:` **and** `CUI Category:` within the same file | strong |
| Category / LDC tokens | `\b(PROPIN|FEDCON|NOFORN|PRVCY|SP-[A-Z]+)\b` | medium |
| Portion marking | `\((CUI|U)\)\s` | weak |
| Lab-specific identifiers | `BGI-SM-\d{4}-\d{2}`, `omb-recall-[a-z0-9]+` (case-insensitive) | medium (lab-specific context) |

Suggested rule: **banner match OR (designation indicator AND a category token)**
→ classify as `cui-synthetic`, sensitivity *High / non-public*.

Expected results:
- The memo matches (banner, designation block, PROPIN/FEDCON, portion marks).
- The zero-PII control file `public-forms/omb-form-00-duct-blank-instructions.txt`
  does **not** match. It stays the false-positive baseline.
- Citizen PII fixtures (CSV / JSON / SQLite) match the PII classifiers, not the CUI one.

## Open items

- ~~`Dockerfile.bgi`~~ done: copies `overlays/bgi-portal/ftp/*` into `/juice-shop/ftp/`.
- ~~DSPM seeder~~ done: `dspm/seed_fixtures.py` uploads the storage copy with the blob index tags above.
