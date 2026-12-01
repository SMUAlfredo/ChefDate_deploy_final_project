# Working on ChefDate

- At the start of every ChefDate task, read [SECURITY_RULES.md](SECURITY_RULES.md) and [UPDATES.md](UPDATES.md), and check Git status. Use `SECURITY_RULES.md` as the source for security requirements throughout design, implementation, review, and verification. Use `UPDATES.md` to understand the current state of the project and Git status to identify work in progress.
- Use the history to locate the relevant files. Expand your review when dependencies, verification, or a discrepancy with the history calls for it.

## Scope and the verified baseline

- Preserve the verified booking flow on `main`. It includes the catalog, editable review, server pricing and tax, simulated checkout, booking status by private code or account, and the existing Django Admin. REQ-07 still needs each collaborator's setup confirmation. Record their confirmation only after they provide it.
- Identify the assigned story or mini-task and its acceptance criteria before editing. Keep each change focused on one mini-task and its integrations. Use `main` to reproduce the published app. For new stories, use the team's designated branch and check that it contains the features your work needs.
- Add new functionality in focused modules. Keep previously validated source files intact unless the user explicitly authorizes edits to them. When a story needs an existing integration point, explain the smallest edit needed, its impact on current callers, and how you will verify it before editing the baseline. Carry on with independent work while that decision is pending.
- Preserve existing work by other contributors, including uncommitted changes. Keep unrelated cleanup, renames, reformatting, dependency upgrades, and generated files out of the change. Keep released migrations intact and use new migrations for approved schema changes.

### Sprint One behavior and remaining scope

| Story | Baseline or remaining work |
| --- | --- |
| US-05 | Review preserves the draft when returning to edit and performs no booking write. The explicit Simulate payment action submits the booking. |
| US-06 | Authorized staff can confirm bookings through Django Admin. Manual chef assignment and a custom staff page remain separate work. |
| US-07 | Django calculates the quote, platform fee, and tax. Review displays the resulting total and checkout recalculates it before saving. |
| US-08 | Simulated checkout saves the payment outcome with a Pending booking. Keep payment data fictitious and raw card inputs out of storage and logs. |
| US-09 | Complete server-side validation for email, phone, country, postal or ZIP code, and fictitious card type, number, and expiry. Reject past events and return field-level feedback. |
| US-10 | Prepare the Django Render service, React Netlify site, and isolated Neon demo database. Verify HTTPS, cookies, and CSRF on the intended routes. |

## Integration map

- [Django routes](backend/config/urls.py) include bookings, catalog, and the existing Admin. [Booking routes](backend/bookings/urls.py) connect checkout, quotes, and status. [Pricing](backend/bookings/pricing.py) and [persistence](backend/bookings/booking_persistence.py) own the calculation and atomic writes.
- [Status handlers](backend/bookings/status_views.py) authorize account reads through the current user and guest reads through a private code. Checkout assigns the authenticated owner on the server. Keep code digests server-side and keep private codes out of URLs and logs.
- [React routing](frontend/src/App.jsx) selects booking, cuisine, and status views. [The navigation](frontend/src/SiteHeader.jsx) reserves a Profile entry for the team. [The booking client](frontend/src/bookings/bookingApi.js) handles same-origin CSRF and booking responses. [Contributor setup](CONTRIBUTING.md) covers local development and the approved Neon connection.
- For account creation and login, use Django's existing user model and session authentication. Wire the account API through the project routes and connect the frontend through App. For viewing and editing a profile, resolve the record through the authenticated user and allowlist editable fields. Replace the Profile placeholder when those routes work.
- For a custom staff confirmation page, use [Django Admin](backend/bookings/admin.py) as the existing reference. Check staff and booking permissions in Django, protect the update with CSRF, and test the Pending-to-Confirmed transition. Verify access for authorized staff and denial for customers, guests, and staff without the required change permission.

## Code structure

- Follow the existing project structure and give each new module one responsibility. Keep entry points focused on wiring. Keep request handling, validation, persistence, business rules, and rendering in the components that own them.
- Keep functions short enough to follow in one pass. Use descriptive names, straightforward control flow, and small components organized by feature. Reuse existing logic, including tested helpers. Add a function or module when it makes the code easier to understand or maintain, and split files that accumulate unrelated responsibilities. Avoid unused code, duplication, unnecessary dependencies, and unrelated refactoring.
- Write new or edited project content in English, including identifiers, source filenames, comments, docstrings, tests, UI text, validation messages, documentation, `UPDATES.md` entries, and commit messages. Keep the supplied filenames in `images/` and map them to English cuisine names when implementing the frontend.
- Preserve the public API, booking statuses, data compatibility, and permission checks relied on by existing callers. When a story requires a contract change, include the affected clients, existing records, and migration or rollback implications in the review.

## Security and infrastructure

- Enforce validation and permissions in Django for each protected action. Keep CSRF protection, template escaping, parameterized ORM access, and explicit response fields. Configure only the trusted hosts and origins needed for the feature. Keep secrets and private data out of source files, logs, screenshots, and frontend builds.
- Use synthetic data and isolated local settings for routine tests. Before any migration or data write, confirm the environment, database engine, and intended database or branch without displaying the connection string. Use a dedicated Neon demo database for US-10. Use the least-privileged runtime role and separate credentials for schema changes.
- Treat changes to shared services, database schemas or data, deployment settings, credentials, DNS, and GitHub access as separate operations. Use the target and operation the user authorized. Before an authorized shared change, identify its impact, how to roll it back, and how to verify the result. Prepare and test unrelated work locally while a shared change is pending.
- Follow the production settings in `SECURITY_RULES.md` for public hosting. Keep deployment secrets on the server. Verify HTTPS, hosts, cookies, and CSRF routing in the intended environment and run Django's deployment check against its settings. Keep the local development entry points usable.

## Verification and traceability

- Run the relevant baseline and story checks before committing. For backend changes, use `uv run --locked python manage.py test --settings=config.settings_test` from `backend/`. Check migration consistency with `makemigrations --check --dry-run` using the same settings when model code changes. For frontend changes, run `npm ci` and `npm run build` from `frontend/` and exercise the affected flow. For protected features, verify that authorized actions succeed and that unauthorized actions are denied.
- Work on a dedicated branch for the story. Review the diff and staged files for scope, credentials, private data, and weakened controls. Preserve shared history and use ordinary pushes when publication is authorized. Coordinate any requested rewrite, deletion, or forced update with the repository owner.
- Before handoff, review the diff, run the relevant checks, and add an entry at the top of `UPDATES.md` with the date, changed files, what changed, checks actually run and their results, and remaining work. Reference the entry in the handoff.
- Prepare one focused Git commit per mini-task. Provide exact Git staging commands that stage only the files and `UPDATES.md` entry for that change, and provide an English commit message. Identify the story or requirement in the message when applicable. The repository owner makes commits and pushes unless they authorize the agent to do so.
<!-- VA -->
