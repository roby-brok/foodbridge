# FoodBridge

FoodBridge connects supermarkets, restaurants and cafés that have surplus food with charities that can collect it. This is our MVP for the pilot, built for SWE6301 Agile Programming.

Team: Roberto, Blago, Raf and Adrian. The backlog and the sprint board are in Jira (project FOOD).

## Run it on your laptop

You need Python 3.12 and Git. On Windows PowerShell:

```powershell
git clone https://github.com/roby-brok/foodbridge.git
cd foodbridge
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

If PowerShell blocks `Activate.ps1`, write `.\.venv\Scripts\python` instead of `python`.

Then open http://127.0.0.1:8000/admin/ and log in with the superuser you made. A superuser always gets the admin role.

## Run the tests

```powershell
python manage.py test
python manage.py behave
```

`behave` runs the acceptance tests in the `features` folder. Until FB-00d adds that folder, `python manage.py behave` stops with "No steps directory": that is expected, CI skips it. GitHub Actions runs the checks, the migrations, the unit tests and behave on every pull request and on every push to `main`.

## How we work on the code

- One branch per story, named after it, for example `fb-03-create-listing`.
- Small commits. Start each message with the Jira key, for example `FOOD-7 Add listing form`.
- Nobody pushes to `main`. Open a pull request: it needs one review and a green CI before it is merged.
- Review circle: Blago reviews Roberto, Raf reviews Blago, Adrian reviews Raf, Roberto reviews Adrian.
- Never commit passwords or keys. The real `DJANGO_SECRET_KEY` comes from the environment.

## Project layout

- `config/` project settings and URLs
- `accounts/` our User model, with a role (donor, recipient or admin) and an organisation
