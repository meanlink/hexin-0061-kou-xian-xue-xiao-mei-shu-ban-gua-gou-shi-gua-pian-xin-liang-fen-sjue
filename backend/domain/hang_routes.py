from fastapi import APIRouter, Depends

from core.access import allow
from core.db import transaction
from core.jobs import enqueue
from domain.assessments import result
from domain.examples import ExampleForm, record, reference
from domain.hangs import HangForm, hang, measure
from domain.hardware import BoardForm, HookForm, add_board, add_hook, board, hook

router = APIRouter(tags=["Art boards and hang measurements"])


@router.get("/boards/{code}")
def board_details(code: str, _user=Depends(allow())):
    with transaction() as conn:
        return board(conn, code)


@router.post("/boards", status_code=201)
def register_board(form: BoardForm, _user=Depends(allow("admin"))):
    with transaction() as conn:
        return add_board(conn, form)


@router.get("/hooks/{code}")
def hook_details(code: str, _user=Depends(allow())):
    with transaction() as conn:
        return hook(conn, code)


@router.post("/hooks", status_code=201)
def register_hook(form: HookForm, _user=Depends(allow("admin"))):
    with transaction() as conn:
        return add_hook(conn, form)


@router.get("/reference-hangs")
def reference_hangs(_user=Depends(allow())):
    with transaction() as conn:
        return reference(conn)


@router.post("/reference-hangs", status_code=201)
def add_example(form: ExampleForm, _user=Depends(allow("admin"))):
    with transaction() as conn:
        return record(conn, form)


@router.get("/hangs/{ref}")
def trial_details(ref: str, _user=Depends(allow())):
    with transaction() as conn:
        return hang(conn, ref)


@router.post("/hangs", status_code=201)
def try_hang(form: HangForm, user=Depends(allow("operator"))):
    with transaction() as conn:
        return measure(conn, form, user["username"])


@router.post("/hangs/{ref}/assess", status_code=202)
def queue_assessment(ref: str, _user=Depends(allow("operator"))):
    with transaction() as conn:
        hang(conn, ref)
        return enqueue(conn, "classify_board_eccentricity", {"ref": ref})


@router.get("/hangs/{ref}/assess")
def assessment(ref: str, _user=Depends(allow())):
    with transaction() as conn:
        return result(conn, ref)
