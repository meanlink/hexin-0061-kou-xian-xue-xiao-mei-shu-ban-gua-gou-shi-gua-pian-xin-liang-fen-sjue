from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from core.errors import DomainError


class RowForm(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    code: str = Field(pattern=r"^[A-Z][A-Z0-9-]{2,23}$")
    wing: str = Field(min_length=3, max_length=60)
    slot_count: int = Field(ge=2, le=16)
    target_gap_mm: Decimal = Field(ge=0, le=30, decimal_places=3)
    gap_tolerance_mm: Decimal = Field(ge=0.1, le=3, decimal_places=3)


def row(conn, code, lock=False):
    query = "SELECT * FROM art_rows WHERE code=%s"
    found = conn.execute(query + (" FOR UPDATE" if lock else ""), (code,)).fetchone()
    if found is None:
        raise DomainError(404, "School artwork row not found")
    return found


def new_row(conn, form):
    return conn.execute(
        """INSERT INTO art_rows (code,wing,slot_count,target_gap_mm,gap_tolerance_mm)
           VALUES (%(code)s,%(wing)s,%(slot_count)s,%(target_gap_mm)s,%(gap_tolerance_mm)s) RETURNING *""",
        form.model_dump(),
    ).fetchone()


def layout(conn, code):
    item = row(conn, code)
    placements = conn.execute(
        """SELECT p.*,a.work_title,h.bottom_gap_mm
           FROM row_places p JOIN art_boards a ON a.code=p.board_code
           JOIN hanging_trials h ON h.ref=p.trial_ref
           WHERE p.row_code=%s ORDER BY p.ordinal""", (code,),
    ).fetchall()
    return {**item, "boards": placements}


def approve(conn, code, actor):
    item = row(conn, code, lock=True)
    actual = conn.execute("SELECT count(*) AS n FROM row_places WHERE row_code=%s", (code,)).fetchone()["n"]
    if actual != item["slot_count"]:
        raise DomainError(409, "The complete row has to be placed before publication")
    if not item["signed_by"]:
        conn.execute("UPDATE art_rows SET signed_by=%s WHERE code=%s", (actor, code))
    return layout(conn, code)
