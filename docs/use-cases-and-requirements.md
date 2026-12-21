# Use cases and requirements

FB-21 (Jira FOOD-6). Who uses FoodBridge, what each of them can do, and one list of what the app must do so that nothing from the brief is missing. The stories in Jira give the details and the acceptance criteria.

## Actors

- **Donor:** a supermarket, restaurant or café that gives surplus food.
- **Charity:** a recipient organisation that collects the food. In the code its role is `recipient`.
- **Admin:** FoodBridge staff who look after the pilot.

## Use case diagram

GitHub draws the diagram below from the text. Dotted arrows show a check that is always part of another use case (include).

```mermaid
flowchart LR
    donor["Donor"]
    charity["Charity"]
    admin["Admin"]

    subgraph app["FoodBridge"]
        register(["Register an organisation<br/>FB-01"])
        login(["Log in<br/>FB-02"])
        status(["See the status of food<br/>FB-05"])
        create(["Create a listing<br/>FB-03"])
        edit(["Edit own listing<br/>FB-04"])
        confirm(["Confirm collection<br/>FB-14"])
        donordash(["Donor dashboard<br/>FB-09"])
        search(["Search and filter food<br/>FB-06"])
        reserve(["Reserve a collection<br/>FB-07"])
        cancel(["Cancel a reservation<br/>FB-08"])
        charitydash(["Charity dashboard<br/>FB-10"])
        report(["Donation report<br/>FB-13a"])
        export(["Export donations to CSV<br/>FB-13b"])
        notexpired(["Check the food has not expired<br/>FB-11"])
        noduplicate(["Check there is no other active reservation<br/>FB-12"])
    end

    donor --- register
    donor --- login
    donor --- status
    donor --- create
    donor --- edit
    donor --- confirm
    donor --- donordash

    charity --- register
    charity --- login
    charity --- status
    charity --- search
    charity --- reserve
    charity --- cancel
    charity --- charitydash

    admin --- login
    admin --- status
    admin --- cancel
    admin --- confirm
    admin --- report
    admin --- export

    reserve -. include .-> notexpired
    reserve -. include .-> noduplicate
```

What the diagram does not show:

- An admin can open every page (FB-02). The lines above show only what is special about the admin.
- Admins are not created by registration. Registration offers only Donor or Charity (FB-01).
- Listings expire at their deadline with no actor: a command saves the Expired status and cancels open reservations (FB-11).

## Functional requirements

All eight features of the brief, with the stories that build them.

| # | The app must | Stories |
|---|---|---|
| F1 | Let donors and charities register with a role, and log them in so that each role sees only its own pages | FB-01, FB-02 |
| F2 | Let a donor create and edit a listing with category, quantity, location and collection deadline | FB-03, FB-04 |
| F3 | Let a charity search and filter the food that can still be reserved | FB-06 |
| F4 | Let a charity reserve a collection with a time before the deadline, and cancel it | FB-07, FB-08 |
| F5 | Track the status of every listing: available, reserved, collected or expired | FB-05, FB-14 |
| F6 | Show dashboards: a donor sees active listings and collections due, a charity sees scheduled collections | FB-09, FB-10 |
| F7 | Refuse a second active reservation for the same listing, and any reservation of expired food | FB-11, FB-12 |
| F8 | Give admins oversight of everything and a donation report, with a CSV export | FB-02, FB-13a, FB-13b |

## Non-functional requirements

| # | Requirement | How we check it | Stories |
|---|---|---|---|
| N1 | **Phone:** every page works on a phone screen first, then on a laptop | Wireframes phone first, usability tests | FB-23, FB-27, FB-25, FB-33 |
| N2 | **Keyboard:** every page can be used with the keyboard only, and the status is shown as text, not only as a colour | Exploratory test with keyboard and screen reader | FB-05, FB-18c |
| N3 | **Passwords:** passwords are stored hashed, never as plain text, and no password or key is ever committed to Git | Unit test on registration, code review | FB-01 |
| N4 | **Error messages:** wrong input is refused with a clear message that says what to fix, for example a deadline in the past | Unit tests and behave scenarios on the forms | FB-03, FB-07, FB-12, FB-18d |
| N5 | **Access control:** each role is refused on the pages of the others, and the search box is safe from SQL injection | Automatic security tests | FB-02, FB-30 |
| N6 | **Personal data:** we keep only the personal data we need and say why on a privacy page | Personal data list | FB-31 |
| N7 | **UK time:** deadlines and collection times are in UK time | Unit tests on deadlines | FB-03, FB-05, FB-07, FB-11 |

## Not in the pilot

Reminders (FB-15), the impact report (FB-16) and route suggestions (FB-17) are in the backlog but not planned, as the brief makes them optional.
