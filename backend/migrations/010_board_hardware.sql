CREATE TABLE art_boards (
    code text PRIMARY KEY,
    work_title text NOT NULL,
    curvature_mm numeric(6,3) NOT NULL CHECK (curvature_mm BETWEEN 0 AND 15)
);
CREATE TABLE hook_patterns (
    code text PRIMARY KEY,
    span_mm numeric(6,2) NOT NULL CHECK (span_mm BETWEEN 10 AND 150)
);
CREATE TABLE hanging_trials (
    ref text PRIMARY KEY,
    board_code text NOT NULL REFERENCES art_boards(code),
    hook_code text NOT NULL REFERENCES hook_patterns(code),
    eccentricity_mm numeric(6,3) NOT NULL CHECK (eccentricity_mm BETWEEN 0 AND 12),
    bottom_gap_mm numeric(6,3) NOT NULL CHECK (bottom_gap_mm BETWEEN 0 AND 30),
    operator text NOT NULL REFERENCES users(username),
    UNIQUE (ref,board_code)
);
