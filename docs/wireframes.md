# Wireframes

FB-23 (Jira FOOD-8). Five screens, drawn for a phone first, so that we agree them before we code. They show what is on each screen and in which order. Colours and fonts are not in the drawings: they came with the base page (FB-27), in `static/site.css`.

The fields come from the Jira stories and the [entity-relationship diagram](erd.md). All names, places, food and numbers are invented.

**How to read the drawings**

- The blue numbers belong to the table under each drawing.
- A dashed box only appears when it is needed, for example an error message.
- The blue dashed line shows about how much fits on a small phone (360 x 640 px) before you scroll.
- To change a drawing, edit its SVG file in `docs/wireframes/` with a text editor, then open it in a browser to check it.

## The walk-through for Sprint 1 planning

One box of vegetables goes through all five screens. Maria and Samuel are two of our [personas](stakeholders-and-personas.md).

| What happens | Screen | Built in |
|---|---|---|
| Maria, the donor, logs in. | [1. Login](#1-login) | Sprint 1 |
| She lists 12 kg of mixed vegetables. | [2. Listing form](#2-listing-form) | Sprint 1 |
| Samuel, from the charity, finds them and reserves them. | [3. Search](#3-search) | Sprint 2 |
| Maria sees when they will be collected, and by whom. | [4. Donor dashboard](#4-donor-dashboard) | Sprint 3 |
| Samuel sees where and when to go. | [5. Charity dashboard](#5-charity-dashboard) | Sprint 3 |

Screens 1 and 2 need a decision first, because we build them in Sprint 1. The others can still change.

## 1. Login

![Wireframe of the login screen on a phone: error message, username, password, log in button and register button](wireframes/1-login.svg)

| # | What | Field in the ERD | Story |
|---|---|---|---|
| 1 | Message after a wrong login. It does not say which of the two was wrong. | | FB-02 |
| 2 | Username. Not the email, because only the username is unique. | `User.username` | FB-02 |
| 3 | Password, hidden while you type. | `User.password` | FB-02 |
| 4 | Log in. A donor goes to screen 4, a charity to screen 5. See question 1 for Sprint 1. | `User.role` | FB-02 |
| 5 | Opens the registration page, which is not one of the five screens. | | FB-01 |

## 2. Listing form

![Wireframe of the listing form on a phone: title, category, quantity, unit, location, deadline, optional description and create button](wireframes/2-listing-form.svg)

| # | What | Field in the ERD | Story |
|---|---|---|---|
| 1 | Title. | `Listing.title` | FB-03 |
| 2 | Category: bakery, fruit and veg, dairy, meat and fish, prepared meals, dry food or other. | `Listing.category` | FB-03 |
| 3 | Quantity, a whole number above 0, and its unit: kg, items, boxes or portions. | `Listing.quantity`, `Listing.unit` | FB-03 |
| 4 | Location. We ask for town and postcode, because charities search for them on screen 3. | `Listing.location` | FB-03 |
| 5 | Deadline, chosen with the date and time picker of the phone. | `Listing.collection_deadline` | FB-03 |
| 6 | Error messages stand under their own field and say what to fix: a missing field, a quantity that is not above 0, or a deadline in the past. | | FB-03 |
| 7 | Description, the only optional field. | `Listing.description` | FB-03 |
| 8 | Saves the listing as Available. | `Listing.status` | FB-03 |

**Editing (FB-04)** uses the same form, with the title "Edit listing" and the button "Save changes". Only the donor who owns the listing can open it, and only while the listing is Available.

## 3. Search

![Wireframe of the search screen on a phone: text, category, town or postcode and sorting, then food cards with a reserve button](wireframes/3-search.svg)

| # | What | Field in the ERD | Story |
|---|---|---|---|
| 1 | Searches for text in the title and the description. | `Listing.title`, `Listing.description` | FB-06 |
| 2 | Filters for category and location. All filters work together. The location is plain text, so we cannot sort by distance. | `Listing.category`, `Listing.location` | FB-06 |
| 3 | Sort by deadline, newest or quantity. Without sorting, the Search button takes the whole row. | `Listing.collection_deadline`, `Listing.created_at`, `Listing.quantity` | FB-06 |
| 4 | The number of results. Before anybody searches, the page shows all food that can be reserved. If nothing matches, it says so here. | `Listing.status` | FB-06 |
| 5 | One card for each listing, with the status as a word. | `Listing`, and the donor's `User.organisation` | FB-05, FB-06 |
| 6 | Reserve. The charity then chooses a collection time. That step is not one of the five screens. | `Reservation.collection_time` | FB-07 |

## 4. Donor dashboard

![Wireframe of the donor dashboard on a phone: collections due, listings that are not reserved yet, and totals](wireframes/4-donor-dashboard.svg)

| # | What | Field in the ERD | Story |
|---|---|---|---|
| 1 | Create listing is always in the menu of a donor. | | FB-03 |
| 2 | Collections due: the Reserved listings, the soonest collection first. | `Listing.status` | FB-09 |
| 3 | When the food will be collected, and by which charity. | `Reservation.collection_time`, the charity's `User.organisation` | FB-09 |
| 4 | Confirm collection, only before the deadline. Listing and reservation become Collected. | `Listing.status`, `Reservation.status` | FB-14 |
| 5 | Not reserved yet: the Available listings, the nearest deadline first. Parts 2 and 5 together are the active listings. | `Listing.status` | FB-09 |
| 6 | Edit. It is only here, because a reserved listing cannot be edited. | | FB-04 |
| 7 | Totals: listed, collected and expired. They are last, so they are easy to leave out if we run late. | counted from `Listing.status` | FB-09 |

## 5. Charity dashboard

![Wireframe of the charity dashboard on a phone: scheduled collections with time and location, then recent collected and cancelled items](wireframes/5-charity-dashboard.svg)

| # | What | Field in the ERD | Story |
|---|---|---|---|
| 1 | Search food is always in the menu of a charity. | | FB-06 |
| 2 | Scheduled collections: the active reservations, the soonest first. | `Reservation.status` | FB-10 |
| 3 | Time and location are in bold, because a volunteer needs them first. | `Reservation.collection_time`, `Listing.location` | FB-10 |
| 4 | Cancel reservation. The listing goes back to Available, unless its deadline has passed. | `Reservation.status`, `Listing.status` | FB-08 |
| 5 | Recent collected and cancelled items, the newest first. | `Reservation.status` | FB-10 |

## The same on every screen

For the base page (FB-27):

- One column on a phone. Fields and buttons are at least 44 px high, so they are easy to tap.
- Every field has a label above it that stays there while you type.
- The status is a word in a box, never only a colour (FB-05).
- The menu has two links that are always visible, so it needs no JavaScript. The current page is bold and underlined.
- Log out is at the top right of every page after login.

| Screen | On a laptop |
|---|---|
| 1 and 2 | Still one column, in the middle of the page |
| 3 | The filters in one row, and the cards next to each other |
| 4 | Collections due on the left, not reserved yet on the right, totals below |
| 5 | Scheduled collections on the left, recent on the right |

## Questions for Sprint 1 planning

Drawing the screens showed four things that the stories do not answer yet.

1. **What do people see after login in Sprint 1?** The dashboards come in Sprint 3 and search in Sprint 2. But FB-03 says that every logged-in user can see a new listing, FB-04 needs a way to open it for editing, and FB-05 shows its status. *Suggestion:* one plain list of all listings, with the cards of screen 3 but without the filters and Reserve. In Sprint 2 it becomes the search page.
2. **Which fields are required?** FB-03 says all fields. The ERD also has a title, which FB-03 does not mention, and an optional description. *Drawn:* title required, description optional.
3. **Which units are there?** FB-03 says kg, portions or items. The ERD also has boxes. *Drawn:* all four.
4. **Where is log out?** No story mentions it. *Drawn:* a button on every page. We could add it to FB-02.

## For later sprints

- **FB-07 (Sprint 2):** Reserve needs a step to choose the collection time. It still has to be drawn.
- **FB-06 (Sprint 2):** sorting by quantity compares different units, for example 12 kg with 40 items.
- **FB-14 (Sprint 3):** a collection cannot be confirmed after the deadline. If a donor forgets the button, food that was collected will show as Expired.
