# Change history

Entries are listed newest first. Each entry summarizes the change, the relevant files, the checks performed, and any remaining work.

## 2026-12-06 - US-06 refresh pending bookings during the demo

- Updated `frontend/src/staff/BookingAdmin.jsx` to fetch pending bookings every five seconds while Admin is visible. The list preserves the existing selection and pauses while a booking decision is being prepared or submitted.
- Passed the locked npm install, Vite build, and an Edge check on local SQLite. A separate guest checkout appeared without reloading, kept the administrator's existing selection, and showed the confirmation to the guest after the administrator accepted it.
- Updated `DEPLOYMENT.md` to include the same two-session check on the public site after release.

## 2026-12-06 - US-06 and US-10 release verification

- Completed the staff detail response and UI with the stored pricing breakdown and simulated payment result. Fixed the relation alias used to read the payment outcome. Booking details stay limited to authorized staff and use non-cacheable responses.
- Hardened the administrator provisioning command against password prompts that would echo input. Updated `DEPLOYMENT.md` with the Neon migration order, hosted administrator setup, runtime permissions, manual Render and Netlify deploy steps, and the hosted smoke test.
- Passed 67 Django tests on in-memory SQLite, the migration consistency check, static asset collection, the locked npm build, Netlify proxy generation, and Edge checks at 375 px and 1440 px. With production Django settings and an isolated PostgreSQL 17 database over verified TLS, exercised a legacy booking and the new migration, checkout with a runtime role, authorized detail reads, denied unauthorized requests, stale-batch rollback, and persistent confirmation and cancellation after reconnecting. The deployment check reported the existing HSTS subdomain and preload warnings.
- The local demo password is rejected by Django's password validators and stays in the ignored local credential file. Hosted activation remains pending because the Neon, Render, and Netlify accounts are unavailable from this workspace.

## 2026-12-06 - US-06 expand individual pending booking details

- Added a compact View details button to each pending row in `frontend/src/staff/`. Details load on demand, and expanding or closing a row preserves the booking selection.
- Added a protected, non-cacheable detail route in `backend/bookings/urls.py` and `staff_views.py`. The summary stays compact and the detail response includes only approved contact, event, chef, add-on, allergy, and total fields.
- Passed all 66 Django tests on in-memory SQLite, the locked npm install, and the Vite build. Edge verified the button placement, independent disclosure, and unchanged selection at 375 px and 1440 px. The local demo is running with the change for review.

## 2026-12-06 - US-06 decision messages and admin navigation

- Updated the booking decision API, customer status response, and staff and customer React views to accept an optional shared message or individual messages for confirmations and cancellations. Migration `0007_booking_confirmation_message` adds confirmation messages and preserves existing cancellation reasons.
- Updated `App.jsx`, `SiteHeader.jsx`, and `AccountPage.jsx` so the navigation shows Admin before Home for sessions with the booking management permission.
- Passed all 65 Django tests on in-memory SQLite, the migration consistency check, the locked npm install, the Vite build, and Edge checks at 375 px with synthetic records. Verified Admin visibility after sign-in and refresh, its removal after sign-out, denial for customers, and correct messages for a shared confirmation and individual cancellations.
- Backed up and migrated the isolated local demo database, preserving existing decisions, and added four new synthetic pending bookings for review. Updated `DEPLOYMENT.md` for migration `0007`. Hosted release remains pending.

## 2026-12-06 - Move password visibility into the input

- Updated `frontend/src/accounts/AccountPage.jsx` and added `frontend/src/accounts/accountFields.css` to place a compact, accessible eye toggle inside the sign-in and signup password fields.
- Passed the locked npm install, Vite build, and Edge checks at 375 px and 1440 px. Verified placement, keyboard activation with Space, mouse toggling, and preservation of typed values.
- The running local demo includes the change and is ready for review before deployment.

## 2026-12-06 - US-06 booking administration and US-10 redeploy preparation

- Added password visibility controls for sign-in and both signup password fields in `frontend/src/accounts/AccountPage.jsx`. Connected the authenticated account and React router to `frontend/src/staff/`.
- Added booking administrator provisioning, permission checks, and a CSRF-protected Pending queue and bulk decisions in `backend/bookings/`. Migration `0006_booking_cancellation` stores cancellations and optional customer-facing reasons. Account and private-code status display those decisions through `status_views.py` and `BookingStatus.jsx`.
- Brought the team's production settings, locked Gunicorn and WhiteNoise dependencies, Render blueprint and Netlify API proxy onto the release. Documented migration, provisioning, and release checks in `DEPLOYMENT.md`. Created a local booking administrator in the isolated demo SQLite database.
- Passed all 64 Django tests on in-memory SQLite, migration consistency, locked npm install, Vite build, Netlify proxy generation, static collection, and a 375 px Edge smoke test with synthetic bookings. Local production-settings checks passed for HTTPS redirect, allowed hosts, secure CSRF cookies, and trusted and untrusted origins. Django's deployment check reported two existing host-scoped HSTS warnings for subdomains and preload.
- Hosted work remains to apply the migration and provision the booking administrator on the verified Neon demo branch, redeploy Render and Netlify, and test the hosted HTTPS and session flow.

## 2026-12-01 - Share booking form error formatting

- Moved the existing form error formatting from backend/bookings/forms.py to backend/bookings/json_request.py, and reused it in views.py and quote_views.py.
- Combined the checkout form error responses while preserving the precedence of raw JSON field checks. Existing validation rules, response codes, and field names were preserved.
- All 59 Django tests passed before and after on in-memory SQLite. Eight quote and checkout error examples matched their previous status codes and JSON payloads, and the diff check passed.
- Ready for local review and commit.

## 2026-12-01 - Consolidate catalog views and group backend tests

- Moved the add-on and photo endpoints into catalog/views.py and updated catalog/urls.py. Verified that all three handler bodies, decorators, and URL patterns match the baseline.
- Moved 11 test modules into tests packages under accounts, bookings, and catalog. Changed relative imports to match the new package level.
- All 59 Django tests passed before and after the refactor on in-memory SQLite. The migration dry run reported no changes and the diff check passed.
- This change is ready for local review. Deployment packaging is outside its scope.

## 2026-12-01 - Complete the backend revision

- Reviewed all 62 tracked Python files and completed the review in the five files under backend/accounts.
- Verified identical Python syntax trees for the edited files. All 59 Django tests passed on in-memory SQLite, and the diff check passed.
- Existing story and deployment follow-ups remain open.

## 2026-12-01 - Project revision

