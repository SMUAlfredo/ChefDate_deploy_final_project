# Deploy ChefDate from main

Use the existing Render service and Netlify site for the ChefDate demo. Set their production branch to `main` and verify their dashboard settings match [render.yaml](render.yaml) and [netlify.toml](netlify.toml). Keep the current releases live while preparing Neon. Deploy Render before promoting the new Netlify build.

## Prepare the demo database and booking administrator

Use the dedicated Neon demo branch. Confirm the database and branch in Neon, verify TLS, and take a restorable backup before applying pending migrations through `bookings.0007_booking_confirmation_message`. Run the following from `backend/` in a trusted shell. Supply `DATABASE_URL` for the verified demo database, `DJANGO_SECRET_KEY`, `RENDER_EXTERNAL_HOSTNAME`, and `CHEFDATE_FRONTEND_ORIGIN` privately in the shell environment. Use the migration role for schema changes. Render's free web service has no interactive shell, so run these commands from a trusted workstation with approved Neon access.

```sh
uv sync --locked --no-dev
uv run --locked python manage.py migrate --plan --settings=config.settings_production
```

Review the migration plan before continuing. Apply it with the Neon migration role. If the confirmed demo database has an empty catalog, run `seed_demo_catalog` with the appropriate data role.

```sh
uv run --locked python manage.py migrate --settings=config.settings_production
uv run --locked python manage.py migrate --check --settings=config.settings_production
```

The hosted administrator lives in Neon and persists across deploys while the Render service points at that database. If the intended booking administrator already exists, verify the account and its booking permissions in Django Admin and reuse it. To create it on a fresh demo database, use a role with permission to create Django users and assign their permissions.

```sh
uv run --locked python manage.py create_booking_admin --username chefdate-admin --settings=config.settings_production
```

Enter a unique password from your password manager at the prompt. The local SQLite demo account is separate and its password fails Django's deployment validators. The command grants view and change permission for bookings and refuses to overwrite an existing account. Use the Netlify site's **Account** page to sign in and open **Admin**.

## Release checks

1. On Render, use the least-privileged runtime `DATABASE_URL`, set `CHEFDATE_FRONTEND_ORIGIN` to the exact HTTPS origin of the Netlify site, and keep the existing secret key across deploys. Verify the runtime role can read catalog and migration data, manage application sessions, save simulated checkout records, and update booking statuses and messages. Keep schema changes on the migration role. Run `uv run --locked python manage.py check --deploy --settings=config.settings_production` with the target settings.
2. Use **Manual Deploy → Deploy latest commit** in the existing Render service after confirming its linked branch is `main`. Verify that the deploy uses the release commit and the existing API returns the demo catalog over HTTPS. Render checks that migrations are applied before accepting traffic.
3. On Netlify, set `CHEFDATE_API_ORIGIN` to the HTTPS Render service origin. With `main` configured as the production branch, select **Trigger deploy** after Render is healthy. Check the release commit in Netlify and verify the browser receives secure session cookies through the `/api/` proxy.
4. Keep **Admin** open and create two fictitious bookings in a separate browser session through the public checkout. Verify they appear in the pending list without reloading. Open **View details** and compare the contact, event, chef, add-ons, allergies, total, and simulated payment with the submitted bookings. Confirm one booking and cancel the other with a message. Refresh and verify both outcomes and their messages through the corresponding customer accounts or private codes. Verify that customers and guests are denied access to staff details and that an untrusted origin cannot send a decision.

To roll back the frontend, republish the previous Netlify deploy. Keep migration `0007` in place to preserve confirmation messages, and keep `0006` while any cancelled reservations exist. Choose a Django release that understands the booking statuses already stored in Neon. If a database restore is necessary, account for bookings and decisions created after the backup.
