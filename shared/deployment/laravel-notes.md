
## Laravel specifics

- On the VPS, copy .env.production.example to .env.production, set its permissions to 600, set APP_URL to the public HTTPS URL and set APP_KEY to a unique value. Generate a new key once with the command below. Preserve it across releases. Render prompts for these two values separately.

~~~sh
python3 -c 'import secrets, base64; print("base64:" + base64.b64encode(secrets.token_bytes(32)).decode())'
~~~

- Production defaults to file sessions/cache and synchronous jobs. SQLite on Compose uses a named volume. After verifying the target, run docker compose exec web php artisan migrate --force for the first deployment and for schema changes. Migrations do not run automatically.
- For a database-backed app on Render, configure external PostgreSQL or MySQL. Set DB_CONNECTION to pgsql or mysql and supply DB_HOST, DB_PORT, DB_DATABASE, DB_USERNAME and DB_PASSWORD in the service environment. Configure TLS per your provider. Run php artisan migrate --force in a controlled release step after reviewing the target. Never rely on the container's local SQLite file across deployments.
- Set ASSET_URL to the public HTTPS URL when needed. Configure Laravel's trusted proxies for your actual ingress before relying on forwarded headers. Multiple replicas need shared state for sessions, caches and uploads. Configure workers separately for asynchronous queues.
