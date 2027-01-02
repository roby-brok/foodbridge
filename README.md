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

`behave` runs the acceptance tests in the `features` folder. GitHub Actions runs the checks, the migrations, the unit tests and behave on every pull request and on every push to `main`. The [test plan](docs/test-plan.md) says what we test and how.

A scenario with the tag `@wip` is agreed but not built yet, so behave skips it (see `behave.ini`). When you start the story, remove the tag from its `.feature` file.

## How we work on the code

- One branch per story, named after it, for example `fb-03-create-listing`.
- Small commits. Start each message with the Jira key, for example `FOOD-7 Add listing form`.
- Nobody pushes to `main`. Open a pull request: it needs one review and a green CI before it is merged.
- Review circle: Blago reviews Roberto, Raf reviews Blago, Adrian reviews Raf, Roberto reviews Adrian.
- Never commit passwords or keys. The real `DJANGO_SECRET_KEY` comes from the environment.
- A story is Done only when it meets our [Definition of Done](docs/definition-of-done.md).

## Project layout

- `config/` project settings and URLs
- `accounts/` our User model, with a role (donor, recipient or admin) and an organisation, and the login and registration pages. Every page needs an account, unless its view is marked `@login_not_required`, and `role_required` in `accounts/roles.py` limits a page to one role (FB-01, FB-02)
- `listings/` the surplus food that donors offer (FB-03), following the [ER diagram](docs/erd.md). Show `current_status` to people, not `status`: it says Expired as soon as the deadline passes (FB-05)
- `reservations/` the food that charities have reserved (FB-07), following the [ER diagram](docs/erd.md). The rules are in `service.py`, and only `repository.py` reads and saves. Reserving is off until FB-11 and FB-12 are Done: set `RESERVATIONS_ON=1` before `runserver` to try it (FB-29)
- `templates/` the base page of the site. A new page starts with `{% extends "base.html" %}` and fills the blocks `title` and `content` (FB-27)
- `static/site.css` the look of the site, for a phone first. The classes to use in a page are explained at the top of the file
- `features/` behave scenarios, with their steps in `features/steps/`
- `docs/` our Definition of Done, test plan, [entity-relationship diagram](docs/erd.md), [use cases and requirements](docs/use-cases-and-requirements.md) and [stakeholders and personas](docs/stakeholders-and-personas.md)
