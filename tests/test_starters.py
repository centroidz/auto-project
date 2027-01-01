from test_generator import CliFixture


STARTERS = {
    "basic-laravel": ("php artisan serve", "resources/views/welcome.blade.php"),
    "laravel-api": ("php artisan serve", "app/Http/Controllers/ProductController.php"),
    "laravel-inertia": ("php artisan serve", "resources/js/app.jsx"),
    "basic-node": ("node server.mjs", "app.mjs"),
    "express-typescript": ("npm start", "src/app.ts"),
    "nestjs": ("npm start", "src/app.controller.ts"),
    "basic-python": ("python3 main.py", "main.py"),
    "django-rest": (".venv/bin/python manage.py runserver --noreload", "products/migrations/0001_initial.py"),
    "flask": (".venv/bin/python -m flask --app app run", "app.py"),
    "react-typescript": ("npm run dev", "src/main.tsx"),
    "nextjs": ("npm start", "app/page.jsx"),
    "vue": ("npm run dev", "src/App.vue"),
    "react-express": ("npm start", "products/routes.mjs"),
    "react-fastapi": (".venv/bin/python -m uvicorn main:app", "products/routes.py"),
    "react-laravel": ("php artisan serve", "routes/api.php"),
}


class StarterTest(CliFixture):
    def test_new_starters(self):
        listing = self.call(self.cli, "list")
        for key, (start, entry) in STARTERS.items():
            with self.subTest(template=key):
                self.assertIn(key, listing)
                name = "sample-" + key
                report = self.call(self.cli, key, name, "--files-only")
                app = self.dest / name
                self.assertTrue((app / entry).is_file())
                self.assertIn(start, report)
                self.assertIn(start, (app / "README.md").read_text())
                self.assertEqual(self.git(app, "branch", "--show-current"), "main")
                self.assertEqual(self.git(app, "remote"), "")
                for excluded in ("template.json", ".env", ".venv", "node_modules", "vendor"):
                    self.assertFalse((app / excluded).exists())
                for file in ("README.md", "DEPLOY.md", "Dockerfile", "render.yaml", "compose.yaml",
                             ".github/workflows/ci.yml"):
                    self.assertNotRegex((app / file).read_text(), r"__[A-Z_]+__")
                health = "/up" if "laravel" in key else "/health"
                self.assertIn(health, (app / "render.yaml").read_text())
                self.assertIn(health, (app / ".github/workflows/ci.yml").read_text())
                if "laravel" in key:
                    self.assertTrue((app / "bootstrap/app.php").exists())
                    self.assertIn("APP_NAME=" + name, (app / ".env.example").read_text())
                    self.assertIn("APP_KEY=\n", (app / ".env.example").read_text())
                    self.assertEqual(self.git(app, "check-ignore", "vendor/autoload.php"), "vendor/autoload.php")
                if key in ("react-express", "react-fastapi", "react-laravel"):
                    self.assertTrue((app / "client/src/main.jsx").exists())
                    self.assertIn("/app/", (app / "README.md").read_text())
                    self.assertIn("FROM node:24-bookworm-slim AS client", (app / "Dockerfile").read_text())
                    self.assertIn("client/node_modules", (app / ".dockerignore").read_text())
                    self.assertIn(name, (app / "client/index.html").read_text())
                    self.assertIn("http://127.0.0.1:", (app / "client/backend.js").read_text())

    def test_conflicting_layers_rejected_before_writing_project(self):
        conflict = self.root / "templates/fullstack/react-fastapi/files/main.py"
        conflict.write_text("conflicting application")
        report = self.call(self.cli, "react-fastapi", "invalid", ok=False)
        self.assertIn("conflicting template file", report)
        self.assertFalse((self.dest / "invalid").exists())

    def test_cannot_generate_into_a_shared_source(self):
        for folder in ("shared/starters/client", "shared/starters/laravel", "templates/laravel/laravel-api/files"):
            with self.subTest(directory=folder):
                parent = self.root / folder
                output = self.call(self.cli, "react-laravel", "nested", "--dir", parent, "--dry-run", ok=False)
                self.assertIn("inside the template source", output)
                self.assertFalse((parent / "nested").exists())
