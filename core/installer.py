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


STRATEGIES = {
    "laravel": Strategy("php artisan serve", 8000, ("php", "extensions", "composer", "node", "npm")),
    "node": Strategy("npm start", 3000, ("node", "npm", "node-sqlite")),
    "python": Strategy(".venv/bin/python -m uvicorn main:app", 8000, ("venv", "sqlite")),
    "react": Strategy("npm run dev", 5173, ("node", "npm")),
    "custom": Strategy("", None, ()),
}


def start_command(template):
    strategy = STRATEGIES[template.strategy]
    if template.port == strategy.port:
        return strategy.start
    if template.strategy == "node":
        return f"PORT={template.port} {strategy.start}"
    if template.strategy == "react":
        return f"{strategy.start} -- --port {template.port}"
    return f"{strategy.start} --port {template.port}"


def setup(folder, stack):
    if stack == "laravel":
        shutil.copyfile(folder / ".env.example", folder / ".env")
        (folder / ".env").chmod(0o600)
        (folder / "database/database.sqlite").touch()
        # Keep the initial setup on local SQLite even if the shell exports DB_URL.
        env = {k: v for k, v in os.environ.items() if not k.startswith(("DB_", "APP_"))}
        env.update(APP_ENV="local", DB_CONNECTION="sqlite",
                   DB_DATABASE=str(folder / "database/database.sqlite"))
        run(["composer", "install", "--no-interaction", "--prefer-dist"], folder, env=env)
        run(["php", "artisan", "key:generate"], folder, env=env)
        run(["php", "artisan", "migrate", "--no-interaction"], folder, env=env)
    if stack in ("laravel", "react", "node"):
        run(["npm", "ci" if (folder / "package-lock.json").exists() else "install"], folder)
        if stack == "laravel":
            run(["npm", "run", "build"], folder)
    if stack == "python":
        run([sys.executable, "-m", "venv", ".venv"], folder)
        requirements = "requirements-dev.txt" if (folder / "requirements-dev.txt").exists() else "requirements.txt"
        run([".venv/bin/python", "-m", "pip", "install", "-r", requirements], folder)
    if stack == "node":
        run(["npm", "test"], folder)
