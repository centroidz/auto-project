# auto-project

[auto-project](https://github.com/centroidz/auto-project) is a terminal menu and CLI for creating projects on Linux Mint, Ubuntu and WSL. Choose from [19 starters](#included-starters) or register your own. Each generated project gets an independent Git repository with no remote.

## Install from GitHub

The CLI requires Git 2.28+ and Python 3.10+ and uses only the Python standard library. On recent Linux Mint or Ubuntu releases, install the prerequisites if needed.

~~~sh
sudo apt update
sudo apt install git python3 python3-venv
~~~

Clone the public repository and run the installer as your normal user.

~~~sh
git clone https://github.com/centroidz/auto-project.git "$HOME/auto-project"
cd "$HOME/auto-project"
sh install.sh
export PATH="$HOME/.local/bin:$PATH"
auto-project list
~~~

The installer links `~/.local/bin/auto-project` to the script in your checkout. Keep the checkout in place. If the command disappears in a new terminal, add the export line to `~/.bashrc` or `~/.zshrc`. To uninstall, remove the symlink.

### Download a ZIP instead

[Download the main branch ZIP](https://github.com/centroidz/auto-project/archive/refs/heads/main.zip) and extract the entire `auto-project-main` directory to a permanent location. Open a terminal there and run the commands above starting with `sh install.sh`. Git is still required to initialize generated projects.

## Create a project

Run `auto-project doctor` to check your tools, then run `auto-project` to open the menu.

The menu checks versions, shows templates, asks for a name and confirms the destination. Missing runtimes only block local setup for the chosen stack. The CLI skips Docker entirely. Keep the Docker configuration for your hosting environment.

The default project folder is ~/Projects. Pick a different parent with --dir or set AUTO_PROJECT_HOME in your shell profile. Names must start with a lowercase letter and can contain lowercase letters, digits and single internal hyphens up to 50 characters.

~~~sh
auto-project list
auto-project node farm-api --dry-run
auto-project node farm-api --install
auto-project python crop-service --install
auto-project react dashboard --dir "$HOME/Code" --install
auto-project laravel farm-portal --files-only
~~~

Direct commands default to files only. The --install option runs dependency scripts in the new directory. Use it only on trusted templates. A failed download during staging leaves no application directory. A failed installation after generation keeps the project and prints its location. Follow README.md there to resume at the failed step. Existing directories are never reused.

## Included starters

All **19 starters** are enabled. Use the ID column with **auto-project ID project-name --install**. Run the start command from the generated project directory after setup. Each README also covers manual setup for **--files-only**.

| Menu | ID | What you get | Start locally | Port |
| --- | --- | --- | --- | --- |
| 1 → 1 | basic-laravel | Laravel 13 and a Blade welcome page, no JS build | php artisan serve | 8000 |
| 1 → 2 | laravel-api | Laravel REST API, Eloquent products and SQLite migrations | php artisan serve | 8000 |
| 1 → 3 | laravel-inertia | Laravel + React + Inertia with two linked pages and server props | php artisan serve | 8000 |
| 1 → 4 | laravel-blade | Official Laravel 13.x skeleton, Blade, Vite and Tailwind | php artisan serve | 8000 |
| 2 → 1 | basic-node | Native HTTP server with ES modules and tests | node server.mjs | 3000 |
| 2 → 2 | express-api | Express 5 product CRUD, SQLite, Zod and Swagger | npm start | 3000 |
| 2 → 3 | express-typescript | Express 5 with strict TypeScript and a typed greeting route | npm start | 3000 |
| 2 → 4 | nestjs | NestJS controller, injectable service and TypeScript | npm start | 3000 |
| 3 → 1 | basic-python | Standard-library HTTP server with JSON routes and tests | python3 main.py | 8000 |
| 3 → 2 | fastapi | FastAPI product CRUD, SQLite, Pydantic and Swagger | .venv/bin/python -m uvicorn main:app | 8000 |
| 3 → 3 | django-rest | Django REST Framework products, SQLite and migrations | .venv/bin/python manage.py runserver --noreload | 8000 |
| 3 → 4 | flask | Flask application factory, API blueprint and tests | .venv/bin/python -m flask --app app run | 5000 |
| 4 → 1 | react-vite | React, Vite and Tailwind checklist | npm run dev | 5173 |
| 4 → 2 | react-typescript | React + TypeScript + Tailwind with a type-checked build | npm run dev | 5173 |
| 4 → 3 | nextjs | Next.js App Router with server and client components | npm start | 3000 |
| 4 → 4 | vue | Vue 3 Composition API and a reactive task list | npm run dev | 5173 |
| 5 → 1 | react-express | React inventory manager and Express products API | npm start | 3000 |
| 5 → 2 | react-fastapi | React inventory manager and FastAPI products API | .venv/bin/python -m uvicorn main:app | 8000 |
| 5 → 3 | react-laravel | React inventory manager and Laravel products API | php artisan serve | 8000 |

The aliases **laravel**, **node**, **python** and **react** still generate laravel-blade, express-api, fastapi and react-vite respectively. Only laravel-blade and external Git entries require a clone. Dependency installation generally requires network access.

### Prerequisites by stack

- Use **auto-project info ID** to see the actual checks for a template. The CLI needs Python 3.10+ and Git 2.28+. Files-only generation skips setup.
- Use Node.js 22.12+ and npm 10+ for frontend and JS builds. Express with SQLite needs Node.js 22.13+ with node:sqlite. Basic Node uses no npm packages.
- Basic Python needs no pip packages. Flask, Django and FastAPI use a project-local virtual environment. Django and FastAPI require Python with SQLite 3.35+.
- Laravel uses PHP 8.3+, Composer 2.2+ and the PHP extensions reported by doctor, including PDO SQLite. Inertia, Laravel + Blade + Tailwind, and React + Laravel also use Node and npm.
- Full-stack projects need both the backend tools and the React build tools. No database daemon is required.

### Try a full-stack project

~~~sh
auto-project react-fastapi inventory --install
cd ~/Projects/inventory
.venv/bin/python -m uvicorn main:app
~~~

Open [the inventory manager](http://127.0.0.1:8000/app/) to create, edit and delete products. The API is at [/api/v1/products](http://127.0.0.1:8000/api/v1/products). React + Laravel uses the same port. React + Express serves [the client on port 3000](http://127.0.0.1:3000/app/).

Each combination creates one Git repository. The backend lives at the root. React source lives in client/ and builds into public/app/. The backend serves the compiled frontend and the API on one origin. After frontend edits run **npm --prefix client run build**. For optional hot reload run **npm --prefix client run dev** in a second terminal. The Vite proxy target is in client/backend.js.

### API examples

- All three full-stack starters, laravel-api, django-rest, express-api and fastapi support GET and POST at /api/v1/products and GET, PUT, PATCH and DELETE at /api/v1/products/{id}. Django uses the standard REST Framework envelope. The Laravel API uses Eloquent and paginated JSON. Check each project's README for its query parameters and response format.
- Express TypeScript, NestJS and Flask provide /api/v1/hello/world. Laravel projects use /up for health. The other servers use /health. Static Vite frontends use / locally and /health in the deployment server.
- The sample APIs have no authentication. Use loopback for local work and protect access before deployment.

## Run a created project on localhost

The CLI prints the command and local URL after generation. Each included project has a README.md for initial setup, routine startup and port troubleshooting. You can leave Docker uninstalled.

The Express and FastAPI SQLite starters and their full-stack variants include /api/v1/products, /docs, /openapi.json, api.http and a Postman collection. Their READMEs cover validation, queries, migrations, optional seeding and isolated tests. Startup creates data/products.sqlite by default. The APIs have no authentication.

For a first test, install and run the Node.js starter.

~~~sh
auto-project node farm-api --install
cd ~/Projects/farm-api
npm start
~~~

Open [the health endpoint](http://127.0.0.1:3000/health) and check for {"status":"ok"}. Press **Ctrl+C** in the server terminal to stop. Next time, enter the same directory and repeat only the start command.

### Setup for the four original aliases

Run these in the generated project root. Skip first-time setup if **--install** already succeeded. Use **--files-only** to postpone all installation.

| Starter | First-time setup | Start each time | Open |
| --- | --- | --- | --- |
| Laravel | SQLite and asset setup below | php artisan serve | [App](http://127.0.0.1:8000/) |
| Node.js | npm ci | npm start | [API](http://127.0.0.1:3000/) |
| FastAPI | Virtual environment below | .venv/bin/python -m uvicorn main:app | [API docs](http://127.0.0.1:8000/docs) |
| React | npm install | npm run dev | [App](http://127.0.0.1:5173/) |

For a fresh Laravel project, verify your shell and .env use the default local SQLite database before migrating. Generate a key only for a new project with an empty APP_KEY.

~~~sh
cp -n .env.example .env
touch database/database.sqlite
composer install
php artisan key:generate
php artisan migrate
npm install
npm run build
~~~

After the build you can run just **php artisan serve**. Rebuild after frontend changes or run **npm run dev** in a second terminal for live updates.

For a fresh FastAPI project, prepare the virtual environment once.

~~~sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
~~~

FastAPI and Laravel both default to port 8000. To run both, append **--port 8001** to the Uvicorn command and open [the API docs on port 8001](http://127.0.0.1:8001/docs). Node.js and FastAPI start without file watchers to save memory. Restart after code changes or see the project README for optional auto-reload.

## Deployment templates

Leave the deployment files alone during local development. See the generated DEPLOY.md for remote deployment steps. Laravel includes a blank .env.production.example. Create production credentials only when deploying.

Each included starter gets a Dockerfile, Compose config, Render Blueprint and GitHub Actions workflow. The generator's own workflow includes all 19 starters in its smoke test matrix. Review any workflows before pushing. Push each generated project to its own empty repository, then connect that repository as a Render Blueprint if desired. CI builds and checks containers. Render handles redeployment after passing CI when linked. VPS deployment uses Compose on the server. No credentials, remote pushes, paid resources or server changes are performed automatically.

Commit reviewed dependency locks for repeatable builds. npm uses ci when a package lock exists. For Python, freeze the versions from a clean, tested project environment if exact pins are needed. An initial build without locks can resolve newer packages. Image tags and the Laravel branch can also change.

## Architecture

The executable resolves its real path, so the installed symlink works from another directory. Each invocation reads the current JSON configuration and discovers manifests at exactly **templates/category/folder/template.json**. There is no build step, package installation or registry cache for the CLI.

~~~text
auto-project                     CLI entry point
install.sh                       idempotent symlink installer
config/
  settings.json                  default project home
  categories.json                category IDs, labels and menu order
core/
  configuration.py               JSON validation and path settings
  registry.py                    discovery, aliases and legacy catalog import
  dependencies.py                registered tool probes and minimum versions
  installer.py                   native setup strategies and start commands
  generator.py                   snapshots, asset rendering and fresh Git history
  menu.py                        menus, template information and confirmation
  utils.py                       shared file and process helpers
templates/
  laravel/                       Blade, basic Laravel, REST and Inertia
  nodejs/                        Basic Node, Express, TypeScript and NestJS
  python/                        Basic Python, FastAPI, Django REST and Flask
  frontend/                      React, React TypeScript, Next.js and Vue
  fullstack/                     React with Express, FastAPI or Laravel
shared/
  starters/                      shared Laravel skeleton and React inventory client
  documentation/                 local guides, API notes and client examples
  deployment/                    stack recipes, deployment guides and shared assets
  workflows/                     GitHub Actions template
templates.json                   optional legacy entries
tests/                           offline generator and registry tests
~~~

### Where the template files live

Clone or extract the entire repository. Each of the 18 bundled starters has a `template.json` manifest and a `files/` directory under [templates](templates/). The [Laravel Blade manifest](templates/laravel/laravel-blade/template.json) fetches the official Laravel source from GitHub during generation.

The Laravel starters share a [base application](shared/starters/laravel/). Each full-stack starter combines a backend template, the [React client](shared/starters/client/) and its own `files/client/backend.js`. To see the assembled project without installing dependencies, run `auto-project react-fastapi inventory-demo --files-only`.

## Menu and commands

Run **auto-project** without arguments. Pick a category, then a template. Use the menu numbers in the starter table above. For example, choose 5 then 2 for React + FastAPI. All included choices are available. Future entries marked Coming Soon cannot be generated.

- **B** goes back, **M** returns to the main menu and **0** or **Q** exits a selection menu. At the interactive project name prompt use **:back**, **:main** or **0**.
- **System Tools** offers dependency checks, a list of enabled templates, template details and the effective installation and project paths.
- Before generation, check the source, version, runtime, features and dependency report. Interactive setup defaults to files only. Confirm the final destination or answer **n** to cancel.

| Command | Purpose |
| --- | --- |
| auto-project doctor | Check supported native tools and modules |
| auto-project list | Show enabled templates and aliases by category |
| auto-project info express-api | Inspect metadata and local requirements without cloning or creating files |
| auto-project express-api inventory | Generate from a canonical ID |
| auto-project fastapi warehouse --install | Create the project, virtual environment and install dependencies |
| auto-project react-vite dashboard --files-only | Skip dependency installation |
| auto-project laravel-blade portal --dry-run | Check the plan without cloning or writing |
| auto-project --help | Show options |

**--dir** overrides **AUTO_PROJECT_HOME**, which overrides **project_home** in config/settings.json. The default is **~/Projects**. Relative paths resolve from the directory where you run the command. Use an absolute path or a home-relative path in settings for consistent behavior across directories. **--files-only** and **--install** are mutually exclusive. A dry run combined with **--install** checks setup requirements.

## Add a template without editing Python

For a working variant, copy the entire templates/frontend/react-vite directory into templates/frontend/team-ui. Change the manifest ID to **team-ui**, remove the old aliases, update the name, description and features, then customize files/. Run **auto-project info team-ui** and **auto-project team-ui demo --dry-run**. Discovery happens on the next command.

For a standalone project, create templates/frontend/team-site/files with your actual project files and save this beside files/ as template.json.

~~~json
{
  "id": "team-site",
  "name": "Team site",
  "category": "frontend",
  "version": "1.0.0",
  "description": "Static website with the team layout",
  "enabled": true,
  "strategy": "custom",
  "source": {"type": "local", "path": "files"},
  "features": ["Static HTML"]
}
~~~

### Manifest reference

| Field | Meaning |
| --- | --- |
| id, name, category, enabled | Required. Use a unique lowercase slug, a readable label, the matching category directory ID and a JSON boolean |
| version, description, source | Required for enabled entries. Use a three-part numeric version, a short description and one source object |
| aliases | Optional list of additional slugs. IDs and aliases share a namespace, including disabled entries. doctor, list and info are reserved |
| position | Positive menu sort key. Defaults to 1000. Ties are ordered by ID |
| strategy | Registered name from the table below. Defaults to custom |
| runtime, database, features | Optional display labels and a list of feature strings |
| port | Optional local port from 1 to 65535. Managed starters default to their strategy port |
| requirements | Optional object of known checks. Use true for a default check or a minimum version string such as **">=22.13"** for a versioned tool |
| deployment | Optional booleans for docker, render and github_actions. Managed defaults are all true. Disable all three to omit deployment recipes. Render and Actions use the Dockerfile |

| Strategy | Setup behavior |
| --- | --- |
| node | Install npm dependencies and run the Express API tests |
| python | Create .venv and install requirements-dev.txt, falling back to requirements.txt |
| react, react-typescript, vue | Install npm packages for Vite |
| laravel | Configure SQLite, install Composer packages, generate a key, migrate and build Vite assets |
| basic-laravel, laravel-api | Same Laravel setup without a frontend build |
| laravel-inertia | Laravel setup with a React and Inertia build |
| basic-node, basic-python | Native runtime only, no packages |
| express-typescript, nestjs, nextjs | Install npm dependencies and build before startup |
| flask, django-rest | Install into .venv and apply migrations for Django |
| react-express, react-fastapi, react-laravel | Set up the corresponding products API, then install and build client/ |
| custom | Preserve the source project and its own documentation and workflows. Files only |

Versioned checks are git, python, node, npm, php, composer and sqlite. Capability checks are venv, extensions (PHP) and node-sqlite. For example, **{"node":">=22.13","npm":">=10","node-sqlite":true}**. Strategy checks and generator minimums remain in force. Unknown keys, strategies and commands fail validation. A managed installation can run package scripts from the source. Review the snapshot and dependencies before opting in.

### Register a remote GitHub template

Use the same manifest format and replace `source` with the Git repository and branch of your starter. This example uses the public Laravel skeleton. Keep strategy set to **custom** for an upstream project with its own setup and automation.

~~~json
{
  "type": "git",
  "url": "https://github.com/laravel/laravel.git",
  "ref": "13.x"
}
~~~

Use HTTPS, SSH or an absolute local Git repository path. Authenticate through Git and keep credentials out of URLs. The optional ref selects a branch or tag. To pin it, add **commit** with the full lowercase commit ID. Generation checks the selected revision, removes upstream Git history and initializes an independent main branch without a remote. Symlinks, submodules and private environment files are unsupported. Review copied workflows before pushing.

### Add a category or update a starter

Append an object such as **{"id":"mobile","name":"Mobile"}** to the array in config/categories.json. Its array position sets its menu order. Create templates/mobile and add a manifest one directory below it. System Tools is added automatically. Reserve a future slot with id, name, category, position and **"enabled": false**.

To update a starter, edit its files or Git ref and pin, update the manifest version, and test a fresh generation. Previously generated applications are independent. See [CONTRIBUTING.md](CONTRIBUTING.md) for the release checklist.

### Migrate templates.json

The four original entries have moved to manifests. The old names remain aliases. No reinstall is needed if the checkout stayed in place. The optional root templates.json defaults to an empty object. Existing additional entries are read as **Legacy templates** without rewriting the file. Old references to bundled node, python and react folders resolve to the migrated sources.

1. Keep a copy of your legacy catalog. Leave existing extra entries in place until you migrate them individually.
2. Create templates/category/id/template.json. Use the old key for id, title for name and description, stack for strategy and requires as an object of tool names mapped to true. Set version, category and enabled.
3. Move a local starter into files/ and set a local source. For a Git starter map repo to source.url and carry over ref and commit.
4. Remove the converted entry from templates.json before running the CLI. IDs and aliases must be unique. For a customized built-in source, update its manifest directly or choose a new ID.
5. Run list, info and a files-only generation. Keep the original checkout available until you verify your project.

## Troubleshooting

- **Command unavailable** — Check PATH and the target of ~/.local/bin/auto-project. The installer refuses to replace a different file or symlink. Moving the checkout requires updating the link.
- **Missing template files** — If your checkout shows disabled starters or lacks a bundled `files/` directory, [update the generator](#maintenance) and run `auto-project list`. Check that [templates](templates/) and [shared](shared/) are both present.
- **Manifest rejected** — Inspect the reported path, JSON field types, category and duplicate IDs or aliases. A malformed manifest stops discovery. The doctor command remains available.
- **Setup unavailable** — Run info for the selected template. Install the indicated runtime or module, or generate with --files-only and follow the generated README later.
- **Clone or pin error** — Check Git access, the selected ref and the exact commit. A staging failure leaves no partial application.
- **Install interrupted** — The generated folder remains intact. Resume the relevant steps from README.md after restoring package registry access. Choose a fresh name when generating again.
- **Port busy** — For Node servers use **PORT=3001 npm start**, or **PORT=3001 node server.mjs** for basic-node. For Vite use **npm run dev -- --port 5174**. Uvicorn and Flask accept **--port 8001**, and Laravel accepts **--port=8001**. For Django append **127.0.0.1:8001**. Basic Python reads PORT. Keep database files and private environment files outside version control.

## Maintenance

For a Git installation, update the checkout in place. The symlink picks up changes automatically. For a ZIP installation, download a fresh archive and update the link if you move the directory. Existing generated applications stay independent.

~~~sh
git -C "$HOME/auto-project" pull --ff-only
auto-project list
~~~

Run these checks from the generator directory.

~~~sh
python3 -m unittest discover -s tests -v
auto-project doctor
~~~

The unit tests use disposable directories and a local Git repository. They check all 15 new starters in files-only mode, legacy aliases, source composition, menu navigation and template validation. The GitHub workflow additionally needs Docker, GitHub access and package registries. Test deployments and configure backups, TLS, persistent storage and secrets before using a starter with real data.

## Reference links

- [Laravel skeleton](https://github.com/laravel/laravel/tree/13.x) and [server requirements](https://laravel.com/docs/13.x/deployment)
- [Tailwind with Vite](https://tailwindcss.com/docs/installation/using-vite) and [Vite prerequisites](https://vite.dev/guide/)
- [FastAPI containers](https://fastapi.tiangolo.com/deployment/docker/)
- [Render Blueprint specification](https://render.com/docs/blueprint-spec)
