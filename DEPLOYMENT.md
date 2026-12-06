# Deploy ChefDate from main

Use the existing Render service and Netlify site for the ChefDate demo. Set their production branch to `main` and verify their dashboard settings match [render.yaml](render.yaml) and [netlify.toml](netlify.toml). Deploy Render before promoting the new Netlify build.

## Prepare the demo database and booking administrator

Use the dedicated Neon demo branch. Confirm the database and branch in Neon, verify TLS, and take a restorable backup before applying migration `bookings.0006_booking_cancellation`. Run the following from `backend/` in a trusted shell. Supply `DATABASE_URL` for the verified demo database, `DJANGO_SECRET_KEY`, `RENDER_EXTERNAL_HOSTNAME`, and `CHEFDATE_FRONTEND_ORIGIN` privately in the shell environment. Use the migration role for schema changes. Render's free web service has no interactive shell, so run these commands from a trusted workstation with approved Neon access.

```sh
uv sync --locked --no-dev
uv run --locked python manage.py migrate --plan --settings=config.settings_production
uv run --locked python manage.py migrate --settings=config.settings_production
uv run --locked python manage.py migrate --check --settings=config.settings_production
uv run --locked python manage.py create_booking_admin --username <new-username> --settings=config.settings_production
```

Use a role with permission to create Django users and assign their permissions for the final command. Choose a fresh username and enter a password from your password manager at the prompt. The command grants the staff account view and change permission for bookings. Use the Netlify site's **Account** page to sign in and open **Booking administration**.

## Release checks

1. On Render, use the least-privileged runtime `DATABASE_URL`, set `CHEFDATE_FRONTEND_ORIGIN` to the exact HTTPS origin of the Netlify site, and run Django's `manage.py check --deploy --settings=config.settings_production` with the target settings. Render's start command checks that migrations are applied before accepting traffic.
2. On Netlify, set `CHEFDATE_API_ORIGIN` to the HTTPS Render service origin. Build and verify the browser reaches the API through Netlify's `/api/` proxy, receives secure cookies, and can sign in and submit CSRF-protected actions.
3. Use authorized synthetic demo bookings to exercise confirmation and cancellation, verify the reason via Booking Status, and check that customers and guests are denied access to the staff endpoints. Verify a request from an untrusted origin is rejected.

To roll back the frontend, republish the previous Netlify deploy. Keep migration `0006` in place while any cancelled reservations exist. The prior Django release only understands Pending and Confirmed, so reverting Django after cancellations requires a compatible release or a coordinated database restore that accounts for newer bookings and decisions.
