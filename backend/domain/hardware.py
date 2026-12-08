from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from core.errors import DomainError


class BoardForm(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    code: str = Field(pattern=r"^[A-Z][A-Z0-9-]{2,23}$")
    work_title: str = Field(min_length=3, max_length=80)
    curvature_mm: Decimal = Field(ge=0, le=15, decimal_places=3)


class HookForm(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    code: str = Field(pattern=r"^[A-Z][A-Z0-9-]{2,23}$")
    span_mm: Decimal = Field(ge=10, le=150, decimal_places=2)


def board(conn, code, lock=False):
    statement = "SELECT * FROM art_boards WHERE code=%s"
    row = conn.execute(statement + (" FOR UPDATE" if lock else ""), (code,)).fetchone()
    if row is None:
        raise DomainError(404, "Display art board not found")
    return row


def hook(conn, code):
    row = conn.execute("SELECT * FROM hook_patterns WHERE code=%s", (code,)).fetchone()
    if row is None:
        raise DomainError(404, "Hook drilling pattern not found")
    return row


def add_board(conn, form):
    return conn.execute(
        """INSERT INTO art_boards (code,work_title,curvature_mm)
           VALUES (%(code)s,%(work_title)s,%(curvature_mm)s) RETURNING *""", form.model_dump(),
    ).fetchone()


def add_hook(conn, form):
    return conn.execute(
        "INSERT INTO hook_patterns (code,span_mm) VALUES (%(code)s,%(span_mm)s) RETURNING *",
        form.model_dump(),
    ).fetchone()
