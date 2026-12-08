CREATE TABLE yardstick_examples (
    ref text PRIMARY KEY,
    hook_span_mm numeric(6,2) NOT NULL CHECK (hook_span_mm BETWEEN 10 AND 150),
    curvature_mm numeric(6,3) NOT NULL CHECK (curvature_mm BETWEEN 0 AND 15),
    eccentricity_mm numeric(6,3) NOT NULL CHECK (eccentricity_mm BETWEEN 0 AND 12),
    category text NOT NULL CHECK (category IN ('flush','offset','hold'))
);
CREATE TABLE trial_categories (
    trial_ref text PRIMARY KEY REFERENCES hanging_trials(ref),
    category text NOT NULL CHECK (category IN ('flush','offset','hold')),
    confidence numeric(7,6) NOT NULL CHECK (confidence BETWEEN 0 AND 1),
    anchor_count smallint NOT NULL CHECK (anchor_count >= 6),
    gauge_digest char(64) NOT NULL,
    centroids jsonb NOT NULL
);
