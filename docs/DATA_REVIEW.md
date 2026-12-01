# CAC source review, December 1, 2026

All 35 populated workbook rows (Sheet1, rows 3–37) were reconciled with their stored editions and researched against organizer or university sources. The original workbook and original cell values are unchanged.

**31 entries have primary-source support for edition dates and locations. Four require clarification.** This is a dated source check, not sponsor acceptance or blanket verification of every field. Existing human verification states are preserved: the previously approved Computing Frontiers edition remains approved; the other entries still need staff review. Conference profiles show the check date, scope, notes and source links.

The reviewed manifest is [`data/catalog-review-20261201.json`](../data/catalog-review-20261201.json). It contains each source row, expected previous values, proposed corrections, review scope and unresolved questions. One reviewed command applies it without replacing newer staff edits, existing researched child rows, original spreadsheet provenance, plans, budgets, outcomes or accounts.

```powershell
.\.venv\Scripts\python.exe ccse-conference-platform\manage.py apply_catalog_review --dry-run --settings=ccse_platform.web_settings
```

The shared deployment and local browser launcher apply this same dated manifest once. Subsequent startups preserve staff changes. A divergent existing record is skipped for manual reconciliation. Deployment logs report applied/already-applied/skipped counts. The original desktop 0.3.1 binary is not rebuilt by this source update.

## Corrections and additions

- Quantum.Tech 2027: May 25–26, not May 25–27; corrected the Boston-area venue/state. [Organizer](https://www.quantumtechexpo.com/)
- SWEBOK 2026: April 18 only, not April 2–18. [Workshop](https://conf.researchr.org/home/icse-2026/swebok-2026)
- Protective Relaying 2026: April 15–17; April 12–17 was a hotel-stay range. [Official agenda](https://pe.gatech.edu/sites/default/files/prc-agenda.pdf)
- Supplied historical dates for USENIX ATC 2025 and CASCON 2025; supplied the missing February 27, 2026 Marketing Innovation date. Their years remain separate from 2026/2027 editions.
- Added supported venues, completed published end dates and corrected display spelling. Removed unestablished hybrid-format claims on Fintech South and Level Zero; they remain unknown.
- Added eight published PerCom USD registration tiers, six scoped PerCom deadlines and SIAM's early-registration deadline. Student-author eligibility restrictions apply; late/early rates must not be mixed. Extra pages, banquet tickets, lodging and optional pre-conference events are excluded from these registration records.
- Preserved Computing Frontiers' six reviewed EUR fee rows and unrelated historical records. No unpublished amount is converted to zero; an unconfirmed currency is not assumed.

Some sources now advertise 2027. Dated 2026 programs, organizer recaps and university calendars were used for 2026 records. The manifest records those distinctions.

## Four open data questions

| Workbook row | Entry | Required decision |
| --- | --- | --- |
| 5 | Atlanta Cybersecurity Conference | Workbook says December 3, but its linked fall summit is the organizer's September 30 event. Confirm intended organizer/event before changing identity or date. |
| 12 | NeurIPS 2026 | Choose Sydney main meeting (December 6–12) or Atlanta/Paris satellite (December 9–13) before selecting dates, location or fees. |
| 25 | Atlanta Technology Professionals | Select a specific event. The supplied link is a recurring-event directory; its next event is not automatically this conference edition. |
| 28 | Masters Conference | Obtain official confirmation of the Atlanta December event. Secondary directories give December 2–3; the current organizer homepage does not establish it. Imported December 2 remains unverified. |

These entries remain visibly flagged. No synthetic dates, no unrequested venue choice and no unsupported event substitution were used to remove the warnings.

## Staff acceptance

An authorized Coordinator or Administrator should inspect each profile's dated source check, compare the source against the displayed values and confirm the intended event. Mark an edition verified through its edit form only after that review; leave information status partial while required information remains unknown. For AI candidates, continue to use Approve/Correct/Reject in Research & review. Source checks do not automatically approve AI candidates or attendance.

This review establishes selected fields as of December 1. It does not guarantee ongoing accuracy, complete registration availability, extraction accuracy across every site, or the absence of unpublished deadlines. CDSA source data has not been supplied. A detailed 35-row CSV and the meeting script are distributed in the external handoff package rather than added as team-message files here.