- Reviewed booking, catalog, and Django configuration files under backend, React source and startup files under frontend, and repository documentation.
- All 59 Django tests passed using in-memory SQLite. The migration dry run found no changes. The locked npm install and Vite build passed, and all nine build files matched the baseline byte for byte. The diff check passed.
- Existing story and deployment follow-ups remain open.

## 2026-11-30 - Add the AAK ChefDate logo

- Added the AAK monogram beside the ChefDate name in `frontend/src/SiteHeader.jsx` and styled it in `frontend/src/styles.css`.
- Passed the locked npm install and production build. Edge verified the logo and Home and Account navigation at 375px and 1440px in the local preview. Hosted verification remains pending.

## 2026-11-30 - Add customer login and signup

- Added sign-in, signup, and sign-out to the existing Django session flow in `backend/accounts/` and wired the account API in `backend/config/urls.py`. Django validates registration and hashes passwords. Account writes require CSRF, and the session response returns only the current username.
- Added `frontend/src/accounts/AccountPage.jsx` and `accountApi.js`. Wired the Account link and the login and signup routes in `frontend/src/SiteHeader.jsx` and `App.jsx`. The signed-in page links to the existing booking status page.
- Passed the locked npm install, production build, and all 59 Django tests with in-memory SQLite. Edge verified mobile signup, failed and successful login, sign-out, session persistence, the status link, and the existing guest booking and lookup flow.
- Public deployment remains unverified. The rate limiter uses Django's configured cache. A multi-worker deployment needs a shared cache for a limit across workers.

## 2026-11-30 - Restore the public homepage

- Restored the previous homepage in `frontend/src/HomePage.jsx` and scoped its styles in `frontend/src/homePage.css`. Updated `frontend/src/App.jsx` and `frontend/src/SiteHeader.jsx` to show the homepage at the root and add a Home link beside the existing navigation.
- Passed the locked npm install, production build, and all 55 Django tests under `config.settings_test`. Edge verified the homepage at 375px and 1440px, image loading, both booking buttons, cuisine and chef selection, draft retention, server quote, simulated payment, guest status lookup, and the direct booking link. Browser data used a synthetic catalog and in-memory SQLite.
- Reviewed the integration on `feature/restore-homepage` against Alfredo's `main`. Publishing to GitHub remains pending.

## 2026-11-30 - Document backend functions and classes

- Added visible Python comments to 36 operational functions and 28 classes across the booking, catalog, configuration, and startup modules. Replaced dated Django migration headers with comments explaining what each migration does.
- All 55 Django tests passed on in-memory SQLite. The migration dry run reported no changes. The Python and migration logic is unchanged.

## 2026-11-30 · Document operational Python functions

- Added or clarified function docstrings in 20 Python files under `backend/bookings/`, `backend/catalog/`, `backend/config/settings.py`, and `backend/start_local.py`. Confirmed all 36 operational functions are documented, including the existing management entry point. Test files and migrations were unchanged.
- Compared Python syntax trees with function docstrings removed to verify the changes are documentation-only. All 55 Django tests passed on in-memory SQLite and the migration dry run reported no changes.

## 2026-11-30 · Restore the Profile navigation placeholder

- Restored the Profile placeholder in `frontend/src/SiteHeader.jsx` and its styles in `frontend/src/styles.css` as the team's future integration point. The booking quote, receipt and status changes were unaffected. Profile pages and authentication remain separate work.
- Passed the locked npm install and Vite build in an isolated copy. Verified that the resulting JavaScript and CSS include the restored placeholder and styles.

## 2026-11-30 · Restore current booking tax, receipt and status in local development

- Found that the running Django process predated the tax and booking-code changes. It returned a CAD 358.23 untaxed quote and HTTP 404 for the status route. Restarted local Django with reload enabled and relaunched Vite. Through the active Neon-backed application, verified CAD 50.15 tax, CAD 408.38 total, and the expected guest HTTP 401. No booking was written to Neon.
- Updated `frontend/src/bookings/bookingApi.js` to derive tax from the server total, subtotal and fee, reject inconsistent quotes, validate the receipt code, and distinguish a missing lookup route from an invalid code. Updated `BookingForm.jsx` and `BookingStatus.jsx` so an incomplete receipt shows a code message and the guest input remains available if account status fails. Styled the navigation and receipt links in `frontend/src/styles.css`.
- The isolated locked npm install and Vite build passed. Node checks covered current and pre-tax quote shapes, acknowledgement validation and lookup error handling. Chrome on in-memory SQLite verified the guest input after an account-route failure, visible button styling, a new booking code, Pending and Confirmed lookup, and automatic signed-in status.
- Removed the inactive Profile placeholder in `frontend/src/SiteHeader.jsx` and its unused styles from `frontend/src/styles.css`. Rebuilt and repeated the isolated browser check. Stopped the previous background development servers, verified that `npm run dev` starts Django and Vite with the Neon-backed catalog and quote, and verified that stopping the test frees ports 8000 and 5173.

## 2026-11-30 · Apply booking-code migration to Neon development

- Matched the configured PostgreSQL endpoint to the previously verified Neon `development` branch and `neondb`, confirmed TLS verification and migration-role permissions, and found only `bookings.0005_booking_code_and_owner` pending. The migration file was unchanged.
- Applied `0005` in one transaction. Verified the nullable booking-code digest and owner columns, the unique digest constraint, the account foreign key, and all six existing reservation rows. After commit, the migration plan was empty. Read-only Django checks verified catalog access and rejection of unauthorized status reads and invalid codes. No test booking was written to Neon.
- All 55 Django tests passed in memory and model state matched the migrations. Public hosting and any distinct deployment database still require separate verification.

## 2026-11-30 · Add booking status by private code or account

- Updated `backend/bookings/models.py`, `booking_persistence.py`, `views.py` and migration `0005_booking_code_and_owner.py` to generate a private code, store its unique digest, and save an authenticated Django account as the owner. The numeric booking ID stays in the existing response body and the code is returned once in a response header.
- Added `status_access.py`, `status_views.py`, `urls.py` wiring and `test_status.py`. A CSRF-protected guest lookup returns an allowlisted record for the code. The account endpoint filters by the authenticated owner. Both paths exclude contact details, street address and allergy notes, and send no-store responses.
- Added the status page and connected `frontend/src/App.jsx`, `SiteHeader.jsx`, `bookings/BookingStatus.jsx`, `BookingForm.jsx` and `bookingApi.js`. Updated the local English Word guide with account integration and migration notes. The login and staff pages remain separate work.
- Passed 55 Django tests on in-memory SQLite and the migration consistency check. Migration 0005 forward, reverse and reapply preserved an existing synthetic booking. The locked npm install, build and Chrome checks passed for guest code lookup, Pending and Confirmed, and automatic authenticated lookup. No Neon schema change or data write was made. Existing reservations have no retroactive code or owner.

