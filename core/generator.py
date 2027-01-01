"""Stage a reviewed template, render managed assets and create a fresh Git repository."""
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile

from .installer import STRATEGIES, setup, start_command
from .utils import BASE, output, run, write_new

SHARED = BASE / "shared"
DOCS = SHARED / "documentation"
DEPLOY = SHARED / "deployment"


# Local layers are fixed by reviewed strategies. Manifests cannot name arbitrary paths.
API_SOURCES = {
    "react-express": BASE / "templates/nodejs/express-api/files",
    "react-fastapi": BASE / "templates/python/fastapi/files",
    "react-laravel": BASE / "templates/laravel/laravel-api/files",
}


def source_layers(template):
    """Yield each local source with its destination relative to the project."""
    if not template.local:
        return
    recipe = STRATEGIES[template.strategy]
    if recipe.profile == "laravel" and template.strategy != "laravel":
        yield SHARED / "starters/laravel", "."
    if recipe.client:
        yield API_SOURCES[template.strategy], "."
        yield SHARED / "starters/client", "client"
    yield template.local, "."


def validate_snapshot(folder):
    for path in folder.rglob("*"):
        if (path.is_symlink() or path.name in (".git", ".gitmodules", ".env")
                or (path.name.startswith(".env.") and not path.name.endswith(".example")
                    and path.name not in (".env.testing", ".env.sample"))):
            raise ValueError(f"Unsupported link, Git metadata or environment file: {path.relative_to(folder)}")

    if not any(path.is_file() for path in folder.rglob("*")):
        raise ValueError("Empty template source")


def copy_source(source, target, ignored):
    if source.resolve() != source or not source.is_dir():
        raise ValueError(f"Missing or linked source: {source}")

    def check_collisions(src, names):
        skipped = ignored(src, names)
        for name in set(names) - set(skipped):
            entry = Path(src) / name
            dest = target / entry.relative_to(source)
            if entry.is_symlink() or (dest.exists() and not (dest.is_dir() and entry.is_dir())):
                raise ValueError(f"Unsupported link or conflicting template file: {entry}")
        return skipped

    shutil.copytree(source, target, dirs_exist_ok=True, ignore=check_collisions, symlinks=True)


def snapshot(template, folder):
    if template.git:
        spec = template.git
        args = ["git", "-c", "core.hooksPath=/dev/null", "clone", "--depth=1", "--no-local"]
        if spec.get("ref"):
            args += ["--branch", spec["ref"]]
        run(args + ["--", spec["url"], str(folder)], folder.parent)
        revision = output(["git", "rev-parse", "HEAD"], folder)
        if spec.get("commit") and revision != spec["commit"]:
            raise ValueError("Template revision differs from the pinned commit")
        shutil.rmtree(folder / ".git")
        print("  Source commit", revision)
    else:
        patterns = [".git", "node_modules", "__pycache__", ".venv", "dist", ".env", ".env.production"]
        if template.strategy != "custom":
            patterns.extend([".next", "*.sqlite*", "*.db", "*.db-*"])
        ignored = shutil.ignore_patterns(*patterns)
        for source, subdir in source_layers(template):
            copy_source(source, folder / subdir, ignored)
    validate_snapshot(folder)


def render_image(content, template):
    recipe = STRATEGIES[template.strategy]
    if recipe.profile == "laravel":
        assets = template.strategy in ("laravel", "laravel-inertia")
        stage = (DEPLOY / "laravel-assets.txt").read_text().rstrip() if assets else ""
        copy = "COPY --from=assets /app/public/build/ ./public/build/" if assets else ""
        content = content.replace("__ASSETS__", stage).replace("__COPY_ASSETS__", copy)
    if recipe.client:
        stage = (DEPLOY / "client-build.txt").read_text()
        before, separator, command = content.rpartition("CMD ")
        if not separator:
            raise ValueError("Full-stack deployment requires a backend startup command")
        content = stage + "\n" + before + "COPY --from=client /app/public/app/ ./public/app/\n" + separator + command
    return content


def deployment(folder, name, template):
    recipe = STRATEGIES[template.strategy]
    stack = recipe.profile
    backend = stack in ("node", "python")
    flags = template.deployment
    if not flags["docker"]:
        return
    for file in (DEPLOY / stack).iterdir():
        if file.is_file():
            text = file.read_text()
            if file.name == "Dockerfile":
                text = render_image(text, template)
            write_new(folder / file.name, text)
    health = "/up" if stack == "laravel" else "/health"
    assets = [(DEPLOY / "compose.yaml", "compose.yaml"), (DEPLOY / "dockerignore", ".dockerignore"),
              (DEPLOY / "DEPLOY.md", "DEPLOY.md")]
    if flags["github_actions"]:
        assets.append((SHARED / "workflows/ci.yml", ".github/workflows/ci.yml"))
    if flags["render"]:
        assets.append((DEPLOY / "render.yaml", "render.yaml"))
    for path, dest in assets:
        source = path.name
        content = path.read_text().replace("__APP_NAME__", name).replace("__HEALTH__", health)
        if source == "render.yaml" and not flags["github_actions"]:
            content = content.replace("checksPass", "off")
        if source == "DEPLOY.md" and not all(flags.values()):
            content = content.partition("## GitHub and Render")[0]
        if stack == "laravel":
            if source == "render.yaml":
                content += "      - key: APP_KEY\n        sync: false\n      - key: APP_URL\n        sync: false\n"
            elif source == "compose.yaml":
                content += "    env_file: .env.production\n    volumes:\n      - data:/var/www/html/database/data\nvolumes:\n  data:\n"
            elif source == "ci.yml":
                content = content.replace("docker run -d", 'docker run -d -e APP_KEY="base64:$(openssl rand -base64 32)"')
            elif source == "DEPLOY.md":
                content += (DEPLOY / "laravel-notes.md").read_text()
        if recipe.client and source == "dockerignore":
            content += "client/node_modules\npublic/app\n"
        if stack == "nextjs" and source == "dockerignore":
            content += ".next\n"
        if backend or stack == "django-rest":
            if source == "compose.yaml":
                content += "    volumes:\n      - data:/app/data\nvolumes:\n  data:\n"
            elif source == "DEPLOY.md":
                notes = "api-notes.md" if backend else "django-notes.md"
                content += (DEPLOY / notes).read_text()
            elif source == "dockerignore":
                content += "**/*.sqlite*\n**/*.db\n**/*.db-*\n"
        write_new(folder / dest, content)
    if stack == "laravel":
        write_new(folder / ".env.production.example", "APP_KEY=\nAPP_URL=https://your-domain.example\n")


