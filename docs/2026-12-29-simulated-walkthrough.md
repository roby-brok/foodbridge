# Simulated walkthrough of the donor pages, 29 December 2026

**This is not a usability test. No real user took part.** An AI tool played Maria, the invented donor from our [personas](stakeholders-and-personas.md), and used the real app. It shows what can go wrong, not what real people do. The test with a real person (FB-25, Jira FOOD-16) has not been held yet: nobody was free on 29 December. Its script is in [2026-12-29-usability-test.md](2026-12-29-usability-test.md).

- **Set up by:** Blago
- **Version:** `main` at f666d89, on a local server with an empty database
- **Screen:** a browser at phone size, 375 x 812 and 375 x 667. Not a real phone.
- **How:** the three tasks from the usability test, with mistakes made on purpose

## What happened

| Task | Result | What went wrong on the way |
|---|---|---|
| 1. Start using FoodBridge | Done on the second try | The username "Test Shop" was refused because of the space. The password "testshop" was refused as too similar to the username. |
| 2. Offer 40 bread rolls until 18:00 tomorrow | Done on the second try | A deadline in the past was refused, but on the smaller screen the message was out of sight. |
| 3. Is it still free, and until when? | Done | Nothing. The status and the deadline are in the list and on the listing's page. |

## The three biggest problems

| # | Problem | What we saw | Idea |
|---|---|---|---|
| 1 | After a mistake in the listing form, it can look as if nothing happened | The page goes back to the top. The message is under the deadline box, 782 px down, so it is out of sight on a screen of 667 px. | A short message at the top: "Please check the deadline" |
| 2 | If you choose the wrong role, you cannot put it right | A shop that chose "Recipient" gets the food list without "Create listing", with no explanation. There is no page to change the role. | Say what each role can do, and who to ask if you chose the wrong one |
| 3 | The username rules are hard to read | The message lists the allowed characters, but does not say that spaces are not allowed | "Use letters and numbers, without spaces" |

## Smaller points

- After you publish food, no message says that it worked. You have to find it in the list.
- The location "Test Shop" was accepted, although the hint asks for street, town and postcode. A charity could not find the food.
- You cannot log in with your email address, and the message does not say that it wants the username.

## Worked well

- After a mistake in the listing form, everything already typed was still there.
- A double click on "Create listing" made only one listing.