## 2026-11-30 · US-07 and US-08 Add tax to the booking review and simulated payment

- Updated `backend/bookings/pricing.py`, `quote_views.py` and `frontend/src/bookings/BookingReview.jsx` to apply 14% tax to the subtotal plus the platform fee, round it to cents, and show it before the estimated total. The existing snapshot and simulated payment store the new total. Earlier amounts are preserved. The change requires no migration.
- Updated the pricing, quote, booking snapshot and simulated-payment assertions in `backend/bookings/`. All 52 Django tests passed and the migration dry run reported no changes. An isolated npm install and Vite build passed. Chrome on in-memory SQLite verified CAD 50.15 tax and a CAD 408.38 estimate for six guests with both add-ons, then saved one simulated payment for CAD 408.38. Neon was untouched.
- Updated the local English Word guide with the calculation and a final handoff for account creation, sign-in, profile editing, customer booking status and staff-only confirmation. Verified 13 linked sections and 64 source excerpts. Those account and staff pages remain for the team to implement.

## 2026-11-30 · Review checkout and validate booking acknowledgements

- Reviewed the frontend checkout, Django request validation, CSRF, quote calculation, atomic persistence, catalog reads and Admin permissions. Simplified submission wiring in `frontend/src/bookings/BookingForm.jsx` and required a positive safe integer booking ID before displaying success in `bookingApi.js`. Updated `CONTRIBUTING.md` to use the current application on `main`.
- All 52 Django tests passed in memory. The locked npm install and Vite build passed in an isolated copy. Chrome at 375 pixels verified that a malformed HTTP 201 preserves the draft without retrying, and that a valid simulated checkout saves exactly one Pending booking and matching payment. No Neon writes were made.
- Django's deployment check under isolated development settings reported six warnings covering HTTPS, HSTS, secure cookies, debug and allowed hosts. Public deployment settings and verification remain pending.

## 2026-11-30 · US-05 and US-08 Submit bookings through simulated payment

- Updated `frontend/src/bookings/BookingForm.jsx` so the only form submission action opens Review booking, including when the user presses Enter. Updated `BookingReview.jsx` and `bookingReview.css` so the review offers only Back and Simulate payment.
- Back preserves the draft and restores focus. Simulate payment requires a current quote and sends `simulate_payment: true` in one request. The existing API saves the Pending booking and its simulated payment together, and the frontend shows the booking ID after success.
- Passed the locked npm install and Vite build in an isolated frontend copy. In Chrome at 375 pixels with in-memory SQLite, verified that a missing chef or failed quote blocked submission, Back preserved the draft, and repeated clicks on Simulate payment saved exactly one booking and one matching CAD 358.23 simulated payment. Neon was untouched.

## 2026-11-30 · Document Neon onboarding for collaborators

- Updated `CONTRIBUTING.md` with Neon access and role selection, private configuration, a read-only connection check, migration-plan review, combined startup, and REQ-07 confirmation steps. The published checklist uses placeholders.
- Ran the documented PostgreSQL reachability check and verified an empty migration plan against the configured Neon development database. No schema or data was changed. Collaborator confirmations remain pending until each person reports their own result.
- Expanded the private English Word guide with 12 linked sections, 60 source excerpts checked against Git, a walkthrough of the local launcher, and the verified Neon connection command. Validated the Word package and kept it local. Word rendering was not checked.

## 2026-11-30 · Start Django with the local booking frontend

- Found that the running Vite server returned HTTP 502 because Django was absent on port 8000. Read-only checks of the configured Neon database found six cuisines, 18 chefs, six photos, and the booking and sequence privileges required for inserts.
- Updated `frontend/package.json`, added `frontend/scripts/start-local.mjs` and `backend/start_local.py`, and documented startup in `README.md` and `CONTRIBUTING.md`. The combined command starts Django, waits for the catalog, and then starts Vite. The standalone Vite command remains available.
- All 52 Django tests passed on in-memory SQLite. The locked frontend install and build passed in an isolated copy. Through the launcher and Vite proxy, an isolated SQLite integration check verified catalog and CSRF responses, a rejected POST without a token, an HTTP 201 booking with a simulated payment, and release of both ports. The temporary test database was still open when the test harness attempted cleanup.
- Restored the running local frontend and checked the Neon-backed catalog, JPEG, CSRF token and CAD 339.25 quote through Vite. No live booking or schema change was made.

## 2026-11-30 · Prepare the private ChefDate technical guide

- Created the local, editable `ChefDate - Guia tecnica.docx` with the backend file inventory, database relationships, migration and catalog setup, Neon connection settings with placeholders, and the React booking flow.
- Reviewed the guide against source and the recorded Neon development result. Validated all six Word package XML parts, the eight sections, and the absence of live credential values and test code in the guide. No application source or database changes were made. Word rendering and public hosting were not verified in this task.
- Published the pending Neon verification history on `feature/simulated-payment` and matched its remote head to `e11bceb`. The private guide stays local. Public deployment verification remains pending.

## 2026-11-26 · Verify the Neon development booking smoke test

- Matched Django's PostgreSQL endpoint to the confirmed ChefDate `development` branch in Neon Console. Applied the five reviewed migrations to `neondb` in one transaction and verified that the applied history was consistent and the migration plan was empty.
- Seeded six demo cuisines and 18 chefs and imported six cuisine JPEGs in one transaction. Verified the expected catalog prices and that the stored photos matched the source files.
- Verified in local Chrome that Simulate payment returned HTTP 201 and booking ID `6` for the only smoke-test booking. The saved booking was Pending, with `demo-neha-sen`, Cleaning, Waitstaff, a CAD 339.25 snapshot, and a successful simulated payment for CAD 339.25. The booking remains in place for later cleanup.
- The initial browser attempt left no booking. Verified the database before retrying and removed all temporary runtime permissions and logins used for the smoke test. The 52-test Django suite ran separately on in-memory SQLite.

## 2026-11-26 · Check the existing Neon database before the smoke test

- Confirmed that Django loads the existing Neon PostgreSQL configuration from `backend/.env` with no shell override and requires TLS server verification. `SELECT 1`, `showmigrations`, and `migrate --plan` ran on `neondb` with read-only transactions. The migration graph had no conflicts, and applied dependencies were consistent.
- The live plan lists, in order, `catalog.0001_initial_catalog`, `bookings.0002_preferred_chef`, `bookings.0003_booking_price_snapshot`, `bookings.0004_simulated_payment`, and `catalog.0003_cuisine_photo`. Console target verification, schema changes, catalog validation, and the single smoke booking are pending.
- Compared the Neon Console screenshot to Django's effective settings. The `production` branch screenshot shows the same database name but a different compute hostname. The write target remains unverified.
- All 52 Django tests passed using `config.settings_test` on in-memory SQLite. The isolated React build passed with `npm ci --offline` and `npm run build`.

