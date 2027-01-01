from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

import documentation as docs
from config import Settings
from database import migrate
from middleware import ApiCors, RequestMiddleware, register_errors
from products import routes
from products.repository import ProductRepository
from products.service import ProductService

TITLE = "__APP_NAME__"


def index():
    return {"service": TITLE, "docs": "/docs"}


def health():
    return {"status": "ok"}


def create_app(settings: Settings | None = None):
    settings = settings or Settings()

    @asynccontextmanager
    async def lifespan(app):
        migrate(settings.database)
        app.state.products = ProductService(ProductRepository(settings.database))
        yield  # Each repository operation closes its own connection.

    app = FastAPI(title=TITLE, version="1.0.0", lifespan=lifespan)
    app.add_middleware(RequestMiddleware, limit=settings.body_limit)
    app.add_middleware(ApiCors, allow_origins=list(settings.origins),
                       allow_methods=["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
                       allow_headers=["Content-Type"])
    register_errors(app)
    app.get("/", responses={200: docs.sample(index()), **docs.errors()})(index)
    app.get("/health", responses={200: docs.sample(health()), **docs.errors()})(health)
    app.include_router(routes.router)
    client = Path(__file__).parent / "public/app"
    if (client / "index.html").is_file():
        app.mount("/app", StaticFiles(directory=client, html=True), name="client")
    app.state.allowed = {
        routes.prefix: routes.collection_methods,
        routes.prefix + "/{id}": routes.item_methods,
        "/": "GET", "/health": "GET",
    }
    return app


app = create_app()
