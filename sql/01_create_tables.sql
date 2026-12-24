DROP TABLE IF EXISTS sales;
DROP TABLE IF EXISTS stores;

CREATE TABLE stores (
    store_id                INTEGER PRIMARY KEY,
    store_type              TEXT,
    assortment              TEXT,
    competition_distance    INTEGER,
    competition_open_month  INTEGER,
    competition_open_year   INTEGER,
    promo2                  INTEGER,
    promo2_since_week       INTEGER,
    promo2_since_year       INTEGER,
    promo_interval          TEXT
);

CREATE TABLE sales (
    store_id        INTEGER REFERENCES stores(store_id),
    day_of_week     INTEGER,
    sale_date       DATE,
    sales           INTEGER,
    customers       INTEGER,
    is_open         INTEGER,
    promo           INTEGER,
    state_holiday   TEXT,
    school_holiday  INTEGER,
    PRIMARY KEY (store_id, sale_date)
);