## 2026-11-26 · US-08 simulated payment in booking review

- Updated `frontend/src/bookings/BookingReview.jsx` and `bookingReview.css` to show the current Django estimate beside Simulate payment. The action requires a chef and a successful quote for the current draft. Ordinary booking stays available when its selections are valid.
- Updated `BookingForm.jsx` to submit the draft with `simulate_payment: true` through the existing booking client. Both actions are disabled during submission. Success shows the ID, Pending status, and that no payment was charged. Rejections preserve the draft, and failed acknowledgements prompt the user to check the booking before trying again.
- Passed `npm ci --offline` and `npm run build` in an isolated frontend copy. In Chrome at 375 pixels with seeded Django and in-memory SQLite, verified quote freshness, a single Pending booking with a matching confirmation ID and CAD 339.25 payment and snapshot, an ordinary booking without a payment, and draft retention after a rejection. Simulating a lost acknowledgement after the database write caused no automatic retry.

## 2026-11-26 · US-08 simulated booking payment

- Updated `backend/bookings/views.py` and added `payment_validation.py` to accept the optional JSON boolean `simulate_payment`. A simulation requires a valid chef and accepts booking details and selections only. The server calculates the amount, and the booking remains Pending with the existing `201` response. Omitted and false flags retain the ordinary booking behavior.
- Added `SimulatedPayment` in `models.py` and migration `0004_simulated_payment.py`. Updated `booking_persistence.py` to record the simulated outcome and its CAD amount in the same transaction as the booking and price snapshot.
- Added `test_simulated_payment.py`. All 52 Django tests passed with `config.settings_test` on in-memory SQLite. Tests verified the CAD 339.25 payment, rejected requests and CSRF enforcement, and rollback of the booking and snapshot on a payment write failure. `makemigrations --check --dry-run` found no changes. Applying, reversing, and reapplying the migration preserved an existing booking and snapshot. React checkout and payment-result display remain pending.

## 2026-11-26 · US-07 price additional chef guests

- Added the five-guest base-price policy to `frontend/src/cuisines/CuisineChefs.jsx`. Updated `frontend/src/bookings/BookingReview.jsx` and `bookingApi.js` to send the guest count when requesting a quote.
- Updated `backend/bookings/pricing.py`, `quote_forms.py`, `quote_views.py`, and `views.py` to add 10% of the chef's base price per guest above five. Django rounds the adjusted chef price to cents before applying the platform fee. Quotes that omit the guest count retain base pricing. Bookings store the adjusted price in the existing snapshot.
- All 45 Django tests passed on in-memory SQLite, including added checks in `test_pricing.py`, `test_quote.py`, and `test_booking_pricing.py`. The frontend install and build passed. In Chrome at 375 pixels with seeded Django and in-memory SQLite, verified the picker notice, quotes of CAD 339.25, CAD 358.23, and CAD 377.20 for five, six, and seven guests with `demo-neha-sen` and both add-ons, and a matching Pending snapshot at seven guests. Simulated payment remains pending.

## 2026-11-26 · US-07 submit selected booking add-ons

- Updated `frontend/src/bookings/BookingForm.jsx` and `BookingReview.jsx` to send the same add-on slugs for quotes and booking requests. The form and review require a chef when add-ons are selected. Django add-on and chef field errors return the user to the intact draft. Successful requests display the booking ID and Pending status.
- Kept the quantity controls and five-guest coverage note in `BookingAddOns.jsx`. Removed draft-only wording and explained on both screens that the quote and booking request include one unit per selected service. Removed the unused quote hint rule from `bookingReview.css`.
- Passed `npm ci --offline` and `npm run build` in an isolated frontend copy. In Chrome with Django on in-memory SQLite, matched the confirmation ID for `demo-neha-sen` and both add-ons to a Pending booking and its CAD 339.25 snapshot. Verified matching quote and booking selections, draft retention after real Django add-on and chef rejections, successful retry, and the no-chef flow after removing extras. Simulated payment remains pending.

## 2026-11-26 · US-07 save booking price snapshots

- Updated `backend/bookings/views.py` to accept optional `add_on_slugs` and require a valid chef when the selection is nonempty. `add_on_validation.py`, `quote_forms.py`, `quote_views.py`, and `pricing.py` share the quote and booking validation and charge formatting. Django recalculates prices from the catalog and retains the Pending status and `201` booking ID response.
- Added `BookingPriceSnapshot` in `models.py`, migration `0003_booking_price_snapshot.py`, and `booking_persistence.py` to save the selected slugs, charges, and CAD totals in the same transaction as the booking. Requests without a chef still create unpriced bookings.
- Added `test_booking_pricing.py`. All 39 Django tests passed on in-memory SQLite with `config.settings_test`. They verified the CAD 339.25 snapshot, unchanged prices after catalog edits, field errors for invalid selections, rollback on a snapshot write failure, and the original no-chef flow. `makemigrations --check --dry-run` found no changes. A separate SQLite check verified that applying, reversing, and reapplying the migration preserved an existing booking. React submission wiring remains pending.

## 2026-11-26 · US-05 and US-07 booking review and price preview

- Added `frontend/src/bookings/BookingReview.jsx` and `bookingReview.css`. Updated `BookingForm.jsx` to validate required fields before review, keep the draft mounted for editing, and leave booking submission available from both screens. The review lists contact and event details, cuisine, chef, and add-on quantities.
- Updated `BookingAddOns.jsx` to share the catalog display names and `bookingApi.js` to request fresh quotes through the existing CSRF flow. The quote covers one unit per selected add-on slug. Draft add-on selections are for preview only.
- Passed `npm ci --offline` and `npm run build` in an isolated frontend copy. In Chrome at 375 pixels with Django and in-memory SQLite, verified required fields, the CAD 339.25 quote for `demo-neha-sen` with both add-ons, full draft retention, refresh to CAD 281.75 after removing Cleaning, and the failed-quote and no-chef paths. The booking count stayed at zero throughout review and increased only after explicit submission. Simulated payment, checkout, and price persistence remain pending.

## 2026-11-26 · US-07 read-only booking quote endpoint

