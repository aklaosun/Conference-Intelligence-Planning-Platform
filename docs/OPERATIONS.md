# User, administrator and hosting handoff

Current browser workspace: https://ccse-conference-workspace.onrender.com/app/

## Access and routine use

1. Accept your private invitation before its three-day expiry, choose a username and personal password, then sign in. Invitations are single-use. An administrator can revoke or replace an unused link. They are not automatically emailed while email is disabled.
2. Use the dashboard to open the catalog, upcoming events, missing information and alerts. Search/filter by center, year, name/theme or verification state. Open a conference to inspect its yearly editions and original spreadsheet provenance.
3. Review the dated source-check panel. Its scope is explicit; staff approval is separate. Unknown fees and dates are not free or confirmed. Check published cutoffs in their original timezone, including AoE.
4. Contributors may submit a source for bounded research or discovery. Coordinators inspect evidence, correct fields, resolve conflicts and approve or reject AI suggestions. A submission alone does not change verified records.
5. Coordinators set plan status, owner and objectives; enter registration estimates/actuals in the stated currency. Additional cost categories are optional. Record evaluation rationale on the 0–4 scale; scores appear only after all active approved criteria have ratings.
6. Record outcome summary/counts and dated follow-up actions. Mark follow-up completed when resolved. Reading an alert does not complete its task.
7. Download catalog, planning or deadline CSV from the corresponding page. On Deadlines, export a department or personal calendar and optional center filter. Personal means plans assigned to your account. Reimport after changes; calendar software controls imported reminders.

KSU gold/black, light, dark and midnight themes are account preferences under My account. That page also manages the user's own name and password.

## Roles and administrator duties

| Role | Allowed work |
| --- | --- |
| Viewer | Read catalog, sources, plans, deadlines, alerts, outcomes and exports. |
| Contributor | Viewer functions plus submitting research suggestions/discovery. |
| Coordinator | Contributor functions plus editing, reviewing AI, planning, evaluation and outcomes. |
| Administrator | Coordinator functions plus invitations, users, criteria and reporting settings. |

Workspace Administrator does not automatically grant Django system-admin access. Use individual accounts. Keep bootstrap/environment credentials and database backups private. Do not commit `.env`, `.web-data`, local databases, login files or invitation links. A user's password must be entered by that user.

People & access shows member state and invitation expiry. Disable departed users and revoke unused invitations when appropriate. The protected root account and self-demotion protections prevent accidental lockout. Confirm a second working Administrator before transferring ownership.

The six supplied weights total 100%: mission alignment 30, partnerships 15, presentations/research 20, networking 15, cost/accessibility 10, prior outcomes 10. The configuration follows the requirements document and Jacob's November 2 sponsor confirmation. Existing custom center configurations are preserved. Have Robin confirm the intended CAC/CDSA interpretation before final acceptance.

## Reproduce and update

Use Python 3.12. From the source repository root in PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-web.lock.txt
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Start-WebApp.ps1
```

Open http://127.0.0.1:8020/app/. A fresh local instance creates its own private login in `.web-data/admin-login.json`; it does not use or copy hosted accounts. The local launcher preserves saved data and applies the dated source review without overwriting later edits. Run `apply_catalog_review --dry-run` to inspect reconciliation before applying it to another existing database.

Frontend work requires Node 24: run `npm ci --ignore-scripts`, `npm test` and `npm run build` in `client`. Backend verification uses `manage.py test conferences --settings=ccse_platform.ai_local_settings`; check migrations with `makemigrations --check --dry-run`. Linux CI additionally verifies PostgreSQL and the deployment container. Source edits do not update Render until pushed and manually deployed. The retained desktop 0.3.1 executable is an older separate distribution.

Before an update, back up PostgreSQL and record the current source commit/configuration. Run the reviewed migrations/initialization and verify `/health/`, sign-in, real catalog counts, a saved plan, role restrictions and exports. Never load synthetic yearly-history demo data into the real catalog. Use a separate test database for destructive or synthetic checks.

## KSU transfer

Get the server operating system, approved container/deployment method, administrator access method, intended HTTPS hostname, PostgreSQL version/database details and backup requirements from KSU IT. Transfer private credentials through an approved secure channel, not chat or Git.

1. Back up the existing database using a `pg_dump` version compatible with the source server (current Neon PostgreSQL 18). Restore into a new KSU database with `pg_restore --no-owner`; preserve the current database until validation and acceptance. Follow DATABASE.md for backup/restore details.
2. Deploy the exact reviewed source/Docker image. Configure production settings, private signing key, TLS database URL, HTTPS public origin and explicit allowed host/proxy behavior. Preserve the signing key during a direct migration unless a deliberate session reset is intended.
3. Configure outbound HTTPS for official sources and Gemini, static assets and health checks. Start the application, apply migrations and inspect initialization logs. Existing accounts/password hashes/plans should migrate with the database; do not reseed or recreate team users.
4. Validate source/target counts, account sign-in, permissions, saved planning data, extraction, CSV/calendar downloads and restoration from backup. Have the sponsor accept the new address before retiring Render.

Render and Neon remain on free plans. Free services can sleep and are a demonstration environment, not an availability guarantee. KSU migration remains pending server access.

## Known limitations and next decisions

- Staff/sponsor acceptance is pending; see DATA_REVIEW.md for four unresolved data entries. CDSA source data and real historical attendance results have not been supplied.
- Email and recurring email delivery are implemented but disabled. Enabling them requires a verified provider/sender, private configuration, an authorized test recipient and a scheduler. FR-020 is not live-complete while delivery is disabled. In-app alerts and manual exports work independently.
- Calendar exports are snapshots, not a live Outlook/Teams integration. Source dates/timezones are retained; exact cross-timezone deadline conversion is not promised.
- AI results require source review. Provider quotas, unavailable pages and changed website structure can cause extraction failures. No attendance is automatically approved.
- Quantitative performance/concurrency thresholds were not specified by the sponsor. Test the intended workload on KSU; do not present a fabricated performance guarantee.

Immediate roadmap: resolve the four event questions and final staff reviews; settle email acceptance scope; finish sponsor walkthrough and defect sign-off; approve/merge the delivery PR; transfer hosting and maintenance ownership. Later work can add supplied CDSA/history data, university-approved identity integration, live calendar subscriptions and broader extraction evaluation.
