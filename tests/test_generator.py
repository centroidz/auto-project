import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

BASE = Path(__file__).resolve().parents[1]


class CliFixture(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="cli test ")
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.root = self.work / "generator"
        shutil.copytree(BASE, self.root, ignore=shutil.ignore_patterns(".git", "__pycache__", ".venv", "node_modules"))
        self.dest = self.work / "My Projects"
        self.env = dict(os.environ, HOME=str(self.work), AUTO_PROJECT_HOME=str(self.dest),
                        GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        self.cli = self.root / "auto-project"

    def call(self, *args, ok=True, stdin="", cwd=None):
        result = subprocess.run(args, cwd=cwd or self.work, env=self.env, text=True,
                                input=stdin, timeout=45, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(result.returncode == 0, ok, result.stdout)
        self.assertNotIn("Traceback", result.stdout)
        return result.stdout

    def git(self, path, *args):
        return self.call("git", "-C", path, *args).strip()

    def fixture(self, stack="custom", pin=None, symlink=False):
        repo = self.work / "original"
        repo.mkdir()
        self.git(repo, "init", "-b", "sample")
        (repo / "README.md").write_text("Sample starter\n")
        if stack == "laravel":
            (repo / "artisan").touch()
            (repo / ".github/workflows").mkdir(parents=True)
            (repo / ".github/workflows/old.yml").touch()
        if symlink:
            (repo / "out").symlink_to(self.work)
        self.git(repo, "add", ".")
        self.git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "commit", "-m", "fixture")
        cfg = {"test": {"repo": str(repo), "title": "Test", "ref": "sample",
                        "stack": stack, "commit": pin or self.git(repo, "rev-parse", "HEAD")}}
        (self.root / "templates.json").write_text(json.dumps(cfg))


class GeneratorTest(CliFixture):
    def test_installer_and_menu(self):
        installer = self.root / "install.sh"
        for _ in range(2):
            self.call("sh", installer)
        link = self.work / ".local/bin/auto-project"
        self.assertEqual(link.resolve(), self.cli)
        self.assertIn("system check", self.call(link, "--files-only", stdin="2\n2\napi\n\n"))
        self.assertTrue((self.dest / "api/app.mjs").exists())
        link.unlink()
        link.write_text("keep")
        self.call("sh", installer, ok=False)
        self.assertEqual(link.read_text(), "keep")

    def test_dry_run_and_cancel(self):
        self.call(self.cli, "laravel", "site", "--dry-run")
        self.call(self.cli, "--files-only", stdin="2\n2\napi\nn\n")
        self.assertFalse(self.dest.exists())

    def test_existing_directory_and_traversal(self):
        self.dest.mkdir()
        (self.dest / "existing").mkdir()
        (self.dest / "broken").symlink_to(self.dest / "absent")
        for name in ("existing", "broken", "../oops", "bad/name", "Bad Name", "a--b"):
            self.call(self.cli, "node", name, ok=False)
        self.assertFalse((self.work / "oops").exists())
        self.assertFalse(list((self.dest / "existing").iterdir()))

    def test_bundled(self):
        for kind, file in [("react", "src/main.jsx"), ("node", "app.mjs"), ("python", "main.py")]:
            self.call(self.cli, kind, "new-" + kind)
            app = self.dest / ("new-" + kind)
            self.assertIn(app.name, (app / file).read_text())
            self.assertIn("name: " + app.name, (app / "render.yaml").read_text())
            self.assertIn("/health", (app / ".github/workflows/ci.yml").read_text())
            self.assertTrue((app / "Dockerfile").exists())
            self.assertEqual(self.git(app, "branch", "--show-current"), "main")
            self.assertEqual(self.git(app, "remote"), "")
            self.assertEqual(self.git(app, "check-ignore", ".env"), ".env")

    def test_node_install_requires_sqlite(self):
        node = self.work / "node"
        node.write_text('#!/bin/sh\nif [ "$1" = --version ]; then echo v22.12.0; else exit 1; fi\n')
        node.chmod(0o755)
        self.env["PATH"] = str(self.work) + os.pathsep + self.env["PATH"]
        result = self.call(self.cli, "node", "demo", "--install", ok=False)
        self.assertIn("node-sqlite", result)
        self.assertFalse(self.dest.exists())
        self.call(self.cli, "node", "demo", "--files-only")
        self.assertTrue((self.dest / "demo/package-lock.json").exists())

    def test_api_starters(self):
        for stack, port in (("node", 3000), ("python", 8000)):
            name = "products-" + stack
            self.call(self.cli, stack, name, "--dry-run")
            app = self.dest / name
            self.assertFalse(app.exists())
            folder = "nodejs/express-api" if stack == "node" else "python/fastapi"
            source = self.root / "templates" / folder / "files"
            (source / "stale.sqlite").touch()
            report = self.call(self.cli, stack, name, "--files-only")
            self.assertFalse((app / "stale.sqlite").exists())
            self.assertFalse((app / "data").exists())
            url = f"http://127.0.0.1:{port}"
            self.assertIn(url + "/docs", report)
            for file in ("README.md", "api.http", "products.postman_collection.json"):
                content = (app / file).read_text()
                self.assertIn(url, content)
                self.assertNotIn("__APP_NAME__", content)
                self.assertNotIn("__API__", content)
                self.assertIn("/api/v1/products", content)
            collection = json.loads((app / "products.postman_collection.json").read_text())
            self.assertEqual({item["request"]["method"] for item in collection["item"]},
                             {"HEAD", "GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"})
            self.assertIn("DATABASE_PATH=", (app / ".env.example").read_text())
            self.assertTrue((app / "migrations/001_products.sql").is_file())
            self.assertIn("data:/app/data", (app / "compose.yaml").read_text())
            self.assertIn("/app/data", (app / "DEPLOY.md").read_text())
            self.assertIn("**/*.sqlite*", (app / ".dockerignore").read_text())
            for filename in ("data/products.sqlite", "test.db-wal"):
                self.assertEqual(self.git(app, "check-ignore", filename), filename)
            self.git(app, "add", ".")
            self.assertIn(".env.example", self.git(app, "ls-files").splitlines())
            self.assertEqual(self.git(app, "rev-list", "--all"), "")
            if stack == "node":
                self.assertEqual(json.loads((app / "package-lock.json").read_text())["name"], name)

    def test_local_guides(self):
        for kind, command, port in [("node", "npm start", 3000),
                                    ("python", ".venv/bin/python -m uvicorn main:app", 8000),
                                    ("react", "npm run dev", 5173)]:
            report = self.call(self.cli, kind, "sample-" + kind, "--files-only")
            app = self.dest / ("sample-" + kind)
            guide = (app / "README.md").read_text()
            for text in (report, guide):
                self.assertIn(command, text)
                self.assertIn(f"http://127.0.0.1:{port}", text)
                self.assertNotIn("docker compose", text)
                self.assertNotIn("__RUN__", text)
            self.assertIn("docker compose", (app / "DEPLOY.md").read_text())
            self.assertFalse((app / ".venv").exists())
            self.assertFalse((app / "node_modules").exists())

    def test_docker_is_never_probed(self):
        probe = self.work / "docker"
        probe.write_text('#!/bin/sh\ntouch "$HOME/docker-called"\nexit 1\n')
        probe.chmod(0o755)
        self.env["PATH"] = str(self.work) + os.pathsep + self.env["PATH"]
        self.assertNotIn("docker", self.call(self.cli, "doctor").lower())
        self.call(self.cli, "node", "demo")
        self.assertFalse((self.work / "docker-called").exists())

    def test_custom_branch_and_clean_history(self):
        self.fixture()
        self.call(self.cli, "test", "copy")
        app = self.dest / "copy"
        self.assertEqual((app / "README.md").read_text(), "Sample starter\n")
        self.assertEqual(self.git(app, "remote"), "")
        self.assertEqual(self.git(app, "rev-list", "--all"), "")
        self.assertFalse((app / "Dockerfile").exists())

    def test_wrong_pin_leaves_no_project(self):
        self.fixture(pin="a" * 40)
        self.call(self.cli, "test", "copy", ok=False)
        self.assertEqual(list(self.dest.iterdir()), [])

    def test_symlinks_are_rejected(self):
        self.fixture(symlink=True)
        self.call(self.cli, "test", "copy", ok=False)
        self.assertEqual(list(self.dest.iterdir()), [])

    def test_laravel_files(self):
        self.fixture(stack="laravel")
        self.call(self.cli, "test", "portal")
        app = self.dest / "portal"
        self.assertFalse((app / ".github/workflows/old.yml").exists())
        self.assertIn("/up", (app / ".github/workflows/ci.yml").read_text())
        env = app / ".env.production"
        self.assertFalse(env.exists())
        self.assertIn("APP_KEY=\n", (app / ".env.production.example").read_text())
        self.assertEqual((app / "README.upstream.md").read_text(), "Sample starter\n")
        self.assertIn("php artisan serve", (app / "README.md").read_text())
        self.assertIn("npm run build", (app / "README.md").read_text())
        self.assertIn("http://127.0.0.1:8000", (app / "README.md").read_text())
        self.assertIn("docker compose", (app / "DEPLOY.md").read_text())
        self.assertEqual(self.git(app, "check-ignore", ".env.production"), ".env.production")
        self.assertIn("APP_KEY", (app / "render.yaml").read_text())
        self.assertIn("env_file: .env.production", (app / "compose.yaml").read_text())
        self.git(app, "add", ".")
        self.assertNotIn(".env.production\n", self.git(app, "ls-files") + "\n")


if __name__ == "__main__":
    unittest.main()
