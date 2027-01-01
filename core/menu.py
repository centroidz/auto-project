"""Terminal views shared by the interactive menu and direct commands."""
import os

from .dependencies import inspect_tools, show_checks
from .generator import generate, source_layers
from .utils import BASE, NAME

DEPLOY_LABELS = {"docker": "Docker deployment template", "render": "Render Blueprint",
                 "github_actions": "GitHub Actions"}


def list_templates(registry):
    for category, name in registry.categories.items():
        items = [item for item in registry.templates if item.category == category and item.enabled]
        if items:
            print(f"\n{name}")
        for item in items:
            aliases = f" (aliases: {', '.join(item.aliases)})" if item.aliases else ""
            print(f"  {item.id:20} {item.name}  v{item.version}{aliases}")


def information(item):
    print(f"\nTemplate: {item.name} ({item.id})")
    if not item.enabled:
        print("Coming Soon — disabled")
        return
    print(item.description)
    print(f"Version: {item.version}\nDatabase: {item.database}\nRuntime: {item.runtime}")
    if item.port:
        print(f"Port: {item.port}")
    print("Strategy:", item.strategy)
    if item.aliases:
        print("Aliases:", ", ".join(item.aliases))
    print("Source:", item.source, *(item.git[k] for k in ("ref", "commit") if k in item.git))
    features = item.features + [DEPLOY_LABELS[k] for k, enabled in item.deployment.items() if enabled]
    if features:
        print("Included features:")
        for feature in features:
            print("  -", feature)
    status = inspect_tools(item)
    show_checks(status)
    return status


def create(item, home, args, interactive=False):
    if not item.enabled:
        raise ValueError(f"{item.name} is disabled (Coming Soon)")
    status = information(item)
    missing = [key for key, (ok, _) in status.items() if not ok]
    if not status["git"][0]:
        raise ValueError(status["git"][1])
    if missing:
        print("Missing for local setup (files-only still works):", ", ".join(missing))
    if args.install and item.strategy == "custom":
        raise ValueError("Custom repositories use files-only mode. Review their setup manually.")
    if args.install and missing:
        raise ValueError("Resolve the missing tools or use --files-only")
    while True:
        prompt = "Project name [e.g. farm-api, :back, :main, 0 exit] > " if interactive else "Project name > "
        name = args.name if args.name is not None else input(prompt).strip()
        if interactive and name in (":back", ":main", "0"):
            return name
        dest = home / name
        if len(name) > 50 or not NAME.fullmatch(name):
            error = "Use 1–50 lowercase letters, digits and single internal hyphens. Start with a letter."
        elif os.path.lexists(dest):
            error = f"Destination already exists: {dest}"
        elif any(dest.is_relative_to(source) for source, _ in source_layers(item)):
            raise ValueError("Destination cannot be inside the template source")
        else:
            break
        if not interactive:
            raise ValueError(error)
        print(error)
    print("Destination:", dest)
    install = args.install
    if args.dry_run:
        print("Dry run. No files written. Local setup:", "yes" if install else "no")
        return
    if interactive:
        if not args.files_only and not install and not missing and item.strategy != "custom":
            install = input("Run local setup and dependency scripts? [y/N] ").strip().lower() in ("y", "yes")
        mode = "with local setup" if install else "files only"
        if input(f"Create {name} ({mode})? [Y/n] ").strip().lower() not in ("", "y", "yes"):
            print("Cancelled.")
            return
    generate(item, dest, install)


def choose(title, labels, *, main=False):
    print(f"\n{title}")
    for index, text in enumerate(labels, 1):
        print(f"[{index}] {text}")
    if not main:
        print("[B] Back   [M] Main Menu")
    print("[0] Exit")
    while True:
        value = input("Choice > ").strip().lower()
        if value in ("0", "q", "exit"):
            return "exit"
        if not main and value in ("b", "back", "m", "main"):
            return "back" if value.startswith("b") else "main"
        if value.isdecimal() and len(value) <= 6 and 1 <= int(value) <= len(labels):
            return int(value) - 1
        print("Choose a listed option.")


def system_tools(registry, home):
    labels = ["System dependency checker", "List available templates",
              "View template information", "View current configuration"]
    while True:
        choice = choose("System Tools", labels)
        if isinstance(choice, str):
            return choice
        if choice == 0:
            show_checks(inspect_tools())
        elif choice == 1:
            list_templates(registry)
        elif choice == 2:
            items = [item for item in registry.templates if item.enabled]
            index = choose("Template information", [f"{t.name} ({t.id})" for t in items])
            if index == "back":
                continue
            if isinstance(index, str):
                return index
            information(items[index])
        else:
            print(f"Installation: {BASE}\nProject home: {home}\nTemplates: {BASE / 'templates'}")
            print("Categories:", ", ".join(registry.categories.values()))
            print("Enabled templates:", sum(t.enabled for t in registry.templates))


def interactive_menu(registry, home, args):
    categories = list(registry.categories)
    while True:
        index = choose("AUTO-PROJECT   /   Main Menu", [*registry.categories.values(), "System Tools"], main=True)
        if index == "exit":
            return
        if index == len(categories):
            if system_tools(registry, home) == "exit":
                return
            continue
        category = categories[index]
        items = [t for t in registry.templates if t.category == category]
        labels = [t.name if t.enabled else f"{t.name} (Coming Soon)" for t in items]
        while True:
            selected = choose(registry.categories[category], labels)
            if selected == "exit":
                return
            if selected in ("back", "main"):
                break
            item = items[selected]
            if not item.enabled:
                print(f"{item.name} is disabled (Coming Soon).")
                continue
            action = create(item, home, args, interactive=True)
            if action == ":main":
                break
            if action != ":back":
                return
