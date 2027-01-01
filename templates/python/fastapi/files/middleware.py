import logging
from time import perf_counter

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from starlette.exceptions import HTTPException
from starlette.requests import ClientDisconnect

from responses import ApiError

logger = logging.getLogger("uvicorn.error")


def failure(status, message, errors=None, headers=None):
    return JSONResponse({"success": False, "message": message, "errors": errors or {}},
                        status_code=status, headers=headers)


def register_errors(app: FastAPI):
    @app.exception_handler(ApiError)
    async def application_error(request, exc):
        return failure(exc.status, exc.message)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request, exc):
        errors = {}
        for issue in exc.errors():
            if issue["type"] == "json_invalid":
                return failure(400, "Malformed request")
            location = issue["loc"][1:]
            field = str(location[0]) if location else "request"
            errors.setdefault(field, []).append(issue["msg"])
        return failure(422, "Validation failed", errors)

    @app.exception_handler(HTTPException)
    async def http_error(request, exc):
        headers = exc.headers
        if exc.status_code == 405:
            methods = request.app.state.allowed.get(getattr(request.scope.get("route"), "path", None))
            if methods:
                headers = {"Allow": methods}
        return failure(exc.status_code, exc.detail, headers=headers)


class ApiCors(CORSMiddleware):
    def preflight_response(self, request_headers):
        response = super().preflight_response(request_headers)
        headers = {k: v for k, v in response.headers.items() if k.startswith("access-control-") or k == "vary"}
        if response.status_code != 200:
            return failure(400, "CORS preflight denied", headers=headers)
        return Response(status_code=204, headers=headers)


class RequestMiddleware:
    def __init__(self, app, limit):
        self.app = app
        self.limit = limit

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        start = perf_counter()
        status = None

        async def respond(message):
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
            if message["type"] == "http.response.body" and scope["method"] == "HEAD":
                message = {**message, "body": b""}
            await send(message)

        try:
            # Bound the stream before FastAPI parses JSON, including chunked requests.
            body = bytearray()
            async for chunk in Request(scope, receive).stream():
                if len(body) + len(chunk) > self.limit:
                    return await failure(413, "Request body too large")(scope, receive, respond)
                body.extend(chunk)

            async def replay():
                nonlocal body
                if body is None:
                    return await receive()
                data, body = bytes(body), None
                return {"type": "http.request", "body": data, "more_body": False}

            await self.app(scope, replay, respond)
        except ClientDisconnect:
            return
        except Exception:
            if status is not None:
                raise
            logger.exception("Request failed")
            await failure(500, "Internal server error")(scope, receive, respond)
        finally:
            logger.info("%s %r %s %.1fms", scope["method"], scope["path"], status,
                        (perf_counter() - start) * 1000)
