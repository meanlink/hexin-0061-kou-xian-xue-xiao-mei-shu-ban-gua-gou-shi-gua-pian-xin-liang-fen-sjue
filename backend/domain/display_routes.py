from fastapi import APIRouter, Depends

from core.access import allow
from core.db import transaction
from domain.placements import PlacementForm, place
from domain.rows import RowForm, approve, layout, new_row

router = APIRouter(prefix="/rows", tags=["Artwork row layout"])


@router.post("", status_code=201)
def prepare_row(form: RowForm, _user=Depends(allow("admin"))):
    with transaction() as conn:
        return new_row(conn, form)


@router.get("/{code}")
def row_layout(code: str, _user=Depends(allow())):
    with transaction() as conn:
        return layout(conn, code)


@router.post("/{code}/slots", status_code=201)
def place_board(code: str, form: PlacementForm, user=Depends(allow("operator"))):
    with transaction() as conn:
        return place(conn, code, form, user["username"])


@router.post("/{code}/publish")
def publish_row(code: str, user=Depends(allow("admin"))):
    with transaction() as conn:
        return approve(conn, code, user["username"])
