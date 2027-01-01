"""Discover template manifests and translate the old flat catalog in memory."""
from dataclasses import dataclass
from pathlib import Path
import re
from urllib.parse import urlsplit

from .configuration import categories, fields, identifier, label, read_json
from .dependencies import validate_requirements
from .installer import STRATEGIES
from .utils import BASE

ROOT = BASE / "templates"
RESERVED = {"list", "doctor", "info"}
DEPLOYMENT = ("docker", "render", "github_actions")
KEYS = {"id", "name", "category", "position", "enabled", "version", "description", "runtime",
        "database", "port", "aliases", "source", "strategy", "requirements", "features", "deployment"}


@dataclass(frozen=True)
class Template:
    id: str
    name: str
    category: str
    position: int
    enabled: bool
    version: str
    description: str
    runtime: str
    database: str
    port: int | None
    aliases: list[str]
    strategy: str
    requirements: dict
    features: list[str]
    deployment: dict
    manifest: Path
    local: Path | None
    git: dict

    @property
    def url(self):
        return f"http://127.0.0.1:{self.port}" if self.port else ""

    @property
    def source(self):
        return str(self.local) if self.local else self.git.get("url", "Coming Soon")


def string_list(spec, key):
    items = spec.get(key, [])
    if not isinstance(items, list):
        raise ValueError(f"{key} must be a list")
    return [label(value, key) for value in items]


def git_source(source):
    fields(source, {"type", "url", "ref", "commit"}, {"url"})
    url = label(source["url"], "source.url")
    if url.startswith(("https://", "ssh://")):
        parsed = urlsplit(url)
        if (not parsed.hostname or not parsed.path or parsed.password is not None
                or (parsed.scheme == "https" and parsed.username is not None)
                or parsed.query or parsed.fragment or any(c.isspace() for c in url)):
            raise ValueError("Use a Git repository URL without credentials or query parameters")
    elif not (Path(url).is_absolute() or re.fullmatch(r"git@[\w.-]+:[^\s]+", url)):
        raise ValueError("Use HTTPS, SSH or an absolute local repository path")
    if "ref" in source and label(source["ref"], "ref").startswith("-"):
        raise ValueError("Invalid Git ref")
    if "commit" in source and not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", label(source["commit"], "commit")):
        raise ValueError("Expected a full lowercase Git commit ID")
    return source


def local_source(parent, relative):
    relative = Path(label(relative, "source.path"))
    if relative.is_absolute() or not relative.parts or ".." in relative.parts:
        raise ValueError("Local source must be a subdirectory of the template")
    path = parent / relative
    if path.resolve() != path or not path.is_dir():
        raise ValueError(f"Missing or linked local source: {path}")
    return path


def parse_template(data, path, groups, *, legacy=False):
    fields(data, KEYS, {"id", "name", "category", "enabled"})
    key = identifier(data["id"])
    category = identifier(data["category"])
    if category not in groups or (not legacy and path.parent.parent.name != category):
        raise ValueError(f"Unknown or mismatched category {category!r}")
    enabled = data["enabled"]
    if type(enabled) is not bool:
        raise ValueError("enabled must be true or false")
    if enabled:
        fields(data, KEYS, {"version", "description", "source"})
    name = label(data["name"], "name")
    version = label(data.get("version", "0.0.0"), "version")
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError("Use a numeric version such as 1.0.0")
    strategy = label(data.get("strategy", "custom"), "strategy")
    if strategy not in STRATEGIES:
        raise ValueError(f"Unknown installation strategy {strategy!r}")
    recipe = STRATEGIES[strategy]
    position = data.get("position", 1000)
    if type(position) is not int or position < 1:
        raise ValueError("position must be a positive integer")
    port = data.get("port", recipe.port)
    if "port" in data and (type(port) is not int or not 1 <= port <= 65535):
        raise ValueError("port must be an integer between 1 and 65535")
    requirements = data.get("requirements", {})
    validate_requirements(requirements)
    requirements = {**dict.fromkeys(recipe.needs, True), **requirements}
    deployment = data.get("deployment", {})
    fields(deployment, DEPLOYMENT)
    if any(type(value) is not bool for value in deployment.values()):
        raise ValueError("Deployment flags must be booleans")
    deployment = {**dict.fromkeys(DEPLOYMENT, strategy != "custom"), **deployment}
    if not deployment["docker"] and (deployment["render"] or deployment["github_actions"]):
        raise ValueError("The Render and GitHub Actions recipes require the Dockerfile")
    aliases = [identifier(alias) for alias in string_list(data, "aliases")]
    local, git = None, {}
    if "source" in data:
        source = data["source"]
        fields(source, {"type", "path", "url", "ref", "commit"}, {"type"})
        if source["type"] == "local":
            fields(source, {"type", "path"}, {"path"})
            local = local_source(ROOT if legacy else path.parent, source["path"])
        elif source["type"] == "git":
            git = git_source(source)
        else:
            raise ValueError("source.type must be local or git")
    return Template(
        id=key, name=name, category=category, position=position, enabled=enabled,
        version=version, description=label(data.get("description", name), "description"),
        runtime=label(data.get("runtime", "Unspecified"), "runtime"),
        database=label(data.get("database", "None specified"), "database"),
        port=port, aliases=aliases, strategy=strategy, requirements=requirements,
        features=string_list(data, "features"), deployment=deployment, manifest=path,
        local=local, git=git,
    )


