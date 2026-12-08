from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from core.errors import DomainError

FEATURES = ("hook_span_mm", "curvature_mm", "eccentricity_mm")
GROUPS = ("flush", "offset", "hold")
MAX_EXAMPLES = 240


class ExampleForm(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    ref: str = Field(pattern=r"^[A-Z][A-Z0-9-]{2,23}$")
    hook_span_mm: Decimal = Field(ge=10, le=150, decimal_places=2)
    curvature_mm: Decimal = Field(ge=0, le=15, decimal_places=3)
    eccentricity_mm: Decimal = Field(ge=0, le=12, decimal_places=3)
    category: Literal["flush", "offset", "hold"]


def reference(conn):
    return conn.execute("SELECT * FROM yardstick_examples ORDER BY ref LIMIT 240").fetchall()


def record(conn, form):
    conn.execute("SELECT pg_advisory_xact_lock(612610)")
    if len(reference(conn)) >= MAX_EXAMPLES:
        raise DomainError(409, "Calibration library already has 240 samples")
    return conn.execute(
        """INSERT INTO yardstick_examples (ref,hook_span_mm,curvature_mm,eccentricity_mm,category)
           VALUES (%(ref)s,%(hook_span_mm)s,%(curvature_mm)s,%(eccentricity_mm)s,%(category)s) RETURNING *""",
        form.model_dump(),
    ).fetchone()
