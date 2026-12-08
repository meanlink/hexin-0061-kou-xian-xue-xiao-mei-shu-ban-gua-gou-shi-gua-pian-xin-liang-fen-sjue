CREATE TABLE art_rows (
    code text PRIMARY KEY,
    wing text NOT NULL,
    slot_count smallint NOT NULL CHECK (slot_count BETWEEN 2 AND 16),
    target_gap_mm numeric(6,3) NOT NULL CHECK (target_gap_mm BETWEEN 0 AND 30),
    gap_tolerance_mm numeric(6,3) NOT NULL CHECK (gap_tolerance_mm BETWEEN 0.1 AND 3),
    category text CHECK (category IN ('flush','offset')),
    signed_by text REFERENCES users(username)
);
CREATE TABLE row_places (
    row_code text NOT NULL REFERENCES art_rows(code),
    ordinal smallint NOT NULL CHECK (ordinal BETWEEN 1 AND 16),
    board_code text NOT NULL UNIQUE,
    trial_ref text NOT NULL UNIQUE REFERENCES trial_categories(trial_ref),
    placed_by text NOT NULL REFERENCES users(username),
    PRIMARY KEY (row_code,ordinal),
    FOREIGN KEY (trial_ref,board_code) REFERENCES hanging_trials(ref,board_code)
);
