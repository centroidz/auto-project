
## Django configuration

Set DJANGO_ALLOWED_HOSTS to the comma-separated hostnames of your service and DJANGO_SECRET_KEY to a stable random secret in the hosting environment. Set the same variables through Compose on the VPS. The default key is ephemeral. The public demo has no authentication. Restrict write access before using real data.

The server applies migrations at startup. Back up SQLite before upgrades. Compose keeps the database on a named volume. On Render, attach storage at /app/data or expect to lose data during redeployment. Use one replica.
