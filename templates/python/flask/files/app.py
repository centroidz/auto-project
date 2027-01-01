from flask import Blueprint, Flask

api = Blueprint("api", __name__, url_prefix="/api/v1")


@api.get("/hello/<name>")
def hello(name):
    if not 1 <= len(name.strip()) <= 80:
        return {"error": "Use a name of 1 to 80 characters"}, 422
    return {"message": f"Hello, {name.strip()}!"}


def create_app():
    app = Flask(__name__)
    app.register_blueprint(api)

    @app.get("/")
    def index():
        return {"service": "__APP_NAME__", "example": "/api/v1/hello/world"}

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.errorhandler(404)
    def missing(error):
        return {"error": "Not found"}, 404

    return app
