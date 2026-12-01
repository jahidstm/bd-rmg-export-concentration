-- Tables for the cleaned BGMEA data. Values are million USD.
DROP TABLE IF EXISTS rmg_vs_total, woven_knit, products, markets;

CREATE TABLE rmg_vs_total (
    fy           text PRIMARY KEY,
    fy_start     int NOT NULL,
    rmg          numeric NOT NULL,
    total_export numeric NOT NULL,
    marked_r     boolean NOT NULL
);

CREATE TABLE woven_knit (
    fy       text PRIMARY KEY,
    fy_start int NOT NULL,
    woven    numeric NOT NULL,
    knit     numeric NOT NULL,
    rmg      numeric NOT NULL,
    marked_r boolean NOT NULL
);

CREATE TABLE products (
    fy       text NOT NULL,
    fy_start int NOT NULL,
    product  text NOT NULL,
    value    numeric NOT NULL,
    marked_r boolean NOT NULL,
    PRIMARY KEY (fy, product)
);

CREATE TABLE markets (
    fy           text NOT NULL,
    fy_start     int NOT NULL,
    market       text NOT NULL,
    block        text NOT NULL,
    woven        numeric NOT NULL,
    knit         numeric NOT NULL,
    total        numeric NOT NULL,
    is_aggregate boolean NOT NULL,
    PRIMARY KEY (fy, market)
);
