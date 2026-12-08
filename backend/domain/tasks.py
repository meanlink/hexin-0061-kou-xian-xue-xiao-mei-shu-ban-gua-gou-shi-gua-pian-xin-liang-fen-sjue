from fastapi.encoders import jsonable_encoder

from core.errors import DomainError
from domain.assessments import assess


def run(conn, kind, payload):
    if kind != "classify_board_eccentricity":
        raise DomainError(400, "Worker action is unavailable")
    return jsonable_encoder(assess(conn, payload["ref"]))
