# Working on ChefDate

- At the start of every ChefDate task, read [UPDATES.md](UPDATES.md) and check Git status. Apply the security requirements below throughout design, implementation, review, and verification.
- Use the history to locate the relevant files. Expand your review when dependencies, verification, or a discrepancy with the history calls for it.

## Scope and the verified baseline

- Preserve the verified booking flow on `main`. It includes the catalog, editable review, server pricing and tax, simulated checkout, booking status by private code or account, and staff booking decisions.
- Identify the assigned story or mini-task and its acceptance criteria before editing. Keep each change focused on one mini-task and its integrations. Use `main` to reproduce the published app. For new stories, use the team's designated branch and check that it contains the features your work needs.
- Add new functionality in focused modules. Keep previously validated source files intact unless the user explicitly authorizes edits to them. When a story needs an existing integration point, explain the smallest edit needed, its impact on current callers, and how you will verify it before editing the baseline.
- Preserve existing work by other contributors, including uncommitted changes. Keep unrelated cleanup, renames, reformatting, dependency upgrades, and generated files out of the change. Keep released migrations intact and use new migrations for approved schema changes.

- Review preserves the draft when returning to edit. The explicit Simulate payment action submits the booking. Django calculates the quote, platform fee, and tax from validated inputs and recalculates the amount before saving. Simulated checkout saves the payment outcome and booking together.

## Integration map

- [Django routes](backend/config/urls.py) include bookings, catalog, and the existing Admin. [Booking routes](backend/bookings/urls.py) connect checkout, quotes, and status. [Pricing](backend/bookings/pricing.py) and [persistence](backend/bookings/booking_persistence.py) own the calculation and atomic writes.
- [Status handlers](backend/bookings/status_views.py) authorize account reads through the current user and guest reads through a private code. Checkout assigns the authenticated owner on the server. Keep code digests server-side and keep private codes out of URLs and logs.
- [React routing](frontend/src/App.jsx) connects booking, cuisine, account, status, and staff views. [The booking client](frontend/src/bookings/bookingApi.js) handles same-origin CSRF and booking responses. [Contributor setup](CONTRIBUTING.md) covers local development and the approved Neon connection.
- [Account handlers](backend/accounts/views.py) use Django's user model and session authentication. [Staff handlers](backend/bookings/staff_views.py) and [Django Admin](backend/bookings/admin.py) enforce booking permissions. Verify that guests, customers, and staff without the required permission are denied protected actions.

## Code structure

- Follow the existing project structure and give each new module one responsibility. Keep entry points focused on wiring. Keep request handling, validation, persistence, business rules, and rendering in the components that own them.
- Keep functions short enough to follow in one pass. Use descriptive names, straightforward control flow, and small components organized by feature. Reuse existing logic, including tested helpers. Add a function or module when it makes the code easier to understand or maintain, and split files that accumulate unrelated responsibilities. Avoid unused code, duplication, unnecessary dependencies, and unrelated refactoring.
- Write new or edited project content in English, including identifiers, source filenames, comments, docstrings, tests, UI text, validation messages, documentation, `UPDATES.md` entries, and commit messages. Keep the supplied filenames in `images/` and map them to English cuisine names when implementing the frontend.
- Preserve the public API, booking statuses, data compatibility, and permission checks relied on by existing callers. When a story requires a contract change, include the affected clients, existing records, and migration or rollback implications in the review.

## Security and infrastructure

- Review data and trust boundaries against applicable OWASP ASVS requirements. Deny access by default and enforce ownership and role checks in Django for protected reads, writes, downloads, and exports.
- Use Django authentication, password hashing, CSRF protection, the ORM, and template escaping. Parameterize raw SQL and escape output for its context. Validate contact, location, event date, and fictitious payment inputs on the server. Reject past dates, return field-level validation errors without echoing sensitive values, and rate-limit sensitive flows. Restrict upload types and sizes and authorize access to private uploads.
- Minimize collected data and allowlist response fields. Use documented fictitious payment inputs and keep raw card data out of storage, responses, logs, and analytics. Keep credentials, signing keys, tokens, database URLs, private data, exports, and `.env` files out of Git, frontend builds, logs, screenshots, and agent output. Use environment variables or an approved secrets manager. Report exposed secrets by location and prioritize revocation or rotation.
- Use synthetic data and isolated local settings for routine tests. Keep development, test, and hosted data and credentials separate. Before a migration or data write, verify the environment, database engine, and target database or branch without displaying the connection string. Review the migration and recovery steps. Use a dedicated Neon demo database, TLS with server identity verification, a least-privileged runtime role, and separate schema credentials. Restrict access to private files and backups and encrypt them.
- Treat changes to shared services, database schemas or data, deployment settings, credentials, DNS, and GitHub access as separate operations. Use the target and operation the user authorized. Before changing it, identify the impact, rollback, and verification.
- For public hosting, use a production server, `DEBUG=False`, explicit `ALLOWED_HOSTS`, HTTPS, and a securely supplied `DJANGO_SECRET_KEY`. Fail startup if required production secrets are missing. Restrict trusted origins, keep session cookies `HttpOnly`, use secure cookies and an appropriate `SameSite` policy, and set appropriate security headers, including CSP and HSTS once HTTPS is verified. Return generic public errors and keep sanitized diagnostics in restricted logs.
- Verify HTTPS, hosts, cookies, and CSRF on the intended routes. Run Django's deployment check against the target settings. Keep local startup usable. Review advisories when dependencies change and keep dependency lockfiles under version control.

## Verification and traceability

- Run the relevant baseline and story checks before committing. For backend changes, use `uv run --locked python manage.py test --settings=config.settings_test` from `backend/`. Check migration consistency with `makemigrations --check --dry-run` using the same settings when model code changes. For frontend changes, run `npm ci` and `npm run build` from `frontend/` and exercise the affected flow. For protected features, verify that authorized actions succeed and that unauthorized actions are denied.
- Work on a dedicated branch for the story. Review the diff and staged files for scope, credentials, private data, and weakened controls. Preserve shared history and use ordinary pushes when publication is authorized. Coordinate any requested rewrite, deletion, or forced update with the repository owner.
- Add an entry at the top of `UPDATES.md` with the date, changed files, and checks performed and their results.
- Prepare one focused Git commit per mini-task. Provide exact Git staging commands that stage only the files and `UPDATES.md` entry for that change, and provide an English commit message. Identify the story or requirement in the message when applicable. The repository owner makes commits and pushes unless they authorize the agent to do so.
<!-- VA -->