def configure(folder, name, template):
    recipe = STRATEGIES[template.strategy]
    stack = recipe.profile
    if stack == "custom":
        return
    for filename in recipe.required:
        if not (folder / filename).is_file():
            raise ValueError(f"The {stack} strategy needs {filename} at the source root")
    if stack == "laravel":
        # Discard upstream repository automation before starting a new project.
        if (folder / ".github").exists():
            shutil.rmtree(folder / ".github")
    for path in folder.rglob("*"):
        if path.is_file() and (path.suffix in (".json", ".html", ".mjs", ".py", ".jsx", ".js", ".ts",
                                              ".tsx", ".vue", ".php") or path.name == ".env.example"):
            raw = path.read_bytes()
            if b"__APP_NAME__" in raw or b"__URL__" in raw:
                path.write_bytes(raw.replace(b"__APP_NAME__", name.encode()).replace(b"__URL__", template.url.encode()))
    backend = stack in ("node", "python")
    if backend:
        for file in (DOCS / "api").iterdir():
            content = file.read_text().replace("__APP_NAME__", name).replace("__URL__", template.url)
            write_new(folder / file.name, content)
    deployment(folder, name, template)
    with (folder / ".gitignore").open("a") as f:
        f.write("\n" + (DEPLOY / "gitignore").read_text())
        if recipe.client:
            f.write("public/app/\n")
        if stack == "nextjs":
            f.write(".next/\n")
        if backend or stack == "django-rest":
            f.write("*.sqlite*\n*.db\n*.db-*\n")
    readme = folder / "README.md"
    source_doc = ""
    if readme.exists():
        write_new(folder / "README.upstream.md", readme.read_text())
        readme.unlink()
        source_doc = "\nSee the [original template README](README.upstream.md) for background.\n"
    guide = (DOCS / "README.md").read_text()
    if not template.deployment["docker"]:
        guide = guide.partition("## Deployment")[0].rstrip() + "\n"
    guide_key = template.strategy
    if recipe.client:
        guide_key = "laravel-api" if stack == "laravel" else stack
    steps = (DOCS / f"{guide_key}.md").read_text().strip()
    if recipe.client:
        client = (DOCS / "client.md").read_text().strip()
        steps = steps.replace("### Start the server", client + "\n\n### Start the server")
    guide = guide.replace("__STEPS__", steps)
    guide = guide.replace("__PORT__", str(template.port))
    if backend:
        guide = guide.replace("__API__", (DOCS / "products.md").read_text().strip())
    guide = guide.replace("__APP_NAME__", name).replace("__RUN__", start_command(template))
    write_new(readme, guide.replace("__URL__", template.url) + source_doc)


def generate(template, dest, install):
    dest.parent.mkdir(parents=True, exist_ok=True)
    stack = template.strategy
    with tempfile.TemporaryDirectory(prefix=".auto-project-", dir=dest.parent) as tmp:
        stage = Path(tmp) / "app"
        snapshot(template, stage)
        configure(stage, dest.name, template)
        run(["git", "init", "-q", "-b", "main"], stage)
        # Reserve exclusively, including against a concurrent creator.
        dest.mkdir()
        try:
            stage.rename(dest)
        except OSError:
            dest.rmdir()
            raise
    print(f"\nCreated {dest}\n  cd {shlex.quote(str(dest))}", flush=True)
    if stack == "custom":
        print("Review the template README and workflows before installing or pushing.")
        return
    if install:
        try:
            setup(dest, stack)
        except (OSError, subprocess.SubprocessError, KeyboardInterrupt):
            print("Setup interrupted. Your files remain in", dest, "\nSee README.md to continue.", file=sys.stderr)
            raise
    else:
        print("First follow the one-time setup in README.md.")
    print("Start locally:", start_command(template))
    print("Open:", template.url)
    if STRATEGIES[stack].client:
        print("React app:", template.url + "/app/")
    if STRATEGIES[stack].profile in ("node", "python"):
        print("API docs:", template.url + "/docs")
    print("Local instructions: README.md")
