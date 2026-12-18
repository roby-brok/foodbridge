# Test plan

How we test FoodBridge: what we check with unit tests, with behave and by hand. The [Definition of Done](definition-of-done.md) says when a story is finished. Test Lead: Adrian.

## The testing pyramid

We write many small, fast tests and only a few slow ones.

```text
            /\
           /  \           Exploratory tests: a few sessions, by hand
          /----\
         /      \         behave: a few scenarios for each story
        /--------\
       /          \       Unit tests: many, one for each small rule
      /------------\
```

| Level | What we test with it | How we run it |
|---|---|---|
| Exploratory tests | What automated tests miss: confusing pages, the layout on a phone, strange input, steps done in an unexpected order | By hand, in 45-minute sessions in Sprint 3 |
| behave | The acceptance criteria of each story, step by step, the way a user does them | `python manage.py behave` |
| Unit tests | The rules inside the code: models, form validation, what each role may do, collection deadlines in UK time | `python manage.py test` |

Run the unit tests and behave before every push. CI runs both again on every pull request.

## Unit tests: red, green, refactor

Everyone does at least one full cycle in every sprint:

1. **Red:** write a test for one small rule and see it fail.
2. **Green:** write just enough code to make it pass.
3. **Refactor:** tidy the code while all the tests stay green.

Commit after each step and push when everything is green again, so the history shows the cycle. Do not squash when you merge, or these commits disappear from `main`.

FOOD-1 shows the first two steps: commit `5832508` adds the failing tests for the User model, and `606e143` adds the model that makes them pass.

## behave: the scenario comes before the code

1. Before you code a story, write its acceptance criteria as scenarios in a `.feature` file in `features/`.
2. Run behave and see the new scenarios fail.
3. Write the code of the story, and the steps in `features/steps/`, until the scenarios are green.

Commit the `.feature` file before the code. `features/admin_login.feature` is a small sample to start from.

## Exploratory tests in Sprint 3

A session takes 45 minutes and has one goal, written down before it starts. For example: "Use the listing form on a phone and look for input that it accepts but should refuse."

- We pick the goals and the testers at Sprint 3 planning. Test something you did not build yourself.
- Take notes: the goal, who tested, the date, the device and browser, what you tried and what you found.
- Stop after 45 minutes. A new question is a new session.
- Every bug becomes a ticket in Jira. If a rule in the code is wrong, the fix starts with a failing unit test.
