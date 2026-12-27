# Risk board, 19 December 2026

FB-00b (Jira FOOD-2). The risks the team named at the pre-mortem in the [Sprint 0 call](2026-12-19-sprint-0-call.md): "It is January and our demo failed. Why?" The Scrum Master keeps this board. We look at it at every retrospective and save a new copy with the new scores and the date in the file name.

**Scale:** likelihood 1 to 3 x impact 1 to 3, so the score is 1 to 9. The scores below were proposed by Raf in his review on 19 December. The team still has to confirm them.

| # | Risk | Likelihood | Impact | Score | Owner | Action |
|---|---|---|---|---|---|---|
| R1 | **We run out of time before the demo.** The demo date is not known yet (Week 14 or Week 15), and there are breaks over Christmas and New Year. | 2 | 3 | 6 | Scrum Master | The tutor email settles the demo date. If we are late, we cut CSV export, then donor totals, then sorting, never tests. |
| R2 | **The foundation is not solid,** so later stories trip over it. Every story builds on the User model, the ER diagram, CI and the Definition of Done. | 1 | 3 | 3 | Roberto (Lead Developer) | Keep main and CI green. Everyone runs the project on their own laptop before Sprint 1 starts. |
| R3 | **Sprint 1 is a chain.** FB-04 waits for the listing model (22 Dec) and the login (23 Dec). | 2 | 2 | 4 | Scrum Master | Check both merges on the day they are due. |

R1 and R2 were raised by Blago at the call. R3 was proposed by Raf after the call, so it was not raised there. R1 and R3 belong to the Scrum Master of each sprint, because the role changes every sprint. The team still has to confirm the scores, owners and actions.

## Already in the plan

These answers to risk are in our team plan already, so the board can point to them:

- If somebody is ill or blocked, they tell the group the same day. The Scrum Master moves the story and we balance the points in the next sprint.
- If we are late, we cut features, never tests, in this order: CSV export (FB-13b), totals on the donor dashboard, sorting in search. FB-11 and FB-12 are never cut.
- Free hosting is tested by a spike (FB-26), with the answer by Tue 29 December.