- Registered `POST /api/bookings/quote/` in `backend/bookings/urls.py`. Added `quote_forms.py` and `quote_views.py` to validate the selections, resolve the chef, and return the server-calculated CAD breakdown as two-decimal strings. The existing CSRF middleware applies to the quote route.
- Extracted the JSON body checks into `backend/bookings/json_request.py` and reused them in `views.py`. The booking creation route accepts requests with or without a chef preference.
- Added `backend/bookings/test_quote.py`. All 32 Django tests passed on in-memory SQLite with `config.settings_test`. The tests verified the CAD 339.25 quote, chef-only pricing, invalid selections, CSRF, and the unchanged booking count. React integration and price persistence remain pending.

## 2026-11-26 · US-07 booking price calculation

- Added `backend/bookings/pricing.py` to calculate a CAD price breakdown from the selected chef's stored price and the fixed catalog prices. It rejects unknown and duplicate add-on slugs and rounds the 15% platform fee to cents with `ROUND_HALF_UP`.
- Added `backend/bookings/test_pricing.py` to cover chef-only pricing, both add-ons, a half-cent fee, and invalid selections. All 26 Django tests passed with `config.settings_test` on in-memory SQLite, including the existing booking and catalog tests.
- Endpoint integration, React integration, and price persistence remain pending.

## 2026-11-26 · Verify the read-only add-on catalog

- Reviewed the existing catalog implementation in `backend/catalog/add_ons.py`, `backend/catalog/add_on_views.py`, `backend/catalog/urls.py`, and `backend/catalog/test_add_ons.py`. `GET /api/catalog/add-ons/` returns `cleaning` at CAD 50.00 and `waitstaff` at CAD 80.00 with two-decimal price strings. The fixed prices are reusable by future server-side pricing.
- Ran `uv run --locked python manage.py test --settings=config.settings_test` from `backend/`. All 21 tests passed on in-memory SQLite, including the add-on response and POST rejection, the existing cuisine catalog, and booking submission. Server-side pricing remains pending.

## 2026-11-26 · Set add-on quantities by guest count

- Updated `frontend/src/bookings/BookingAddOns.jsx`, `frontend/src/bookings/bookingAddOns.css`, and `frontend/src/bookings/BookingForm.jsx` to show the five-guest coverage and unit price and let users increase or decrease Cleaning and Waitstaff independently. Each add-on is optional and its maximum rounds the guest count up to the next group of five. Reducing the guest count caps existing selections at the new maximum.
- Passed `npm ci --offline` and `npm run build` in an isolated frontend copy. In Chrome at 375 pixels with Django on in-memory SQLite, verified the limits for 5, 6, and 11 guests, quantity controls, return from chef selection, HTTP 201 for a booking with a preferred chef, reset after success, and catalog failure handling. Also verified that Vite serves the updated selector and catalog in the local demo.
- The quantities are stored in the draft. Booking persistence and server-side totals remain pending.

## 2026-11-26 · Restore the local demo catalog

- Found that Vite on port 5173 returned HTTP 502 for the chef and add-on catalogs because Django was stopped on port 8000. A read-only check of the local SQLite demo found six cuisines, 18 chefs, and six cuisine photos. The add-on catalog uses fixed prices in Django.
- With approval, backed up the local demo database, rehearsed `bookings.0002_preferred_chef` on a copy, and applied it to the demo database using `config.settings_demo`. Verified the new column, preserved booking IDs, checked SQLite foreign keys, and confirmed both booking migrations were applied.
- Started Django on `127.0.0.1:8000`. Verified HTTP 200 through Vite for the form, both catalog routes, a sample photo, and the booking CSRF route. The catalog returned 18 chefs and both add-ons. Verification covered the local demo. Hosted verification remains pending.

## 2026-11-26 · Optional add-ons in the booking draft

- Added `frontend/src/bookings/BookingAddOns.jsx` and `frontend/src/bookings/bookingAddOns.css`. Mounted the selector in `frontend/src/bookings/BookingForm.jsx`. Cleaning and Waitstaff display their CAD prices from the catalog. Selections stay in the draft when browsing cuisines and reset after a successful booking.
- Passed `npm ci --offline` and `npm run build` in an isolated frontend copy and all 21 Django tests with `config.settings_test` on in-memory SQLite. In Chrome at 375 pixels against the same settings, verified the two catalog prices, selection retention through cuisine and chef navigation, booking creation with HTTP 201 and a preferred chef, checkbox reset, and continued form availability when the catalog request was blocked.
- Saving add-ons with the booking and calculating the total on the server remain pending.

## 2026-11-25 · Read-only demo add-on catalog

- Defined Cleaning at CAD 50.00 and Waitstaff at CAD 80.00 per booking as reusable `Decimal` prices in `backend/catalog/add_ons.py`. Registered `GET /api/catalog/add-ons/` in `backend/catalog/urls.py` and added `backend/catalog/add_on_views.py` to return each slug, display name, and two-decimal price string.
- Added `backend/catalog/test_add_ons.py` to verify both options and prices and check that POST returns `405`. All 21 Django tests passed under `config.settings_test` on in-memory SQLite, including the existing catalog and booking tests. Booking selection and server-side price calculation remain pending.

## 2026-11-25 · Submit the selected chef from React

- Updated `frontend/src/App.jsx` and `frontend/src/bookings/BookingForm.jsx` to send the selected `preferred_chef_slug` through the existing booking client. `cuisine_type` still carries the cuisine display name. Changing cuisines clears an incompatible chef, and requests without a selection omit the slug.
- Updated `frontend/src/bookings/BookingFields.jsx` to display chef field errors beside the picker. Correcting the selection clears the previous chef error, while a successful submission still displays the returned booking ID.
- Passed `npm ci --offline` and `npm run build` in an isolated frontend copy. In Chrome with seeded Django and in-memory SQLite, verified that the returned booking ID referred to a row with the selected chef, that an omitted slug saved a booking with no preference, and that a stale selection produced a real `400` with no booking write. The draft survived the error and resubmission with another chef succeeded. Hosted verification remains pending.

## 2026-11-25 · Save an optional preferred chef in Django

- Added a nullable `Booking.preferred_chef` relation in `backend/bookings/models.py` and migration `backend/bookings/migrations/0002_preferred_chef.py`. The migration depends on the catalog migration that creates chefs. Removing a chef clears the preference and preserves the booking.
- Updated `backend/bookings/forms.py` to accept `preferred_chef_slug` and resolve it against the catalog. React sends the cuisine display name in `cuisine_type`, so the form compares display names case-insensitively. Unknown slugs and cuisine mismatches return field-level errors. The Pending default, existing `201` response, and booking requests without a chef preference were preserved.
- Added API coverage in `backend/bookings/test_preferred_chef.py`. With `config.settings_test` on in-memory SQLite, all 19 tests passed, the migration check found no missing migrations, and apply, rollback, and reapply preserved an existing booking. Sending the slug from React and applying the migration outside the test environment remain pending.
- Rechecked the endpoint from PowerShell using the Django test client with CSRF enforcement and the seeded in-memory catalog. A matching chef and an omitted preference returned `201`, unknown and mismatched chefs returned `400`, and a request without CSRF returned `403`. Rejected requests created no bookings.

