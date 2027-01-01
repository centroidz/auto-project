# Maintaining auto-project

The CLI runs on Python 3.10+ with the standard library and Git 2.28+. Work from the checkout. The installed command resolves its symlink on every run. No reinstall is needed after editing metadata or Python code.

## 1. Choose the category and strategy

Run **./auto-project list** and inspect a similar template with **./auto-project info express-api**. Pick an existing category from config/categories.json. To introduce one, add a unique id and name to the array in menu order and create the matching directory under templates/. Leave System Tools to the CLI.

- Choose **custom** for a self-contained source snapshot. Its README, deployment files and workflows stay under the template author's control. Automatic installation is disabled.
- Reuse the strategy field of the most similar manifest. The four original recipes are **node**, **python**, **react** and **laravel**. The other 15 recipes use their template IDs. See core/installer.py for the start command, requirements and expected entry points.
- Use a disabled manifest for incomplete work. A minimal example is **{"id":"team-ui","name":"Team UI","category":"frontend","enabled":false}**. A disabled entry still reserves its ID and aliases.

## 2. Prepare a source

For a managed variant, copy a clean template directory. Choose an unused destination and remove duplicate aliases from the new manifest before invoking discovery.

~~~sh
cp -R templates/frontend/react-vite templates/frontend/team-ui
~~~

For a project with its own setup, create templates/frontend/team-ui/files and add a real starter there. Keep template.json one level above files/. Avoid dependency directories, build products, nested repositories, symlinks, private environment files and live databases.

For an external template, omit files/ and set source.type to git. Set source.url to a credential-free HTTPS or SSH GitHub URL, for example https://github.com/YOUR-USERNAME/team-ui.git. Use source.ref for a branch or tag and source.commit for the full expected revision. Verify the pin against the head of the selected ref. Absolute local Git repository paths work for offline tests.

## 3. Edit template.json

Use the [manifest reference](README.md#manifest-reference). Assign a new id, human-readable name, matching category, numeric version, description, enabled flag and source. Update aliases, position, runtime, database, port and features to match the starter. Check the requirements and deployment flags.

- Keep aliases unique across the entire registry. Avoid reserved commands and existing legacy keys.
- A local source path must stay inside the manifest directory. The original Express API needs package.json and server.mjs. FastAPI needs requirements.txt and main.py. Vite starters need package.json and index.html. Laravel expects the stock artisan layout.
- Version checks use numeric minimums such as **">=10"**. Capability checks use true. Never put shell commands or credentials in JSON.
- When migrating from templates.json, transfer the old title, stack and source using the [migration steps](README.md#migrate-templatesjson). Remove just the matching legacy entry when its replacement is ready.

## 4. Check generated files

The new Laravel starters combine shared/starters/laravel with their local files. Full-stack recipes add the corresponding API source, shared/starters/client and the template-specific client/backend.js. Keep layer paths distinct. A file collision stops generation. When editing a shared layer, test every combination that uses it.

Managed recipes replace **__APP_NAME__** in supported source files. Shared local guides under shared/documentation use **__STEPS__**, **__RUN__**, **__URL__**, **__PORT__** and **__API__**. Backend clients use the generated project URL. Managed projects preserve an existing README as README.upstream.md.

The deployment assets under shared/deployment and shared/workflows are for remote environments. Check port 8080, the service user, writable data paths and the health route. Laravel uses /up and the other recipes use /health. The Laravel recipe discards upstream .github automation. Avoid filenames that conflict with generated deployment assets. Use the custom strategy if the upstream repository already supplies its own recipes.

For shared changes, check every affected starter. Keep remote instructions in DEPLOY.md and native commands in README.md. Avoid changing shared defaults solely for a single variant.

## 5. Verify locally

Run the offline suite, inspect the new entry, then generate into a disposable parent. Use your own template ID in place of team-ui.

~~~sh
python3 -B -m unittest discover -s tests -v
./auto-project doctor
./auto-project list
./auto-project info team-ui
work=$(mktemp -d)
./auto-project team-ui example --dir "$work" --dry-run
./auto-project team-ui example --dir "$work" --files-only
git -C "$work/example" status --short
git -C "$work/example" remote
~~~

Confirm that the dry run writes nothing and the real project has a fresh main branch, no upstream remote and no generator metadata. Review ignored files, README links, ports and rendered placeholders. For trusted managed projects, repeat with --install and a different project name. Follow the generated README to run the native tests, start the application and check its home and health routes. Stop the server and remove only your disposable test projects afterward.

Add coverage under tests/ for discovery, aliases, navigation, invalid input and generated output. Use temporary local Git repositories for branch and pin tests. Keep generator tests independent of package downloads and local container tooling.

## 6. Maintain and release

Include each local starter's `files/` directory in the same commit as its manifest and any shared assets it uses. Git omits empty directories and untracked files. Review `git status --short --untracked-files=all` and `git diff --cached --stat` before committing. If a file is missing, use `git check-ignore -v path/to/file` to identify the matching rule. Keep private environment files, dependencies and databases out of the commit.

Update version, source revision, dependency locks, README and tests together. Check the interactive menu and both canonical and legacy commands from outside the checkout. Review the remote CI matrix in .github/workflows/verify.yml for managed additions. Existing generated applications receive changes only when their owners port them over.

A new setup strategy requires reviewed Python code in core/installer.py, corresponding registered probes in core/dependencies.py, generation rules in core/generator.py, compatible shared assets and test coverage. Reusing an existing strategy requires no Python changes.
