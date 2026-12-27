# First usability test, planned for Tuesday 29 December 2026

FB-25 (Jira FOOD-16). One classmate uses the app and thinks aloud, so that we fix problems early. About 20 minutes, 2 hours at most with the notes.

- **Done on:** [TO ADD]
- **Led by:** Blago
- **Classmate:** one student who is not in our team. We do not write down their name.
- **Device:** [TO ADD: phone or laptop, and browser]
- **Version tested:** [TO ADD: commit on main]

## Before the test

- Make a test donor account, because registration (FB-01) may not be ready:
  1. Run `python manage.py createsuperuser` and log in at `/admin/`.
  2. Users, Add user: a username, a password, role Donor, organisation "Test Shop". Save.
  3. Log in with the new account in a private window. There is no log out yet (FOOD-44).
- Use invented food and an invented address only.
- Open the login page and check that you can create a listing yourself.

## What to say at the start

"We are testing the app, not you. Please say out loud what you are looking at, what you expect and what confuses you. I will not help unless you are completely stuck. You can stop at any time. Is it OK if I take notes without your name?"

## Tasks

Read one task at a time. Do not name the buttons.

| # | Task | It worked if | Result | What they did and said |
|---|---|---|---|---|
| 1 | "You work at a shop. Log in with this account." | They are logged in | [TO ADD] | [TO ADD] |
| 2 | "You have 40 bread rolls left over. Offer them, to be collected by 18:00 tomorrow." | The listing is in the food list with the right deadline | [TO ADD] | [TO ADD] |
| 3 | "Somebody asks if your bread is still free, and until when. Find out." | They name the status and the deadline | [TO ADD] | [TO ADD] |

Result: easy, with difficulty, or not done.

## Questions at the end

1. What was the hardest part? [TO ADD]
2. Was anything missing or unclear? [TO ADD]
3. What would you change first? [TO ADD]

## Three problems for the backlog

| # | Problem | Seen in task | Jira item |
|---|---|---|---|
| 1 | [TO ADD] | [TO ADD] | [TO ADD] |
| 2 | [TO ADD] | [TO ADD] | [TO ADD] |
| 3 | [TO ADD] | [TO ADD] | [TO ADD] |
