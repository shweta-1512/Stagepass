# Stagepass database relationships

```mermaid
erDiagram
    AUTH_USER ||--o{ CORE_CHECKOUT : starts
    CORE_EVENT ||--o{ CORE_CHECKOUT : prices
    CORE_CHECKOUT o|--o| CORE_PAYMENT : settles
    CORE_CHECKOUT {
        varchar order PK
        int user_id FK
        int event_id FK
        int quantity
        bigint paise
        uuid payment_id FK
        timestamptz created
    }
    CORE_CHALLENGE {
        int id PK
        varchar email
        varchar purpose
        varchar digest
        int tries
        timestamptz sent
    }
    AUTH_USER o|--o{ CORE_EVENT : organizes
    AUTH_USER ||--o{ CORE_PAYMENT : attempts
    CORE_EVENT ||--o{ CORE_PAYMENT : receives
    CORE_BOOKING o|--o| CORE_PAYMENT : links
    AUTH_USER }o--o{ AUTH_GROUP : joins
    CORE_MESSAGE {
        int id PK
        varchar name
        varchar email
        varchar body
        boolean resolved
        timestamptz created
    }
    CORE_PAYMENT {
        uuid reference PK
        varchar gateway_id UK
        int user_id FK
        int event_id FK
        uuid booking_id FK
        decimal amount
        varchar status
        timestamptz created
    }
    AUTH_USER ||--o{ CORE_BOOKING : reserves
    CORE_EVENT ||--o{ CORE_BOOKING : receives
    CORE_CATEGORY ||--o{ CORE_EVENT : groups
    AUTH_USER {
        int id PK
        varchar username UK
        varchar email
        varchar password
        boolean is_staff
        boolean is_active
    }
    CORE_CATEGORY {
        int id PK
        varchar name UK
    }
    CORE_EVENT {
        int id PK
        int category_id FK
        int organizer_id FK
        varchar title
        varchar venue
        text description
        varchar image
        timestamptz starts
        decimal price
        int capacity
        boolean active
    }
    CORE_BOOKING {
        uuid id PK
        int user_id FK
        int event_id FK
        int quantity
        decimal total
        timestamptz created
        boolean cancelled
    }
```

The diagram shows the relevant Django user columns. Password stores a Django password hash. Foreign keys protect booking history from deletion. Each booking has one owner and covers one event. Quantity and capacity must be positive. Price and total must be nonnegative.
