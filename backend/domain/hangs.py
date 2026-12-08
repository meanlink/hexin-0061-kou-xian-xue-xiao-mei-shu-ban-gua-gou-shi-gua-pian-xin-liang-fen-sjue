from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from core.errors import DomainError
from domain.hardware import board, hook


class HangForm(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    ref: str = Field(pattern=r"^[A-Z][A-Z0-9-]{2,29}$")
    board_code: str = Field(pattern=r"^[A-Z][A-Z0-9-]{2,23}$")
    hook_code: str = Field(pattern=r"^[A-Z][A-Z0-9-]{2,23}$")
    eccentricity_mm: Decimal = Field(ge=0, le=12, decimal_places=3)
    bottom_gap_mm: Decimal = Field(ge=0, le=30, decimal_places=3)


def hang(conn, ref, lock=False):
    query = "SELECT * FROM hanging_trials WHERE ref=%s"
    row = conn.execute(query + (" FOR UPDATE" if lock else ""), (ref,)).fetchone()
    if row is None:
        raise DomainError(404, "Board hang trial not found")
    return row


def measure(conn, form, actor):
    board(conn, form.board_code, lock=True)
    hook(conn, form.hook_code)
    if conn.execute("SELECT 1 FROM row_places WHERE board_code=%s", (form.board_code,)).fetchone():
        raise DomainError(409, "Board is already placed on a display row")
    return conn.execute(
        """INSERT INTO hanging_trials (ref,board_code,hook_code,eccentricity_mm,bottom_gap_mm,operator)
           VALUES (%(ref)s,%(board_code)s,%(hook_code)s,%(eccentricity_mm)s,%(bottom_gap_mm)s,%(actor)s) RETURNING *""",
        {**form.model_dump(), "actor": actor},
    ).fetchone()
