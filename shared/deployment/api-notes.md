
## Products API

- Anyone who can reach the API can change data. Restrict access at the network or proxy layer until you add authentication. Configure CORS_ORIGINS for your frontend and BODY_LIMIT_BYTES for requests in the hosting environment. CORS only affects browsers.
- The image build runs the isolated API tests. Startup applies migrations automatically. Back up SQLite with a consistent snapshot before deployment and confirm the service user can write to /app/data.
- Compose persists /app/data/products.sqlite in the named data volume. On Render, attach writable persistent storage at /app/data before storing anything important. The Blueprint does not provision a disk. Without one, data can disappear on restart or redeployment.
- Use one service instance with SQLite. For PostgreSQL or MySQL, implement a repository adapter, connection setup, driver and matching migrations first. DATABASE_PATH accepts a SQLite filename only.
- After deployment, check GET /api/v1/products as well as /health. Keep sample seeding for disposable environments.
