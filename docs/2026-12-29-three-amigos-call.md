# Three Amigos call for Sprint 2, Tuesday 29 December 2026

- **Started:** 19:00 UK time
- **Present:** Raf, Blago, Adrian, Roberto
- **Minutes taken by:** Roberto
- **Card:** FOOD-15 (FB-24)

The answers were prepared before the call as proposals. In the call all four of us agreed to all of them. The scenarios in `features/` follow these answers. They have the tag `@wip` until their story starts, and `behave.ini` makes behave skip them.

## The order of work

| # | Question | Agreed answer |
|---|---|---|
| 1 | Can Blago put the Reservation model on main first, as a small pull request, before the reserve page? | Yes, on 30 December, as we did with the Listing model |
| 2 | Who adds the "one active reservation" constraint? | Adrian, in FB-12, with its own migration |
| 3 | FB-07 needs two checks: the food has not expired, and nobody else has reserved it. Who writes them? | Follow the cards: Raf writes the expired check (FB-11) and Adrian the already reserved check (FB-12). Blago makes one place in FB-07 where both go |
| 4 | How does the reservations switch (FB-29) work while it is off? | It goes in together with FB-07, in the same pull request. One setting, off by default. No Reserve button, and the direct link gives a 404. The tests switch it on |
| 5 | When does the switch go on, and who does it? | Blago, in a small pull request, when FB-11 and FB-12 are Done and before the Sprint 2 review on 3 January |
| 6 | A donor opens the edit form (FB-04), and a charity reserves the food before the donor saves. What happens? | The save is refused, with the message that is already on the FB-04 card: it can no longer be edited. Raf checks the status again when the form is saved, not only when it opens |

## FB-07 Reserve a collection

| # | Question | Agreed answer |
|---|---|---|
| 1 | The deadline is 18:00. Can the collection time be exactly 18:00? | No, 17:59 is the latest. FB-05 already shows Expired at 18:00 |
| 2 | Can a charity reserve only part of a listing, for example 5 kg of 12 kg? | No, always the whole listing. The ER diagram has no quantity in a reservation |
| 3 | Can an admin or a donor reserve? | No. An admin can open the page but not save, the same as the listing form |
| 4 | What does the page look like? It is not in the wireframes. | The food details, one date and time field, one Reserve button |
| 5 | A reserved listing leaves the list of food on offer. How does the charity find it again? The charity dashboard only comes in Sprint 3. | A short "Your reservations" list above the food on offer. FB-10 replaces it later |
| 6 | Who can see which charity reserved the food? | The donor who owns the listing, the charity itself and an admin. Everybody else only sees "Reserved" |
| 7 | The charity picks a collection time in the past. What happens? | Refused, with its own message: "The collection time must be in the future." |
| 8 | The food was already collected, and the deadline has not passed. Can a charity reserve it again? | No. Only food with the status Available can be reserved. Collected food shows "This food is no longer available." Reserved food keeps the FB-12 messages, and expired food keeps the FB-11 message. Blago builds it in FB-07 |

## FB-08 Cancel a reservation

| # | Question | Agreed answer |
|---|---|---|
| 1 | Until when can a charity cancel? | As long as the reservation is active |
| 2 | The charity cancels after the deadline. What does the listing show? | Expired, not Available |
| 3 | Can a charity change the collection time? | No. It cancels and reserves again |
| 4 | Another charity tries to cancel with the direct link. What happens? | 403, and nothing changes |
| 5 | The card says that an admin can cancel too. Can the donor? | No, only the charity that reserved it or an admin, as on the card. A donor asks an admin |
| 6 | A charity cancels at the same moment as the expiry command runs (FB-11). What happens? | The first one to save wins. The other sees that the reservation is not active any more and changes nothing. The deadline has passed, so the food shows Expired in both cases |
| 7 | Can a charity still cancel while the reservations switch (FB-29) is off? | Yes. The switch stops only new reservations |

## FB-12 No duplicate reservations

| # | Question | Agreed answer |
|---|---|---|
| 1 | What does the second charity read? | "Sorry, this food has just been reserved." Then the list of food on offer |
| 2 | Two charities press Reserve at the same moment. What does the slower one see? | The same message, not an error page |
| 3 | The same charity presses Reserve twice. What does it read? | One reservation only, and its own message: "You have already reserved this food." |
| 4 | A reservation was cancelled. Can the food be reserved again, also by the same charity? | Yes. Only active reservations count |

## FB-11 Expired food cannot be reserved

| # | Question | Agreed answer |
|---|---|---|
| 1 | A charity opens the reserve page at 17:59 and presses Reserve at 18:01. The deadline was 18:00. | Refused, with the message that the food has expired |
| 2 | Who runs the command, and when? | One of us by hand, also in the demo. The pages show Expired without it (FB-05) |
| 3 | Somebody runs the command twice. | The second time changes nothing |
| 4 | The command cancels an open reservation. How do we know later that the charity did not cancel it? | We cannot tell from the status. We accept this for the pilot and write it in the technical debt list (FB-28) |
| 5 | The food was collected, but the donor forgot to confirm it. | It becomes Expired. We accept this for the pilot and say so in the README |

## FB-06 Search and filter donations

| # | Question | Agreed answer |
|---|---|---|
| 1 | Does search replace the "Food on offer" page of FB-03? | Yes, the same page with filters on top, for every logged-in user |
| 2 | Which words count as a match? | Part of a word, with capital or small letters: "veg" finds "Mixed Vegetables". Text looks in the title and the description |
| 3 | A charity fills in "bread" and "Northtown". Must both match? | Yes. Empty filters are ignored |
| 4 | Nothing matches. | The page says so, and the filters stay filled in |
| 5 | We cut sorting on 27 December. In which order do we show the results? | The nearest deadline first, as in the food list now |
| 6 | A charity writes "north" in the location filter. Does it find "Northtown"? | Yes. Part of a word is enough in the location too, with capital or small letters |
