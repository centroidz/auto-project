"""Only these reviewed strategies can run setup, and only on explicit opt-in."""
from dataclasses import dataclass
import os
import shutil
import sys

from .utils import run


@dataclass(frozen=True)
class Strategy:
    start: str
    port: int | None
    needs: tuple[str, ...]
    profile: str
    required: tuple[str, ...]
    client: bool = False


PHP = ("php", "extensions", "composer")
NPM = ("node", "npm")
VENV = ("python", "venv")
LARAVEL = "php artisan serve"
UVICORN = ".venv/bin/python -m uvicorn main:app"
TS = Strategy("npm start", 3000, NPM, "typescript", ("package.json", "tsconfig.json", "src/main.ts"))
VITE = Strategy("npm run dev", 5173, NPM, "react", ("package.json", "index.html"))
STRATEGIES = {
    "laravel": Strategy(LARAVEL, 8000, PHP + NPM, "laravel", ("artisan",)),
    "node": Strategy("npm start", 3000, NPM + ("node-sqlite",), "node", ("package.json", "server.mjs")),
    "python": Strategy(UVICORN, 8000, VENV + ("sqlite",), "python", ("requirements.txt", "main.py")),
    "react": VITE,
    "custom": Strategy("", None, (), "custom", ()),
    "basic-laravel": Strategy(LARAVEL, 8000, PHP, "laravel", ("artisan", "routes/web.php")),
    "laravel-api": Strategy(LARAVEL, 8000, PHP, "laravel", ("artisan", "routes/api.php")),
    "laravel-inertia": Strategy(LARAVEL, 8000, PHP + NPM, "laravel", ("artisan", "package.json")),
    "basic-node": Strategy("node server.mjs", 3000, ("node",), "basic-node", ("server.mjs",)),
    "express-typescript": TS,
    "nestjs": TS,
    "basic-python": Strategy("python3 main.py", 8000, ("python",), "basic-python", ("main.py",)),
    "flask": Strategy(".venv/bin/python -m flask --app app run", 5000, VENV, "flask", ("requirements.txt", "app.py")),
    "django-rest": Strategy(".venv/bin/python manage.py runserver --noreload", 8000,
                            VENV + ("sqlite",), "django-rest", ("requirements.txt", "manage.py")),
    "vue": VITE,
    "react-typescript": VITE,
    "nextjs": Strategy("npm start", 3000, NPM, "nextjs", ("package.json", "app/page.jsx")),
}
for key, base in (("react-express", "node"), ("react-fastapi", "python"), ("react-laravel", "laravel-api")):
    api = STRATEGIES[base]
    needs = tuple(dict.fromkeys(api.needs + NPM))
    STRATEGIES[key] = Strategy(api.start, api.port, needs, api.profile, api.required + ("client/package.json",), True)


def start_command(template):
    strategy = STRATEGIES[template.strategy]
    if template.port == strategy.port:
        return strategy.start
    if strategy.profile in ("node", "basic-node", "basic-python", "typescript", "nextjs"):
        return f"PORT={template.port} {strategy.start}"
    if strategy.profile == "react":
        return f"{strategy.start} -- --port {template.port}"
    if strategy.profile == "django-rest":
        return f"{strategy.start} 127.0.0.1:{template.port}"
    return f"{strategy.start} --port {template.port}"


def npm_install(folder):
    run(["npm", "ci" if (folder / "package-lock.json").exists() else "install"], folder)


def setup(folder, stack):
    strategy = STRATEGIES[stack]
    profile = strategy.profile
    if profile == "laravel":
        shutil.copyfile(folder / ".env.example", folder / ".env")
        (folder / ".env").chmod(0o600)
        (folder / "database/database.sqlite").touch()
        env = {k: v for k, v in os.environ.items() if not k.startswith(("DB_", "APP_"))}
        env.update(APP_ENV="local", DB_CONNECTION="sqlite",
                   DB_DATABASE=str(folder / "database/database.sqlite"))
        run(["composer", "install", "--no-interaction", "--prefer-dist"], folder, env=env)
        run(["php", "artisan", "key:generate"], folder, env=env)
        run(["php", "artisan", "migrate", "--no-interaction"], folder, env=env)
    if profile in ("react", "node", "typescript", "nextjs") or stack in ("laravel", "laravel-inertia"):
        npm_install(folder)
        if profile in ("laravel", "typescript", "nextjs"):
            run(["npm", "run", "build"], folder)
        if profile == "node":
            run(["npm", "test"], folder)
    if "venv" in strategy.needs:
        run([sys.executable, "-m", "venv", ".venv"], folder)
        requirements = "requirements-dev.txt" if (folder / "requirements-dev.txt").exists() else "requirements.txt"
        run([".venv/bin/python", "-m", "pip", "install", "-r", requirements], folder)
        if profile == "django-rest":
            run([".venv/bin/python", "manage.py", "migrate", "--noinput"], folder)
    if strategy.client:
        npm_install(folder / "client")
        run(["npm", "run", "build"], folder / "client")
