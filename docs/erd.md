# Entity-relationship diagram

FB-20 (Jira FOOD-5). The data that FoodBridge needs for the MVP: who gives food, what food is offered and who collects it. The models of FB-01 to FB-14 follow this diagram. GitHub draws the diagram below from the text.

```mermaid
erDiagram
    USER ||--o{ LISTING : "donates (donor)"
    USER ||--o{ RESERVATION : "makes (recipient)"
    LISTING ||--o{ RESERVATION : "is reserved in"

    USER {
        bigint id PK
        varchar username UK "unique"
        varchar email
        varchar password "hashed by Django"
        varchar role "donor, recipient or admin"
        varchar organisation "empty only for staff"
        bool is_staff
        bool is_superuser
        datetime date_joined
    }

    LISTING {
        bigint id PK
        bigint donor_id FK "the User who gives the food"
        varchar title "for example Mixed vegetables"
        text description "optional"
        varchar category "bakery, fruit and veg, dairy, meat and fish, prepared meals, dry food, other"
        int quantity "above 0"
        varchar unit "kg, items, boxes or portions"
        varchar location "collection address"
        datetime collection_deadline "UK time"
        varchar status "available, reserved, collected or expired"
        datetime created_at
        datetime updated_at
    }

    RESERVATION {
        bigint id PK
        bigint listing_id FK "the food that is reserved"
        bigint recipient_id FK "the charity User"
        datetime collection_time "between now and the deadline"
        varchar status "active, cancelled or collected"
        datetime created_at
        datetime updated_at
    }
```

## Entities and keys

| Entity | Primary key | Foreign keys | Story |
|---|---|---|---|
| User | `id` | none | FB-00a (done), FB-01, FB-02 |
| Listing | `id` | `donor_id` → User | FB-03, FB-04, FB-05 |
| Reservation | `id` | `listing_id` → Listing, `recipient_id` → User | FB-07, FB-08, FB-12, FB-14 |

`username` is also unique, so it is a candidate key of User. All primary keys are Django's automatic `id` (BigAutoField).

## Relationships

- **User donates Listing:** one donor has zero or many listings. Every listing has exactly one donor.
- **User makes Reservation:** one recipient (a charity) has zero or many reservations. Every reservation belongs to exactly one recipient.
- **Listing is reserved in Reservation:** one listing has zero or many reservations over time, because a cancelled one stays in the history. **At most one of them is active** (see the constraints).

## Constraints

The database itself refuses bad data, so a bug in a view cannot break these rules.

| Table | Constraint | Why | Story |
|---|---|---|---|
| all | `id` primary key, not null | entity integrity | all |
| User | `username` unique | two people cannot share a login | FB-00a |
| Listing | `donor_id` not null, foreign key, on delete PROTECT | a listing always has a donor, and a donor with listings cannot be deleted | FB-03 |
| Listing | CHECK `quantity > 0` | "quantity must be above 0" | FB-03 |
| Listing | `status` only available, reserved, collected or expired | the four statuses in the brief | FB-05 |
| Reservation | `listing_id` and `recipient_id` not null, foreign keys, on delete PROTECT | a reservation always points to real food and a real charity | FB-07 |
| Reservation | UNIQUE `listing_id` where `status = 'active'` | only one active reservation per listing, so two charities never travel for the same food | FB-12 |
| Reservation | `status` only active, cancelled or collected | a cancelled or collected reservation stays in the history | FB-08, FB-14 |

Nothing is deleted: cancelled, collected and expired rows stay, because the admin report (FB-13a) counts them. That is why the foreign keys use PROTECT and not CASCADE.

Two rules cannot be a simple database constraint, so the code checks them, with unit tests:

- The donor of a listing has the role donor, and the user of a reservation has the role recipient (FB-02, FB-03, FB-07). A foreign key can point to a User, but it cannot look at the role.
- The collection time is between now and the collection deadline (FB-07). It depends on the time when the reservation is made.

## Third normal form check

- **1NF:** every column holds one value, and there are no repeating groups. A listing has one category and one quantity. Several reservations of the same food are rows of Reservation, not a list inside Listing.
- **2NF:** every primary key is a single column (`id`), so no column can depend on only part of a key.
- **3NF:** no column depends on another non-key column. The organisation name and the email of the donor are only in User. Listing keeps `donor_id`, not a copy of them. Reservation keeps `listing_id` and `recipient_id`, not the title, the location or the charity name. If a charity changes its name, we change one row.

**One deliberate exception: `Listing.status`.** It can be worked out from the reservations and the deadline: reserved if there is an active reservation, collected if one was collected, expired if the deadline has passed. We still keep it as a column because:

1. search and the dashboards filter on it all the time (FB-05, FB-06, FB-09, FB-10);
2. FB-11 asks for a command that saves the Expired status.

To stop the two copies disagreeing, the service that reserves, cancels or collects changes the Listing and the Reservation in **one database transaction** (FB-07, FB-08, FB-14).
