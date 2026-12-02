# ChefDate

ChefDate runs locally with a Django 5.2 booking API and a React/Vite request form. See [CONTRIBUTING.md](CONTRIBUTING.md) for the shared development branch and team setup.

## Run locally on Windows

You need Python 3.14 or later, `uv`, and Node.js 20.19 or later in the 20.x series or Node.js 22.12 or later. To install `uv`, run the following command in PowerShell. Open a new terminal if PowerShell still doesn’t recognize `uv` after installation.

```powershell
winget install --id=astral-sh.uv -e
```

### Prepare the local SQLite database

Run this from the repository root in a checkout configured for local SQLite. The migration command creates `backend/db.sqlite3` if needed and applies pending migrations to it.

```powershell
# Enter the backend directory, where manage.py is located.
Set-Location .\backend

# Stop if the shell or checkout could select a configured PostgreSQL database.
if ((Test-Path Env:DATABASE_URL) -or (Test-Path -LiteralPath .env)) {
    throw 'A database configuration is present. Use the Neon setup below or a fresh checkout for SQLite.'
}

# Install the locked dependencies and check the Django configuration.
uv sync --locked
if ($LASTEXITCODE -ne 0) { throw 'Backend dependency setup failed.' }
uv run --locked python manage.py check --settings=config.settings
if ($LASTEXITCODE -ne 0) { throw 'Django configuration check failed.' }

# Create the local SQLite file and apply the schema migrations.
uv run --locked python manage.py migrate --settings=config.settings
if ($LASTEXITCODE -ne 0) { throw 'Local SQLite migration failed.' }

# Optional: Uncomment to add six cuisines and eighteen fictional chefs after migration.
# uv run --locked python manage.py seed_demo_catalog --settings=config.settings
```

To verify migration and seeding with a temporary database, run this PowerShell block from `backend/`. The `config.settings_test` settings select in-memory SQLite. Both operations run in one Django process so the seed can use the tables created by the migrations. The database is discarded when the process exits.

```powershell
$chefDateCatalogSmokeTest = @'
from django.core.management import call_command

# Create the tables in the in-memory SQLite database.
call_command('migrate', interactive=False)

# Populate the tables with fictional demo records.
call_command('seed_demo_catalog')
'@
uv run --locked python manage.py shell --settings=config.settings_test --command $chefDateCatalogSmokeTest
```

### Start the backend

After preparing the local database, start Django from `backend/`.

```powershell
uv run --locked python manage.py runserver 127.0.0.1:8000 --settings=config.settings
```

### Start the frontend

In another PowerShell terminal at the repository root, install the locked frontend dependencies and start Vite.

```powershell
Set-Location .\frontend
npm.cmd ci
npm.cmd run dev
```

Open the [ChefDate website](http://127.0.0.1:5173/) and choose **Book** in the top bar.

Django generates a temporary secret key for each process during local development. If you need a stable key across restarts, set `DJANGO_SECRET_KEY` in your environment and keep the value private.

## Request and track a booking

1. Choose a cuisine and optionally a preferred chef. Enter a future event date, contact details, and a positive whole-number guest count.
2. Add Cleaning or Waitstaff if needed. Each unit covers up to five guests. The maximum for each add-on is the guest count divided by five, rounded up.
3. Select **Review booking**. Use **Edit details** to correct the request, or **Confirm and send request** to submit it. Django verifies the values and saves valid requests as **Pending**, with the selected add-on quantities. Invalid fields are highlighted and the entered details stay in the form.

Django checks email format and accepts phone numbers with 7 to 15 digits, an optional leading plus sign, and common separators. Names can use international letters and punctuation. Choose **Customer Profile** from the person icon in the header on desktop or mobile. Use **Edit account details** to change your username or email, then enter your current password to save. Sign in before submitting a booking to track it under **Booking Status**. The page explains Pending and Confirmed, shows the assigned chef when available, and refreshes every 30 seconds while visible. Use **Refresh status** to check immediately.

## Review reservations in Django Admin

For an isolated local demo, run these commands from `backend/`:

```powershell
uv run --locked python manage.py migrate --settings=config.settings_demo
uv run --locked python manage.py seed_demo_catalog --settings=config.settings_demo
uv run --locked python manage.py createsuperuser --settings=config.settings_demo
uv run --locked python manage.py runserver 127.0.0.1:8000 --settings=config.settings_demo
```

Open [Reservations](http://127.0.0.1:8000/admin/bookings/booking/) and sign in with the account you created. The list includes Pending and Confirmed reservations. The reservation detail shows saved quantities under **Requested add-ons**. Open a Pending reservation, select an assigned chef, set the status to Confirmed, and save. Django requires chef assignment for a new confirmation. Staff need booking permissions to access the list, and only staff with change permission can confirm.

The demo uses `backend/db.sqlite3-demo`. Choose **Staff Admin** from the person icon in the website header to open the reservation list through the local Vite proxy. For a hosted frontend on a separate origin, set `VITE_DJANGO_ORIGIN` to the HTTPS origin serving Django before building the frontend. Set the backend?s `CHEFDATE_FRONTEND_ORIGIN` to the public website?s HTTPS origin so **Back to ChefDate** works across origins. Same-origin hosting should route `/admin/` and Django admin static assets to the backend. Provision hosted staff accounts separately with strong credentials.

## Use Neon PostgreSQL locally

From `backend/`, run `Copy-Item .env.example .env` if `.env` does not already exist. Replace the example `DATABASE_URL` with the direct connection URL for your Neon development branch. Git ignores `.env`. A `DATABASE_URL` set in the process environment takes precedence over the file. Django verifies the server’s TLS certificate and hostname.

Once Django is configured for your development branch, apply and list the migrations from `backend/`. Verify the target database before running the migration. Existing installations need booking migration `0004_booking_add_on_quantities` before running this version. Existing reservations start with an empty add-on selection.

```powershell
uv run python manage.py migrate
uv run python manage.py showmigrations
```

## Change history

See [UPDATES.md](UPDATES.md) for changes, verification results, and pending work.

## Security

Follow [SECURITY_RULES.md](SECURITY_RULES.md) when working on ChefDate.
