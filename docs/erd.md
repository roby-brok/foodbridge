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
