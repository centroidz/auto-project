from products.schemas import example
from responses import Failure

timestamp = "2026-01-01T00:00:00.000Z"
item = dict(id=1, **example, created_at=timestamp, updated_at=timestamp)
messages = {
    400: "Malformed request", 404: "Product not found", 405: "Method Not Allowed",
    409: "Product name already exists", 413: "Request body too large",
    422: "Validation failed", 500: "Internal server error",
}


def sample(value):
    return {"content": {"application/json": {"example": value}}}


def errors(*codes):
    responses = {}
    for code in (405, 413, 500, *codes):
        details = {"request": ["Invalid value"]} if code == 422 else {}
        body = Failure(message=messages[code], errors=details)
        responses[code] = {"model": Failure, "description": messages[code], **sample(body.model_dump())}
    return responses


def success(message, *codes, status=200, collection=False):
    body = dict(success=True, message=message, data=item)
    if collection:
        body.update(data=[item], pagination=dict(page=1, limit=20, total=1, pages=1))
    return {status: sample(body), **errors(422, *codes)}


def head(*codes):
    return {code: {"description": messages[code]} for code in (405, 413, 500, *codes)}


options = {204: {"description": "Supported methods", "headers": {"Allow": {"schema": {"type": "string"}}}}}
