from hashlib import sha256
import json

from psycopg.types.json import Jsonb

from core.errors import DomainError
from domain.centroids import group
from domain.examples import reference
from domain.hangs import hang
from domain.hardware import board, hook


def result(conn, ref):
    row = conn.execute("SELECT * FROM trial_categories WHERE trial_ref=%s", (ref,)).fetchone()
    if row is None:
        raise DomainError(404, "Hang trial has no assessed eccentricity class")
    return row


def assess(conn, ref):
    item = hang(conn, ref, lock=True)
    existing = conn.execute("SELECT * FROM trial_categories WHERE trial_ref=%s", (ref,)).fetchone()
    if existing:
        return existing
    board_row = board(conn, item["board_code"])
    hook_row = hook(conn, item["hook_code"])
    target = {"hook_span_mm": hook_row["span_mm"], "curvature_mm": board_row["curvature_mm"],
              "eccentricity_mm": item["eccentricity_mm"]}
    training = reference(conn)
    category, confidence, centers = group(training, target)
    digest = sha256(json.dumps([target, training], sort_keys=True, default=str).encode()).hexdigest()
    return conn.execute(
        """INSERT INTO trial_categories (trial_ref,category,confidence,anchor_count,gauge_digest,centroids)
           VALUES (%s,%s,%s,%s,%s,%s) RETURNING *""",
        (ref, category, confidence, len(training), digest, Jsonb(centers)),
    ).fetchone()
