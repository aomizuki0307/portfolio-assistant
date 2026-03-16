-- =============================================================
-- Discord Server Scraper — SQLite Relational Schema
-- =============================================================
-- Designed for extracting structured data from Discord servers
-- and public websites into a clean, normalized database.
--
-- Deliverable context:
--   1. CSV/text export  (for Google NotebookLM Pro)
--   2. SQLite database  (this schema)
-- =============================================================

PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

-- -----------------------------------------------------------
-- Servers / Sources
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS servers (
    id          INTEGER PRIMARY KEY,
    name        TEXT    NOT NULL,
    source_type TEXT    NOT NULL CHECK (source_type IN ('discord', 'website')),
    source_url  TEXT,
    scraped_at  TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

-- -----------------------------------------------------------
-- Channels (Discord) or Sections (Website)
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS channels (
    id          INTEGER PRIMARY KEY,
    server_id   INTEGER NOT NULL REFERENCES servers(id) ON DELETE CASCADE,
    name        TEXT    NOT NULL,
    channel_type TEXT   NOT NULL DEFAULT 'text'
        CHECK (channel_type IN ('text', 'forum', 'announcement', 'web_section')),
    position    INTEGER
);

CREATE INDEX idx_channels_server ON channels(server_id);

-- -----------------------------------------------------------
-- Users / Authors
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id          INTEGER PRIMARY KEY,
    username    TEXT    NOT NULL,
    display_name TEXT,
    avatar_url  TEXT,
    is_bot      INTEGER NOT NULL DEFAULT 0
);

-- -----------------------------------------------------------
-- Items (rules, proposals, topics, etc.)
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS items (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    channel_id      INTEGER NOT NULL REFERENCES channels(id) ON DELETE CASCADE,
    title           TEXT    NOT NULL,
    description     TEXT,
    category        TEXT,
    start_date      TEXT,                       -- ISO 8601
    end_date        TEXT,                       -- ISO 8601
    status          TEXT    NOT NULL DEFAULT 'open'
        CHECK (status IN ('open', 'closed', 'resolved', 'cancelled')),
    final_outcome   TEXT,                       -- resolution summary
    source_url      TEXT,                       -- permalink
    created_at      TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE INDEX idx_items_channel ON items(channel_id);
CREATE INDEX idx_items_status  ON items(status);

-- -----------------------------------------------------------
-- Comments / Discussion
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS comments (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id     INTEGER NOT NULL REFERENCES items(id) ON DELETE CASCADE,
    user_id     INTEGER NOT NULL REFERENCES users(id),
    content     TEXT    NOT NULL,
    posted_at   TEXT    NOT NULL,                -- original timestamp (ISO 8601)
    edited_at   TEXT,
    reply_to_id INTEGER REFERENCES comments(id), -- thread / reply chain
    source_url  TEXT                              -- message permalink
);

CREATE INDEX idx_comments_item    ON comments(item_id);
CREATE INDEX idx_comments_user    ON comments(user_id);
CREATE INDEX idx_comments_posted  ON comments(posted_at);

-- -----------------------------------------------------------
-- Voting Rounds
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS voting_rounds (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id     INTEGER NOT NULL REFERENCES items(id) ON DELETE CASCADE,
    round_number INTEGER NOT NULL DEFAULT 1,
    title       TEXT,
    opened_at   TEXT    NOT NULL,
    closed_at   TEXT,
    UNIQUE (item_id, round_number)
);

CREATE INDEX idx_voting_rounds_item ON voting_rounds(item_id);

-- -----------------------------------------------------------
-- Votes (individual ballots)
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS votes (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    voting_round_id INTEGER NOT NULL REFERENCES voting_rounds(id) ON DELETE CASCADE,
    user_id         INTEGER NOT NULL REFERENCES users(id),
    choice          TEXT    NOT NULL,           -- 'yes', 'no', 'abstain', or custom option
    voted_at        TEXT    NOT NULL,
    UNIQUE (voting_round_id, user_id)          -- one vote per user per round
);

CREATE INDEX idx_votes_round ON votes(voting_round_id);

-- -----------------------------------------------------------
-- Vote Summary View (percentages per round)
-- -----------------------------------------------------------
CREATE VIEW IF NOT EXISTS vote_summary AS
SELECT
    vr.id           AS round_id,
    vr.item_id,
    vr.round_number,
    v.choice,
    COUNT(*)        AS vote_count,
    ROUND(COUNT(*) * 100.0 / NULLIF(total.total_votes, 0), 1) AS percentage
FROM votes v
JOIN voting_rounds vr ON vr.id = v.voting_round_id
JOIN (
    SELECT voting_round_id, COUNT(*) AS total_votes
    FROM votes
    GROUP BY voting_round_id
) total ON total.voting_round_id = v.voting_round_id
GROUP BY vr.id, v.choice
ORDER BY vr.item_id, vr.round_number, vote_count DESC;

-- -----------------------------------------------------------
-- Attachments (optional: files, images linked in messages)
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS attachments (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    comment_id  INTEGER NOT NULL REFERENCES comments(id) ON DELETE CASCADE,
    filename    TEXT    NOT NULL,
    file_url    TEXT    NOT NULL,
    file_size   INTEGER,
    content_type TEXT
);

CREATE INDEX idx_attachments_comment ON attachments(comment_id);
