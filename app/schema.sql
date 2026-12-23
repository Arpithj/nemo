CREATE TABLE items (
    id          INTEGER PRIMARY KEY,
    kind        TEXT NOT NULL CHECK (kind IN ('lost', 'found')),
    title       TEXT NOT NULL,
    category    TEXT NOT NULL,
    place       TEXT NOT NULL,
    happened_on TEXT NOT NULL,
    description TEXT NOT NULL,
    contact     TEXT NOT NULL,
    code        TEXT NOT NULL,
    reported_on TEXT NOT NULL,
    returned_on TEXT
);

CREATE TABLE claims (
    id         INTEGER PRIMARY KEY,
    item_id    INTEGER NOT NULL REFERENCES items (id) ON DELETE CASCADE,
    name       TEXT NOT NULL,
    contact    TEXT NOT NULL,
    message    TEXT NOT NULL,
    claimed_on TEXT NOT NULL
);