## 2026-11-25 · Preferred chef in the booking draft

- Updated `frontend/src/App.jsx` and `frontend/src/cuisines/CuisinesPage.jsx` to open each cuisine's chefs from the nested catalog response. Added `CuisineChefs.jsx` and `chefs.css` under `frontend/src/cuisines/` to show each chef's name, CAD base price per booking, demo rating, and Select chef button.
- Updated `frontend/src/bookings/BookingForm.jsx` and `BookingFields.jsx` to display the cuisine and draft-only chef preference. Switching cuisines clears the previous chef. The booking request keeps its existing payload. Saving the preference in Django remains pending.
- Passed `npm ci --offline` and `npm run build` in an isolated frontend copy. In Chrome with Vite preview and seeded Django on in-memory SQLite, verified all six database photos and all 18 matching chefs with prices and ratings, returning to the cuisine list, draft retention, clearing an incompatible chef, the 375-pixel layout, and a successful booking with the original request fields.

## 2026-11-25 · Cuisine picker and catalog photos

- Added `frontend/src/App.jsx` and the cuisine page and styles under `frontend/src/cuisines/`. Updated `main.jsx`, `BookingForm.jsx`, and `BookingFields.jsx` to open `/#/cuisines` from the Preferred cuisine button. Choosing a cuisine returns to the existing booking draft and supplies `cuisine_type` to the booking API. The six bundled photos remain available if the live catalog cannot load.
- Added six JPEG copies in `frontend/src/cuisines/assets/`. The Mexican, Italian, Indian, Canadian, French, and Spanish copies come from `mexicana.jpg`, `italian.jpg`, `india.jpg`, `canada.jfif`, `francia.jpg`, and `españa.jpg`, respectively. The originals in `images/` were preserved byte for byte.
- Added `CuisinePhoto`, migration `0003_cuisine_photo.py`, the read-only photo route, `load_cuisine_photos`, and backend tests. Added `config/settings_demo.py` for the persistent local SQLite demo and verified six stored JPEGs against the source bytes. The existing Vite instance returned all six JPEGs after Django started on port 8000.
- Passed `npm ci --offline`, `npm run build`, the migration consistency check, and all 15 Django tests. In Chrome with Vite preview and isolated Django, verified all six database photos, six bundled fallbacks, the required cuisine selection, draft preservation through all three return paths, a 375-pixel layout, and a successful booking submission. Neon loading and chef selection remain pending.

## 2026-11-25 · Shared React navigation

- Added `frontend/src/SiteHeader.jsx` and mounted it above the booking form from `frontend/src/main.jsx`. Moved the ChefDate label out of `frontend/src/bookings/BookingForm.jsx` and added header styles in `frontend/src/styles.css`. Book links to the form and is marked current. Profile and Booking Status display as unavailable.
- `npm ci` and `npm run build` passed in an isolated copy after a locked dependency interrupted the checkout install. Restored the missing dependency files, and the checkout build also passed. In local Chrome at desktop and 375-pixel widths, verified the header, Book link, and draft preservation. With synthetic mock API responses, verified required-field validation, retained input on a field error, and confirmation with form reset after success.
- Rebuilt the checkout and repeated the Chrome check against Django on isolated in-memory SQLite. The real booking endpoint returned a field error with `400`, accepted the corrected synthetic request with `201`, and the form displayed the booking ID and reset.
- Profile and Booking Status destinations, cuisine browsing, image mapping, and chef selection remain pending.

## 2026-11-25 · Read-only catalog API

- Added `GET /api/catalog/` in `backend/catalog/views.py` and `backend/catalog/urls.py`, with a route in `backend/config/urls.py`. The response groups chefs by cuisine, orders both levels by slug, and returns CAD prices as two-decimal strings and demo ratings as numbers.
- Added endpoint tests in `backend/catalog/tests.py`. With `config.settings_test` on in-memory SQLite, the seeded response contained six cuisines with three chefs each, the empty response was `[]`, and POST returned `405` without writing records. All three catalog tests and all ten existing booking tests passed.
- Frontend integration and hosted verification remain pending.

## 2026-11-25 · Consolidate the initial catalog migrations

- Added `backend/catalog/migrations/0001_initial_catalog.py`. New databases create `Cuisine` and `Chef` in one migration. Kept both original catalog migrations for existing databases and retained the booking migration in its own app.
- Verified fresh, partially migrated, and fully migrated histories in isolated SQLite with `config.settings_test`. Existing rows were preserved, the fresh catalog seeded six cuisines and 18 chefs, Django found no missing migrations, and all ten booking tests passed. Verification on a shared database remains pending.

## 2026-11-25 · Local SQLite setup instructions

- Organized `README.md` into a local SQLite setup section and a separate Django startup section. Added comments explaining the database guard, dependency setup, migrations, and optional demo seed. Included a temporary SQLite example that migrates and seeds in one Django process.
- Ran the documented in-memory example and verified it created six cuisines and 18 chefs. Verified that the persistent setup stops when a PostgreSQL URL is configured. The seed command must be present in the checkout to run either seed example.

## 2026-11-25 · Demo catalog seed command

- Added `seed_demo_catalog.py` under `backend/catalog/management/commands/` and the two management command package markers. The command seeds six cuisines and three fictional chefs per cuisine using stable slugs and decimal prices and ratings. Matching records are reused, and a conflicting slug aborts the entire transaction.
- Verified on in-memory SQLite with `config.settings_test` that the first run created six cuisines and 18 chefs, the second created zero records, and late conflicts on both cuisine and chef slugs rolled back earlier inserts. Unrelated catalog records, bookings, and users were preserved. All ten booking tests passed.
- The catalog endpoint, React integration, and Neon verification remain pending.

## 2026-11-25 · Chef catalog model

- Added `Chef` in `backend/catalog/models.py` and generated `backend/catalog/migrations/0002_chef.py`. Each chef has a display name, a unique slug, a required cuisine, a decimal base price in CAD per booking, and a decimal demo rating. Django protects cuisines referenced by chefs from deletion.
- Verified with `config.settings_test` on in-memory SQLite that a chef saves with a cuisine and retains its slug after a display name edit. The database accepted a zero price and ratings of 1.0 and 5.0, and rejected duplicate slugs, negative prices, ratings outside that range, and missing cuisines. Applying, rolling back, and reapplying the Chef migration preserved the existing cuisine row.
- All ten booking tests passed, and the migration consistency check found no pending model changes. Fictional catalog records, the catalog endpoint, frontend integration, and Neon verification remain pending.

