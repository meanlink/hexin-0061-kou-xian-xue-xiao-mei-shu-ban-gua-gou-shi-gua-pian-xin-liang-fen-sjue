from pydantic import BaseModel, ConfigDict, Field

from core.errors import DomainError
from domain.assessments import result
from domain.hangs import hang
from domain.hardware import board
from domain.rows import row


class PlacementForm(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    trial_ref: str = Field(pattern=r"^[A-Z][A-Z0-9-]{2,29}$")
    ordinal: int = Field(ge=1, le=16)


def place(conn, row_code, form, actor):
    target = row(conn, row_code, lock=True)
    if target["signed_by"] or form.ordinal > target["slot_count"]:
        raise DomainError(409, "The target slot is outside the editable row")
    tested = hang(conn, form.trial_ref)
    board(conn, tested["board_code"], lock=True)
    chosen = result(conn, tested["ref"])["category"]
    if chosen == "hold" or (target["category"] and target["category"] != chosen):
        raise DomainError(409, "Every board in a published row needs the same acceptable eccentricity group")
    if abs(tested["bottom_gap_mm"] - target["target_gap_mm"]) > target["gap_tolerance_mm"]:
        raise DomainError(409, "Trial hangs outside this row's measured bottom-gap range")
    if not target["category"]:
        conn.execute("UPDATE art_rows SET category=%s WHERE code=%s", (chosen, row_code))
    return conn.execute(
        """INSERT INTO row_places (row_code,ordinal,board_code,trial_ref,placed_by)
           VALUES (%s,%s,%s,%s,%s) RETURNING *""", (row_code, form.ordinal, tested["board_code"], tested["ref"], actor),
    ).fetchone()
