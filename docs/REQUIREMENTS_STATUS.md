# Requirements and acceptance status

Updated December 1, 2026, against Project Plan P26 T1 and the supplied Criteria and Functional Requirements document. This records implementation and verification, not sponsor acceptance. Role assignments do not restrict implementation scope.

| Requirements | Implementation and evidence | Acceptance / remaining work |
| --- | --- | --- |
| FR001–008: conferences, editions, associations, themes, search and history | Catalog and edit forms; normalized center/theme relationships; CAC, CDSA, both and CCSE-wide associations; yearly editions retain independent dates, fees and outcomes. Database regression and reversible normalization tests. | Sponsor review of imported records and real historical data. |
| FR009–013: planning, costs, deadlines and alerts | Configured statuses, owners, registration expenses, nullable costs, published deadlines, personal read state; advance, priority, final and overdue alerts; alerts for reviewed changes to verified dates, venues, deadlines and fees. | Calendar-date reminders preserve the published source timezone. No invented exact cutoff conversions. Registration fees are required; other budget categories are optional. |
| FR014–017: selection framework | Six categories with weights 30/15/20/15/10/10 and ratings 0–4; rationale and optional source; weighted score withheld until approved criteria are complete. Existing center configurations are preserved. | Shared category weights follow the supplied document and Jacob’s November 2 sponsor confirmation. Sponsor should validate CAC/CDSA contextual guidance and any existing custom configuration. |
| FR018–023: reporting, exports, outcomes and follow-up | Catalog/planning CSV, deadline CSV with countdowns, personal/department calendar export, outcome summaries/counts and follow-up dates; recurring report implementation includes deadline CSV. | Live email and scheduled delivery remain disabled by user choice pending provider setup. Calendar exports are snapshots that users must reimport after changes. |
| AI001–010: extraction, provenance and review | Bounded source retrieval, Gemini extraction, candidates separate from trusted records, source evidence, unknown-value handling and approve/correct/reject workflow; atomic approval and retained original response. | Representative-site accuracy and sponsor acceptance are still required. Provider availability/quota and webpage structure affect extraction. |
| AI011: bounded discovery | One public source page, exact allowed domains, query matching and at most ten unverified source leads. User selects a source before the existing extraction/review workflow. | This is assisted discovery, not an autonomous internet crawler. |
| DR001–015: persistent data and migration | PostgreSQL deployment configuration; normalized center/theme tables; real workbook importer and provenance; yearly history and reversible migrations; schema/data dictionary in DATABASE.md. | Back up hosted data before deploying the normalization migration. Synthetic yearly-history seed is test/demo-only and must not be loaded into the shared real catalog. |
| UR001–008 / IR001–004: interface and integration | React/Django browser application, dashboard/catalog/details/review, server validation, CSV/calendar APIs, responsive navigation and four themes. | Conduct the final sponsor walkthrough and record defects/acceptance. |
| Access and operational requirements | Individual accounts, server-enforced Viewer/Contributor/Coordinator/Administrator roles, expiring hashed invitations, account/password/theme settings and private environment configuration. | Shared Render/Neon site already exists; final branch deployment and post-deployment checks remain separate from local checks. Free hosting may sleep. |
| Real dataset | 35 CAC conferences and editions from the supplied workbook; row/cell provenance and import warnings. No fabricated missing dates or prices. | CDSA source data and verified historical attendance records have not been provided. |

## Verification

On December 1, the integrated branch passed 261 Django tests on isolated SQLite, TypeScript checking, and the production frontend build. Tests cover access rules, extraction/review, data preservation, workflow, exports, alert stages, scoring bounds, discovery limits and calendar ownership. GitHub Actions runs 46675921689 and 46675993645 also passed PostgreSQL regression tests, the Linux Docker build, container startup, real-catalog seeding, and repeatable initialization. The browser walkthrough confirmed sign-in, 35 real catalog records, configured criteria, calendar filter links, and official-page discovery into the research workflow. The browser download check stalled; calendar response content and access are covered by automated tests. These checks do not substitute for deployment and sponsor acceptance.

## Final handoff and acceptance

1. Pass CI, back up the hosted database, deploy the reviewed branch, and verify health, sign-in, static assets, current real records, role permissions and exports.
2. Have the sponsor confirm the selection configuration and complete a realistic catalog → research/review → planning → deadline → outcome walkthrough.
3. Resolve or explicitly accept remaining defects and record acceptance. Confirm whether live email is required for final acceptance; implementation exists but delivery is currently deferred.
4. Provide source, setup/user/admin documentation, schema/data dictionary, validation evidence, presentation and a roadmap. Keep personal presentation scripts and team messages outside the repository.
5. Transfer hosting/repository administration and private environment settings to the team’s designated maintainer. Do not commit credentials, invite links, local databases or login files.

A finished implementation does not substitute for sponsor acceptance or unavailable real source data.