## 2026-11-25 · Cuisine catalog model

- Added `Cuisine` in `backend/catalog/models.py` with a display name and a unique slug. Registered the app in `backend/config/settings_base.py` and generated `backend/catalog/migrations/0001_initial.py`.
- On in-memory SQLite with `config.settings_test`, verified migration apply, rollback, and reapply, an empty initial catalog, and database rejection of duplicate slugs. Django found no pending model changes. All ten existing booking tests passed.
- The later seed task uses Mexican (`mexican`), Italian (`italian`), Indian (`indian`), Canadian (`canadian`), French (`french`), and Spanish (`spanish`). Chef, seed data, the catalog endpoint, React integration, and Neon verification remain pending.

## 2026-11-25 · ChefDate coding conventions

- Updated `AGENTS.md` to record required reading, mini-task scope, code organization and reuse, English project content, and preservation of supplied image filenames.
- Defined the handoff requirements for checks, `UPDATES.md`, and exact staging commands. Alfredo makes commits and pushes. Reviewed the documentation diff and checked local links and whitespace.
- Publication remains pending.

## 2026-11-24 · Security rules for the remaining Sprint One work

- Aligned `SECURITY_RULES.md` with `AGENTS.md` on the verified baseline, authorized infrastructure changes, safe migration targets, isolated tests, and Git review.
- Added security controls for US-05 through US-10, including draft behavior, staff permissions, server-side pricing and validation, simulated payment data, and hosted CSRF verification. Checked local links, story coverage, and the documentation diff.
- Implementation and security verification of the remaining stories are pending.

## 2026-11-24 · Agent rules for the remaining Sprint One work

- Expanded `AGENTS.md` to protect the verified booking baseline, focus work on the assigned story, keep new modules small, and document the acceptance criteria for US-05 through US-10.
- Defined safeguards for shared infrastructure and migration targets, isolated testing, security checks, scoped commits, and handoff records. Reviewed the documentation diff, references, and story list.
- The remaining stories and the collaborator setup confirmations for REQ-07 are pending.

## 2026-11-24 · Clarify the scope of the assigned tasks

- Corrected the scope labels in `README.md`, `CONTRIBUTING.md`, and the previous `UPDATES.md` entry. The seven reviewed subtasks are an individual assignment. The team still needs to confirm local setup on each collaborator's machine for REQ-07.
- Reviewed the documentation diff and checked the PowerShell examples.

## 2026-11-24 · Onboarding and verification of assigned subtasks

- Updated `README.md` and `CONTRIBUTING.md` with the shared development branch, locked installs, local SQLite and Neon setup, Vite startup, and the booking review steps.
- Verified a fresh clone from the private repository, both locked installs, SQLite migrations, ten Django tests, and the Vite build. In Chrome, a server field error preserved the input, a valid request displayed its ID and cleared the form, and an authorized staff account opened the single Pending request in Admin. Browser checks used synthetic data and isolated SQLite.
- GitHub reported two direct collaborators besides the owner and no pending invitations. Each collaborator still needs to confirm setup on their own machine. Neon development migration evidence comes from the November 22 entry.

## 2026-11-24 · GitHub purge follow-up

- Verified through GitHub's public API that the original affected commit still returned HTTP 200. The repository reported zero forks and no pull requests.
- Opened the GitHub Support portal for the server-side purge. Submission requires an authenticated account and remains pending.

## 2026-11-24 · Publish and verify Git history cleanup

- Rewrote the historical Django settings and published the cleaned `main` at `0512242`. That commit also applies the environment and SQLite ignore rules to `main`. Rewrote the local refactor branch while preserving its application tree and restored tracking of the new `origin/main`.
- Scanned 196 local Git objects for credential patterns, confirmed the original affected commit is absent locally, ran `git fsck --full`, and passed all ten Django tests on in-memory SQLite.
- GitHub still returned HTTP 200 for the old commit by hash after the branch update. GitHub Support must handle any remaining server-side references or cached views. External key reuse and other clones remain outside the verified scope.

## 2026-11-24 · Internal booking security verification

- Added checks in `backend/bookings/tests.py` that observe the ORM's parameterized INSERT, confirm Admin escapes displayed customer input, and confirm view-only staff cannot edit a booking. All ten tests passed on in-memory SQLite, including the existing CSRF and Admin permission checks.
- The locked Python and npm audits reported no known dependency vulnerabilities. A credential-pattern scan of the compiled frontend found no matches.
- Django's deployment check on isolated development-style settings reported six warnings covering HSTS, HTTPS redirection, secure session and CSRF cookies, debug mode, and allowed hosts. Production settings, login and booking abuse limits, and verification against the target environment remain pending. Neon was not used.

## 2026-11-24 · Booking input limits and date validation

- Capped JSON booking requests at 32 KiB or Django's lower configured limit in `backend/bookings/views.py`. Oversized bodies are rejected with HTTP 413 before JSON decoding.
- Limited allergy notes to 1,000 characters in `backend/bookings/forms.py` and `frontend/src/bookings/BookingFields.jsx`. The booking form now validates that dates can be represented in UTC before saving. Existing records and the schema require no migration.
- Added regressions in `backend/bookings/tests.py`. All eight Django tests on in-memory SQLite, the migration dry run, and the Vite build passed.

## 2026-11-24 · Git credential review and local file exclusions

- Reviewed 22 commits reachable from local refs, including the local `origin/main` reference, and 87 unique blobs for common credential patterns and sensitive paths. A historical Django signing key appears in `backend/config/settings.py` at `dd9f0ef`. It is absent from the current source and the current shell has no configured key. No other credential matches were found. External reuse was not verified.
- Updated `.gitignore` to exclude environment variants and SQLite sidecar files. Verified the ignore rules, the environment template exception, and the absence of the tested sensitive paths from the index.
- If the historical key was reused elsewhere, rotate it and remove it from any signing fallback list. Any history rewrite requires coordination with the repository owner.

## 2026-11-24 · Source file comments

- Added a final comment to all 24 tracked Python, JavaScript, JSX, CSS, and HTML files under `backend/` and `frontend/`.
- Verified the final line of each file and reviewed the diff. All six Django tests passed on in-memory SQLite, and the Vite build passed.

## 2026-11-24 · Separate shared, local, and test Django settings

