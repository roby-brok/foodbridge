# Definition of Done

A story is Done only when all six points are true. Until then it stays open in Jira.

1. **Tested.** The acceptance criteria are tested with unit tests and at least one behave scenario. The [test plan](test-plan.md) says how.
2. **Migrations run backwards.** Every new migration has been run backwards once, and then forwards again.
3. **Reviewed.** One other person has approved the pull request. The [README](../README.md#how-we-work-on-the-code) says who reviews whom.
4. **CI is green** on the pull request.
5. **Merged** into `main`.
6. **Accepted.** The Product Owner has checked the story against its acceptance criteria and accepted it.

Points 1 and 2 are about code. A story without code, such as wireframes, needs points 3 to 6.

## How to run a migration backwards

Example: your story adds migration `0002` to `accounts`. Go back to `0001`, then forwards again:

```powershell
python manage.py migrate accounts 0001
python manage.py migrate
```

Both commands must finish without an error. Say in the pull request that you did it.

- If your migration is the first one of its app, write `zero` instead of a number.
- Going backwards deletes what the migration added, with the data in it. If you need your local data, copy `db.sqlite3` first.

## How we agree on this list

All four of us agree to this list in the pull request that adds it (FOOD-4), and only then do we merge it. To change it later, open a new pull request and ask everyone again.
