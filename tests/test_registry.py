import json
import os
import shutil

from test_generator import CliFixture


class RegistryTest(CliFixture):
    def setUp(self):
        super().setUp()
        self.templates = self.root / "templates"
        self.manifest = self.templates / "nodejs/express-api/template.json"

    def custom(self, category="frontend", **changes):
        spec = dict(id="team-site", name="Team site", category=category, enabled=True,
                    version="1.2.0", description="Team starter", aliases=["site"],
                    source={"type": "local", "path": "files"})
        spec.update(changes)
        folder = self.templates / category / "team-site"
        (folder / "files").mkdir(parents=True, exist_ok=True)
        (folder / "files/index.html").write_text("Welcome")
        (folder / "template.json").write_text(json.dumps(spec))
        return folder

    def test_discovery_and_new_category(self):
        categories = self.root / "config/categories.json"
        groups = json.loads(categories.read_text())
        groups.append({"id": "sites", "name": "Websites"})
        categories.write_text(json.dumps(groups))
        folder = self.custom(category="sites")
        (folder / "files/template.json").write_text("application data")
        (self.root / "templates.json").unlink()
        listing = self.call(self.cli, "list")
        self.assertIn("Websites", listing)
        self.assertIn("team-site", listing)
        self.assertIn("Version: 1.2.0", self.call(self.cli, "info", "site"))
        self.call(self.cli, "--files-only", stdin="6\n1\nnew-site\n\n")
        app = self.dest / "new-site"
        self.assertEqual((app / "index.html").read_text(), "Welcome")
        self.assertEqual((app / "template.json").read_text(), "application data")
        self.assertFalse((app / "files").exists())
        self.call(self.cli, "site", "another", "--install", ok=False)
        self.assertFalse((self.dest / "another").exists())

    def test_navigation_and_disabled_choices(self):
        for key in ("fullstack/react-express", "nodejs/nestjs"):
            manifest = self.templates / key / "template.json"
            data = json.loads(manifest.read_text())
            manifest.write_text(json.dumps({**data, "enabled": False}))
        report = self.call(self.cli, "--files-only", stdin="x\n5\n1\nb\n2\n2\n:back\nm\n3\n2\n:main\n4\n1\nsite\n\n")
        for text in ("Choose a listed option", "Coming Soon", "React + Express", "Express REST API",
                     "FastAPI REST API", "React + Vite", "system check"):
            self.assertIn(text, report)
        self.assertTrue((self.dest / "site/src/main.jsx").exists())
        self.assertEqual(len(list(self.dest.iterdir())), 1)
        self.assertNotIn("nestjs", self.call(self.cli, "list"))
        self.assertIn("Coming Soon", self.call(self.cli, "info", "nestjs"))
        self.assertIn("disabled", self.call(self.cli, "nestjs", "no", ok=False))
        self.assertFalse((self.dest / "no").exists())
        self.call(self.cli, stdin="0\n")
        self.call(self.cli, stdin="2\n0\n")

    def test_system_tools(self):
        report = self.call(self.cli, stdin="6\n1\n2\n3\nb\n3\n1\n4\nm\n0\n")
        for text in ("System Tools", "system check", "Version: 1.0.0", "express-api",
                     "fastapi", "Enabled templates: 19", str(self.dest)):
            self.assertIn(text, report)
        self.assertFalse(self.dest.exists())

    def test_configuration_precedence_and_link_outside_checkout(self):
        self.call("sh", self.root / "install.sh")
        link = self.work / ".local/bin/auto-project"
        settings = self.root / "config/settings.json"
        settings.write_text(json.dumps({"project_home": "~/default"}))
        self.assertIn(str(self.dest / "one"), self.call(link, "node", "one", "--dry-run"))
        del self.env["AUTO_PROJECT_HOME"]
        self.assertIn(str(self.work / "default/two"), self.call(link, "fastapi", "two", "--dry-run"))
        self.call(link, "react", "three", "--dir", "other")
        self.assertTrue((self.work / "other/three/src/main.jsx").exists())
        self.custom()
        self.assertIn("Team starter", self.call(link, "info", "team-site"))
        self.assertFalse(self.dest.exists())

    def test_info_and_aliases(self):
        for alias, canonical in [("node", "express-api"), ("python", "fastapi"),
                                 ("laravel", "laravel-blade"), ("react", "react-vite")]:
            self.assertEqual(self.call(self.cli, alias, "demo", "--dry-run"),
                             self.call(self.cli, canonical, "demo", "--dry-run"))
        for key in ("node", "express-api"):
            info = self.call(self.cli, "info", key)
            for text in ("Express REST API", "Database: SQLite", "Runtime: Node.js", "Port: 3000",
                         "Swagger", "GitHub Actions", "node-sqlite", "system check"):
                self.assertIn(text, info)
        self.call(self.cli, "info", ok=False)
        self.call(self.cli, "info", "missing", ok=False)
        self.assertFalse(self.dest.exists())

    def test_bad_manifests(self):
        original = json.loads(self.manifest.read_text())
        for override in (
            {"id": "list"}, {"aliases": ["info"]}, {"category": "laravel"}, {"version": "abc"},
            {"description": ""}, {"features": "oops"}, {"port": True}, {"position": -1},
            {"enabled": "yes"}, {"strategy": "unknown"}, {"requirements": {"docker": True}},
            {"requirements": {"npm": ">=1; echo bad"}}, {"deployment": {"render": 1}},
            {"source": {"type": "local", "path": "../files"}},
            {"source": {"type": "local", "path": str(self.work)}},
            {"source": {"type": "local", "path": "does-not-exist"}},
            {"source": {"type": "git", "url": "https://token@example.org/repo"}},
            {"source": {"type": "git", "url": "git@example.org:a", "commit": "abc"}},
            {"source": {"type": "shell", "command": "echo broken"}},
            {"install": ["touch", str(self.work / "unsafe")]},
        ):
            with self.subTest(override=override):
                self.manifest.write_text(json.dumps({**original, **override}))
                self.assertIn("template.json", self.call(self.cli, "list", ok=False))
        self.manifest.write_text('{"id":"a","id":"b"}')
        self.assertIn("Duplicate JSON key", self.call(self.cli, "list", ok=False))
        self.manifest.write_text("{")
        self.assertIn("template.json", self.call(self.cli, "list", ok=False))
        self.assertFalse((self.work / "unsafe").exists())
        self.assertFalse(self.dest.exists())

    def test_duplicate_ids_and_aliases_including_disabled(self):
        for update in (dict(id="express-api"), dict(aliases=["node"]), dict(id="nestjs", enabled=False),
                       dict(aliases=["site", "site"])):
            self.custom(**update)
            self.assertIn("Duplicate template", self.call(self.cli, "list", ok=False))

    def test_legacy_catalog_alongside_manifests(self):
        legacy = self.root / "templates.json"
        spec = {key: dict(title=key, stack=key, folder=key) for key in ("node", "python", "react")}
        spec["laravel"] = dict(title="Laravel", stack="laravel",
                               repo="https://github.com/laravel/laravel.git", ref="13.x")
        directory = self.templates / "old"
        directory.mkdir()
        (directory / "README.md").write_text("Legacy")
        spec["old"] = dict(title="Local legacy", stack="custom", folder="old", requires=["npm"])
        spec["my-python"] = dict(title="Original Python", stack="python", folder="python")
        spec["my-node"] = dict(title="Original Node", stack="node", folder="node")
        legacy.write_text(json.dumps(spec))
        listing = self.call(self.cli, "list")
        self.assertEqual(listing.count("express-api"), 1)
        self.assertIn("Local legacy", listing)
        self.call(self.cli, "my-python", "service")
        self.call(self.cli, "my-node", "api")
        self.assertTrue((self.dest / "service/main.py").is_file())
        self.assertTrue((self.dest / "api/app.mjs").is_file())
        self.assertFalse((self.dest / "service/fastapi").exists())
        self.call(self.cli, "old", "local")
        self.assertEqual((self.dest / "local/README.md").read_text(), "Legacy")
        self.assertEqual(json.loads(legacy.read_text()), spec)

    def test_own_git_manifest_and_pin(self):
        self.fixture()
        legacy = self.root / "templates.json"
        spec = json.loads(legacy.read_text())["test"]
        legacy.unlink()
        source = dict(type="git", url=spec["repo"], ref=spec["ref"], commit=spec["commit"])
        self.custom(source=source)
        self.call(self.cli, "team-site", "clone")
        app = self.dest / "clone"
        self.assertEqual((app / "README.md").read_text(), "Sample starter\n")
        self.assertEqual(self.git(app, "remote"), "")
        self.assertEqual(self.git(app, "rev-list", "--all"), "")
        self.custom(source={**source, "commit": "a" * 40})
        self.call(self.cli, "site", "failed", ok=False)
        self.assertFalse((self.dest / "failed").exists())

    def test_empty_and_linked_sources_rejected(self):
        source = self.custom() / "files"
        (source / "index.html").unlink()
        self.assertIn("Empty template", self.call(self.cli, "team-site", "test", ok=False))
        source.rmdir()
        source.symlink_to(self.work)
        self.assertIn("linked local source", self.call(self.cli, "list", ok=False))
        self.assertFalse((self.dest / "test").exists())

    def test_strategy_install_and_version_requirements(self):
        for name, script in {
            "node": 'if [ "$1" = --version ]; then echo v22.13.0; fi',
            "npm": 'if [ "$1" = --version ]; then echo 10.0.0; else echo "$1" >> "$HOME/calls"; fi'
        }.items():
            binary = self.work / name
            binary.write_text("#!/bin/sh\n" + script + "\n")
            binary.chmod(0o755)
        self.env["PATH"] = str(self.work) + os.pathsep + self.env["PATH"]
        data = json.loads(self.manifest.read_text())
        data["requirements"]["node"] = ">=24"
        self.manifest.write_text(json.dumps(data))
        self.assertIn(">=24", self.call(self.cli, "node", "api", "--install", ok=False))
        self.call(self.cli, "node", "copy", "--files-only")
        self.assertFalse((self.work / "calls").exists())
        data["requirements"]["node"] = ">=22.13.0"
        self.manifest.write_text(json.dumps(data))
        self.call(self.cli, "express-api", "api", "--install")
        self.assertEqual((self.work / "calls").read_text().splitlines(), ["ci", "test"])

    def test_managed_variant(self):
        original = self.templates / "frontend/react-vite"
        variant = self.templates / "frontend/another"
        shutil.copytree(original, variant)
        data = json.loads((variant / "template.json").read_text())
        data.update(id="another", aliases=[], name="Another UI", port=5199,
                    deployment=dict(docker=False, github_actions=False, render=False))
        (variant / "template.json").write_text(json.dumps(data))
        result = self.call(self.cli, "another", "starter")
        app = self.dest / "starter"
        self.assertIn("127.0.0.1:5199", result)
        self.assertIn("npm run dev -- --port 5199", result)
        self.assertIn("npm run dev -- --port 5199", (app / "README.md").read_text())
        self.assertIn("127.0.0.1:5199", (app / "README.md").read_text())
        self.assertNotIn("DEPLOY.md", (app / "README.md").read_text())
        self.assertFalse((app / "Dockerfile").exists())
        self.assertFalse((app / "render.yaml").exists())
        self.assertFalse((app / ".github").exists())
        self.assertIn("starter", (app / "src/main.jsx").read_text())

    def test_generated_files_match_aliases_and_sources(self):
        for category, key, alias in (("nodejs", "express-api", "node"),
                                     ("python", "fastapi", "python"),
                                     ("frontend", "react-vite", "react")):
            with self.subTest(key=key):
                source = self.templates / category / key / "files"
                for command in (key, alias):
                    self.call(self.cli, command, "demo", "--dir", self.dest / command, "--files-only")
                fresh = self.dest / key / "demo"
                old = self.dest / alias / "demo"

                def files(path):
                    return {p.relative_to(path): p.read_bytes() for p in path.rglob("*")
                            if p.is_file() and ".git" not in p.relative_to(path).parts}

                output = files(fresh)
                self.assertEqual(output, files(old))
                self.assertFalse((fresh / "template.json").exists())
                for path, data in files(source).items():
                    self.assertEqual(output[path], data.replace(b"__APP_NAME__", b"demo"), path)
                for path in ("README.md", "DEPLOY.md", "render.yaml", ".github/workflows/ci.yml"):
                    self.assertNotRegex((fresh / path).read_text(), r"__[A-Z_]+__")

    def test_invalid_configuration_files(self):
        categories = self.root / "config/categories.json"
        original = categories.read_text()
        groups = json.loads(original)
        categories.write_text(json.dumps(groups + [groups[0]]))
        self.assertIn("duplicate", self.call(self.cli, "list", ok=False))
        categories.write_text(original)
        (self.root / "config/settings.json").write_text('{"project_home": 5}')
        self.assertIn("project_home", self.call(self.cli, "fastapi", "demo", ok=False))
        self.assertFalse(self.dest.exists())

    def test_incomplete_managed_starter_leaves_no_project(self):
        self.custom(strategy="python")
        self.assertIn("requirements.txt", self.call(self.cli, "site", "broken", ok=False))
        self.assertEqual(list(self.dest.iterdir()), [])

    def test_project_prompt_retries_and_mixed_argument_order(self):
        (self.dest / "taken").mkdir(parents=True)
        report = self.call(self.cli, "--files-only", stdin="3\n2\n../invalid\ntaken\nready\n\n")
        self.assertIn("Destination already exists", report)
        self.assertTrue((self.dest / "ready/main.py").exists())
        result = self.call(self.cli, "node", "--files-only", "another", "--dry-run")
        self.assertIn("Dry run", result)
        self.assertFalse((self.dest / "another").exists())