- Moved shared Django settings to `backend/config/settings_base.py`. Local settings still configure PostgreSQL or the SQLite fallback. Test settings now select in-memory SQLite directly without patching the environment or loading local database settings.
- All six Django tests passed. The migration dry run found no changes. Synthetic configuration checks verified URL precedence, invalid URL handling, SQLite fallback, PostgreSQL certificate and hostname verification settings, and test isolation without connecting to Neon.

## 2026-11-24 · Group booking routes and form validation

- Moved booking routes to `backend/bookings/urls.py` and kept the project URL configuration focused on routing by app. Moved field validation and error-code formatting to `backend/bookings/forms.py`. The view still handles the JSON request and response.
- All six booking tests passed on in-memory SQLite, covering CSRF, Admin permissions, malformed input, and successful creation. The diff passed the whitespace check.

## 2026-11-24 · Separate frontend booking responsibilities

- Kept the React entry point in `frontend/src/main.jsx` and moved form behavior, grouped fields, and API calls to `frontend/src/bookings/`. Both field groups now share the same rendering logic.
- The production build passed. A Node smoke check with synthetic responses verified the CSRF request, booking POST, success, field and generic errors, and request failure handling. Browser interaction was not rerun.

## 2026-11-24 · Code structure and commit conventions

- Updated `AGENTS.md` to require focused modules, readable code, and one verified commit per coherent change.
- Reviewed the instructions and checked the documentation diff for whitespace errors. The backend and frontend refactors follow in separate commits.

## 2026-11-24 ? Remove historical signing key

- Replaced the fixed signing key in historical revisions of backend/config/settings.py with an environment value or a generated local key. The current application tree matched the original after filtering.
- Checked 25 rewritten commits and all 193 Git objects in the isolated copy. Only the historical Django settings changed, and the full Git integrity check passed.
- Updated .gitignore on main to exclude environment variants and SQLite sidecar files. Other clones and GitHub-managed references may retain the original history.

## 2026-11-22 · Local booking request form

- Added a minimal React/Vite form for the existing booking API. It disables submission while sending, displays the ID on `201`, and shows field errors on `400` while preserving the entered values.
- Added a non-cacheable Django CSRF token route. Vite proxies `/api/` on loopback and preserves the browser's host for Django's origin check.
- The frontend build, npm dependency audit, and six backend tests passed. Chrome verified `201` with a visible ID, `400` with retained values, and the disabled button. The isolated SQLite database contained only the valid booking. An initial run reached an existing server on port 8000 and created a synthetic booking in Neon development. With the owner's approval, the record was matched field by field and removed. The successful run used dedicated ports and verified the SQLite target before sending.
- For local development, start Django on `127.0.0.1:8000`, then run `npm ci` and `npm run dev` from `frontend/`. Production hosting, payments, and account integration remain pending.

## 2026-11-22 · Booking creation endpoint

- Added `POST /api/bookings/` with JSON input and the existing Django CSRF protection. It reuses the `Booking` model's validation through a `ModelForm`, creates bookings as `pending`, returns only the ID with `201`, and rejects invalid requests with `400` before saving.
- Added tests with synthetic data and an in-memory SQLite configuration. The tests cover a saved booking in Django Admin, missing and invalid fields, optional allergy notes, and the endpoint's access protections. The migration dry run found no model changes, and Neon was untouched.
- Run the tests from `backend/` with `uv run python manage.py test bookings --settings=config.settings_test`. Client integration is pending.

## 2026-11-22 · Initial booking model and admin

- Added `backend/bookings/` and registered it in `backend/config/settings.py`. The model uses the requested fallback fields, defaults to `Pending`, and also supports `Confirmed`.
- Registered `Booking` in Django Admin with the client name, event date and time, guest count, and status in the list.
- Applied `bookings.0001_initial` on Neon development and confirmed it appears as `[X]`. Verified that a synthetic booking can be saved and reloaded, PostgreSQL rejects invalid guest counts and statuses, and Admin enforces booking permissions. Rolled back all synthetic records.

## 2026-11-22 - Initial migrations on Neon development

- Applied Django's initial migrations to the configured Neon development database with `uv run python manage.py migrate`.
- `uv run python manage.py showmigrations` showed all 18 migrations as `[X]` across `admin`, `auth`, `contenttypes`, and `sessions`. None remain pending.

## 2026-11-22 · Local Neon PostgreSQL configuration

- Added PostgreSQL dependencies with `uv` and configured `backend/config/settings.py` to prefer the environment’s `DATABASE_URL`, then read `backend/.env`. PostgreSQL connections verify the server certificate and hostname.
- Added `backend/.env.example` with a fictitious URL and documented local setup in `README.md`. Git confirmed that `backend/.env` is ignored and untracked.
- Django’s system check passed. Verified configuration precedence, invalid URL handling, TLS options, and the SQLite fallback with dummy inputs.
- `uv audit --locked` found no known vulnerabilities or adverse project statuses in the nine installed packages.
- Live connection and initial migrations are pending confirmation that the direct development branch URL has been saved locally.

## 2026-11-22 · Security rules for contributors and agents

- Added `SECURITY_RULES.md` with requirements for secrets, private data, access control, secure deployment, and verification.
- Made the rules required reading in `AGENTS.md` and linked them from `README.md`.
- Reviewed the guidance against OWASP ASVS and the Django 5.2 deployment checklist. Verified local documentation links and checked the staged diff for whitespace errors.

## 2026-11-22 · Versioned documentation and local secret handling

- Added `README.md`, `AGENTS.md`, and `UPDATES.md` to the checkout that tracks `origin/main`.
- Updated `backend/config/settings.py` to use `DJANGO_SECRET_KEY` when set and generate a temporary key for local development otherwise.
- Django’s system check passed. Verified both secret key paths, the welcome page’s HTTP 200 response in Django’s test client, and Git’s ignore rules for local files.


## 2026-11-22 · Documentation and change tracking

- Created `README.md` with the requirements, local startup commands for PowerShell, and migration status.
- Created `UPDATES.md` and `AGENTS.md` to record project context and guide future reviews.
- Checked the README’s internal link and the PowerShell command syntax.

## 2026-11-22 · Initial backend

- Created `backend/` with Django 5.2.19, `manage.py`, and the initial configuration in `backend/config/`. `backend/pyproject.toml` requires Python 3.14 or later, and `backend/uv.lock` pins the dependencies.
- Created `.gitignore` to exclude `.env`, `.venv/`, `__pycache__/`, and `db.sqlite3`.
- `uv run python manage.py check` passed. The Django welcome page returned HTTP 200 at `http://127.0.0.1:8000/`. Git confirmed all four ignore rules.
- The Neon PostgreSQL connection, database migrations, frontend, and deployment are pending.
<!-- VA -->
