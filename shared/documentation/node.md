__APP_NAME__ is an Express 5 REST API for tracking products. It uses Node.js ES modules, built-in SQLite, Zod validation and Swagger UI. The default process runs without a watcher.

### One-time setup

Use Node.js 22.13+ with node:sqlite and npm 10+. Node 24 LTS is a suitable choice. Install the locked packages from this directory.

~~~sh
npm ci
~~~

### Start the server

~~~sh
__RUN__
~~~

The default address is __URL__. Set HOST and PORT in .env to change it, or use **PORT=3001 npm start** if port 3000 is busy. A missing node:sqlite module means you need a newer or SQLite-enabled Node build.

### Development commands

| Command | Purpose |
| --- | --- |
| npm run dev | Optional restart on code changes |
| npm run migrate | Create the SQLite file and apply pending migrations |
| npm run seed | Migrate and insert Sample Product if absent |
| npm test | Run the Node test suite with temporary databases and loopback ports |

### Project structure

- server.mjs starts HTTP and handles shutdown. app.mjs connects Express, middleware and the router.
- products/ contains routes.mjs (handlers), schemas.mjs, service.mjs, model.mjs and repository.mjs.
- config.mjs loads settings. middleware.mjs and responses.mjs handle logging and responses.
- database.mjs runs migrations/ and optional seeding. data/ holds the local database.
- openapi.mjs describes the API. app.test.mjs exercises it.

__API__
