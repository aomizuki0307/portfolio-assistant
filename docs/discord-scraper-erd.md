# Discord Scraper — Entity Relationship Diagram

Relational schema for extracting structured data from Discord servers and public websites into SQLite.

```mermaid
erDiagram
    servers {
        int id PK
        text name
        text source_type "discord | website"
        text source_url
        text scraped_at
    }

    channels {
        int id PK
        int server_id FK
        text name
        text channel_type "text | forum | announcement | web_section"
        int position
    }

    users {
        int id PK
        text username
        text display_name
        text avatar_url
        int is_bot
    }

    items {
        int id PK
        int channel_id FK
        text title
        text description
        text category
        text start_date
        text end_date
        text status "open | closed | resolved | cancelled"
        text final_outcome
        text source_url
        text created_at
    }

    comments {
        int id PK
        int item_id FK
        int user_id FK
        text content
        text posted_at
        text edited_at
        int reply_to_id FK "self-ref"
        text source_url
    }

    voting_rounds {
        int id PK
        int item_id FK
        int round_number
        text title
        text opened_at
        text closed_at
    }

    votes {
        int id PK
        int voting_round_id FK
        int user_id FK
        text choice
        text voted_at
    }

    attachments {
        int id PK
        int comment_id FK
        text filename
        text file_url
        int file_size
        text content_type
    }

    servers        ||--o{ channels       : "has"
    channels       ||--o{ items          : "contains"
    items          ||--o{ comments       : "discussed in"
    items          ||--o{ voting_rounds  : "voted on"
    users          ||--o{ comments       : "authored"
    users          ||--o{ votes          : "cast"
    voting_rounds  ||--o{ votes          : "tallied in"
    comments       ||--o{ attachments    : "attached to"
    comments       o|--o| comments       : "replies to"
```

## Design Decisions

| Decision | Rationale |
|----------|-----------|
| `source_type` on servers | Unified schema for both Discord and website sources |
| Separate `voting_rounds` + `votes` | Supports multiple voting rounds per item with per-user ballots |
| `vote_summary` VIEW | Pre-computed percentages via SQL view — no application logic needed |
| `reply_to_id` self-reference | Preserves Discord thread/reply structure |
| ISO 8601 timestamps | Consistent, sortable, timezone-aware format |
| WAL journal mode | Better concurrent read performance for scraping workloads |

## CSV Export

All tables can be exported with a single command:

```bash
sqlite3 discord_data.db -header -csv "SELECT * FROM items;" > items.csv
sqlite3 discord_data.db -header -csv "SELECT * FROM vote_summary;" > vote_summary.csv
```
