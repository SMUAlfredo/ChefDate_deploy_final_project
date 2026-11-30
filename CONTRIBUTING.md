# Contributing to ChefDate

These instructions use PowerShell on Windows. You need Git, access to the private ChefDate repository, and a Neon development branch for PostgreSQL work. Follow [SECURITY_RULES.md](SECURITY_RULES.md) and read [UPDATES.md](UPDATES.md) for recent changes. The [README](README.md) also covers a local SQLite setup.

## 1. Clone and open the project

Sign in to GitHub with the account that has repository access. Run these commands from the folder where you keep your projects.

```powershell
git clone --branch refactor/chefdate-structure https://github.com/SMUAlfredo/ChefDate_deploy_final_project.git
Set-Location .\ChefDate_deploy_final_project
```

If you cloned before the Git history cleanup, use a fresh clone and keep the older checkout until you have recovered any local work. Open the new checkout in your editor. The Django entry point is `backend/manage.py`.

To verify the combined launcher before it is merged, use `fix/local-booking-startup` in place of `refactor/chefdate-structure` in the clone command. For an existing checkout, fetch the remote branch before switching to it.

## 2. Set up the backend

Install `uv` if PowerShell cannot find it. If it still isn't recognized after installation, reopen PowerShell and return to the repository root.

```powershell
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    winget install --id=astral-sh.uv -e
}
uv --version
```

The backend requires Python 3.14 or later. From the repository root, use `uv` to create the virtual environment and install the versions pinned in `backend/uv.lock`.

```powershell
Set-Location .\backend
uv sync --locked
```

If `uv` cannot find a compatible interpreter, run `uv python install 3.14` and retry `uv sync --locked`.

## 3. Configure a Neon development database

Ask the project owner for access to the approved ChefDate development branch, the database name, and an assigned runtime role. A GitHub invitation gives you repository access. Neon Console access and the PostgreSQL login are provisioned separately. If you do not have Console access, obtain the assigned connection value through the team's approved secret-sharing channel.

In the Neon Console, select the ChefDate project and click **Connect**. Select your approved branch, compute, database, and role. Turn off **Connection pooling** to copy the direct URL used by this setup. Compare the endpoint privately with the approved branch because two branches can have the same database name. [Neon connection guide](https://neon.com/docs/connect/connect-from-any-app#get-a-connection-string-from-the-neon-console)

From `backend/`, create `.env` from the tracked example if it doesn't exist, then open it in VS Code.

```powershell
if (-not (Test-Path -LiteralPath .env)) {
    Copy-Item -LiteralPath .env.example -Destination .env
}
```

Open `backend/.env` in your editor, set `DATABASE_URL`, and save the file. Replace the entire placeholder value with the URL Neon generated, including its query parameters. Django enforces `sslmode=verify-full` and supplies the Certifi trust bundle. Keep the actual value in private backend configuration.

```dotenv
DATABASE_URL=postgresql://example_user:example_password@example.invalid/example_db?sslmode=verify-full
```

From `backend/`, confirm the first command reports an ignore rule and the second prints nothing. A `DATABASE_URL` defined in the PowerShell process takes precedence over `.env`. If an old process value is overriding the file, run `Remove-Item Env:DATABASE_URL` in that shell.

```powershell
git check-ignore -v -- .env
git ls-files -- .env
```

## 4. Verify PostgreSQL and schema readiness

From `backend/`, verify the database engine, TLS mode, and a read-only query. The command prints a fixed success message without connection details. Stop if it fails. Django falls back to SQLite when `DATABASE_URL` is absent.

```powershell
$chefDateConnectionCheck = @'
from django.db import connection

assert connection.vendor == 'postgresql', 'Expected PostgreSQL. Check the backend configuration.'
assert connection.settings_dict['OPTIONS']['sslmode'] == 'verify-full'
with connection.cursor() as cursor:
    cursor.execute('SELECT 1')
    assert cursor.fetchone() == (1,)
print('PostgreSQL reachability and configured TLS mode verified.')
'@
uv run --locked python manage.py shell --settings=config.settings --command $chefDateConnectionCheck
```

After confirming the branch in Neon, check the migration history. An `[X]` marks an applied migration. On a prepared development database, the plan should be empty. If it is not, coordinate with the database owner. Apply migrations only to a separately approved target with the team's migration role, then return to the runtime credential.

```powershell
uv run --locked python manage.py showmigrations --settings=config.settings
uv run --locked python manage.py migrate --plan --settings=config.settings
```

## 5. Start the booking frontend

From `frontend/`, use the combined command after stopping any separately started Django and Vite processes. Django uses the credentials from the backend configuration. Vite starts after the catalog API responds.

```powershell
npm.cmd ci
npm.cmd run dev
```

Open the [booking form](http://127.0.0.1:5173/) and the [catalog through Vite](http://127.0.0.1:5173/api/catalog/). Check that the expected cuisines and chefs are available. If Django is already managed separately on port 8000, use `npm.cmd run dev:frontend`. Stop the combined command with Ctrl+C.

For a booking write, use synthetic details on an isolated or explicitly authorized development database. Confirm the form returns a booking ID and status Pending. If your role includes booking review, check the same ID in [Django Admin](http://127.0.0.1:8000/admin/) with your assigned staff account. Report the repository branch, the development environment, and the checks you ran to confirm your setup for REQ-07. Share status and counts without credentials or contact details.

## 6. Open your first pull request

Before editing, return to the repository root with `Set-Location ..` if you're still in `backend/` or `frontend/`. Check for existing work with `git status --short`. Once the tree is clean, update the shared development branch and create a branch that describes your change.

```powershell
git switch refactor/chefdate-structure
if ($LASTEXITCODE -ne 0) { throw 'Could not switch to the shared development branch.' }
git pull --ff-only origin refactor/chefdate-structure
if ($LASTEXITCODE -ne 0) { throw 'Could not fast-forward the shared development branch.' }
git switch -c feature/first-change
```

If you change a Django model, generate the migration and review it before applying it to your Neon development branch. Start from the repository root. Stage the generated migration under `backend/<app>/migrations/` with the model change.

```powershell
Set-Location .\backend
uv run python manage.py makemigrations
git status --short
```

After reviewing the generated file, verify the PostgreSQL connection as in step 4, then apply and check the migration. The last command returns you to the repository root.

```powershell
uv run python manage.py migrate
uv run python manage.py showmigrations
uv run python manage.py makemigrations --check --dry-run
Set-Location ..
```

From the repository root, review the changes and stage only files for this pull request. Run the last two lines once for each file, including any new migration. If Git asks for an author identity, set `user.name` and `user.email` with `git config --local` using your preferred Git author details.

```powershell
git status --short
git diff --check
git diff
$fileToStage = Read-Host 'Enter one repository-relative file to stage'
git add -- $fileToStage
```

Check the staged diff before committing. Make sure it contains only the intended changes and no credentials or local data.

```powershell
git diff --cached --check
git diff --cached
```

Replace the example commit message with a description of your change, then push your branch.

```powershell
git commit -m "Describe the ChefDate change"
if ($LASTEXITCODE -ne 0) { throw 'Could not commit the staged changes.' }
git push --set-upstream origin HEAD
```

Open the repository's pull requests page.

```powershell
Start-Process 'https://github.com/SMUAlfredo/ChefDate_deploy_final_project/pulls'
```

Select **New pull request**, set the base branch to `refactor/chefdate-structure` and the compare branch to your feature branch. Review the changed files, then describe what changed, what you verified, and any migrations before submitting. [GitHub pull request guide](https://docs.github.com/en/pull-requests/how-tos/create-pull-requests/creating-a-pull-request)