class Registry:
    def __init__(self):
        self.categories = categories()
        self.templates = []
        self.names = {}
        # Scan only manifest boundaries. Never walk dependencies or a project's own files.
        for path in sorted(ROOT.glob("*/*/template.json")):
            if path.resolve() != path:
                raise ValueError(f"Linked template manifest: {path}")
            data = read_json(path)
            try:
                self.register(parse_template(data, path, self.categories))
            except ValueError as exc:
                raise ValueError(f"{path}: {exc}") from exc
        legacy = BASE / "templates.json"
        if legacy.exists():
            self.load_legacy(legacy)
        self.templates.sort(key=lambda item: (item.position, item.id))

    def register(self, template):
        for key in (template.id, *template.aliases):
            if key in RESERVED:
                raise ValueError(f"Reserved template ID or alias {key!r}")
            if key in self.names:
                raise ValueError(f"Duplicate template ID or alias {key!r} from {self.names[key].manifest}")
            self.names[key] = template
        self.templates.append(template)

    def find(self, key):
        if key not in self.names:
            raise ValueError(f"Unknown template {key!r}. Run auto-project list.")
        return self.names[key]

    def load_legacy(self, path):
        entries = read_json(path)
        if not isinstance(entries, dict):
            raise ValueError(f"{path}: expected an object")
        for key, old in entries.items():
            try:
                fields(old, {"title", "stack", "requires", "folder", "repo", "ref", "commit"},
                       {"title", "stack"})
                stack = label(old["stack"], "stack")
                if ("folder" in old) == ("repo" in old):
                    raise ValueError("Specify exactly one of folder and repo")
                if "folder" in old:
                    folder = identifier(old["folder"])
                    # Legacy variants can point at a bundled folder that moved.
                    bundled = self.names.get(folder)
                    if folder in {"node", "python", "react"} and bundled and bundled.local:
                        folder = str(bundled.local.relative_to(ROOT))
                    source = {"type": "local", "path": folder}
                else:
                    source = {"type": "git", "url": old["repo"]}
                    source.update({k: old[k] for k in ("ref", "commit") if k in old})
                # An unchanged pre-migration catalog can be restored alongside the new one.
                current = self.names.get(key)
                if (current and key in current.aliases and key == stack and not old.get("requires")
                        and (source == current.git or (current.local and old.get("folder") == key))):
                    continue
                data = dict(id=key, name=old["title"], category="legacy", enabled=True,
                            strategy=stack, source=source, description=old["title"], version="1.0.0",
                            requirements=dict.fromkeys(string_list(old, "requires"), True))
                self.categories.setdefault("legacy", "Legacy templates")
                self.register(parse_template(data, path, self.categories, legacy=True))
            except ValueError as exc:
                raise ValueError(f"{path} ({key}): {exc}") from exc
