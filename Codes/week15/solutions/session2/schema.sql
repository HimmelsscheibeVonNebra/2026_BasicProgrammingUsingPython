CREATE TABLE IF NOT EXISTS quotes (
    date   TEXT NOT NULL,
    code   TEXT NOT NULL,
    name   TEXT NOT NULL,
    market TEXT NOT NULL,
    previous_close INTEGER NOT NULL
        CHECK (previous_close > 0),
    close  INTEGER NOT NULL
        CHECK (close > 0),
    volume INTEGER NOT NULL
        CHECK (volume >= 0),
    PRIMARY KEY (date, code)
);

CREATE TABLE IF NOT EXISTS revenues (
    code    TEXT NOT NULL,
    year    INTEGER NOT NULL,
    won     INTEGER NOT NULL CHECK (won > 0),
    fetched TEXT NOT NULL,
    PRIMARY KEY (code, year)
);

CREATE TABLE IF NOT EXISTS rates (
    date    TEXT PRIMARY KEY,
    usd_krw REAL NOT NULL CHECK (usd_krw > 0),
    fetched TEXT NOT NULL
);
