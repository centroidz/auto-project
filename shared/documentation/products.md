## Configuration and database

Defaults work without a configuration file. To customize them, run **cp -n .env.example .env** before startup. Shell variables take precedence. Restart after editing.

| Variable | Default | Meaning |
| --- | --- | --- |
| DATABASE_PATH | data/products.sqlite | SQLite file relative to the project root, or an absolute path |
| CORS_ORIGINS | http://localhost:5173 | Comma-separated browser origins. Leave blank to disable cross-origin access |
| BODY_LIMIT_BYTES | 65536 | Maximum request size in bytes |

Startup creates the database directory and applies pending SQL files in filename order. Use the migration command above to do this separately. Add schema changes as new numbered files such as migrations/002_index.sql. The migrations table records applied filenames. Keep transaction control in the runner. Back up the database before changing the schema. The seed command is optional and safe to repeat. Tests use separate temporary files.

## API reference

Open [Swagger UI](__URL__/docs) for interactive examples or download [OpenAPI JSON](__URL__/openapi.json). Import **products.postman_collection.json** into Postman or open **api.http** with the VS Code REST Client extension. Run Create before the item requests so the client can capture the ID. This starter has no authentication. Keep it on loopback during development.

| Method | Path | Result |
| --- | --- | --- |
| GET | / | Service information |
| GET | /health | 200 with status ok |
| GET | /api/v1/products | 200 with data and pagination |
| GET | /api/v1/products/{id} | 200 with one product |
| POST | /api/v1/products | 201 with a product and Location header |
| PUT | /api/v1/products/{id} | 200 after replacing all four writable fields |
| PATCH | /api/v1/products/{id} | 200 after changing just the submitted fields |
| DELETE | /api/v1/products/{id} | 204 with no body |
| HEAD | /api/v1/products | 200 with GET headers only |
| OPTIONS | /api/v1/products | 204 with Allow for an ordinary method query |

Send JSON objects. The server assigns id and UTC created_at and updated_at. Use a positive integer ID. POST requires name, price and quantity. Omitting description sets it to an empty string. PUT requires all four fields. PATCH needs at least one. Extra fields and nulls are rejected.

| Field | Rules |
| --- | --- |
| name | Trimmed, 1–120 characters, unique with SQLite NOCASE (ASCII case-insensitive) |
| description | Up to 2,000 characters |
| price | Number from 0 through 999999999.99 with up to two decimal places, stored in cents |
| quantity | Integer from 0 through 2147483647 |

The list accepts page (1–1000000, default 1), limit (1–100, default 20), search (literal substring of name or description), min_price and max_price (inclusive), and in_stock (true or false). Sort by id, name, price, quantity, created_at or updated_at with order asc or desc. The default is id ascending. Pagination includes page, limit, total matches and pages.

### Try the API

Run these commands in a second terminal. Set id to the value returned by POST if it differs from 1, for example after seeding.

~~~sh
base=__URL__
products="$base/api/v1/products"
curl -i "$base/"
curl -i "$base/health"
curl -i -X POST "$products" -H 'Content-Type: application/json' -d '{"name":"Notebook","description":"A5","price":12.50,"quantity":3}'
id=1
curl -i "$products?search=note&min_price=1&max_price=20&in_stock=true&sort=price&order=desc&page=1&limit=10"
curl -i "$products/$id"
curl -i -X PUT "$products/$id" -H 'Content-Type: application/json' -d '{"name":"Notebook","description":"A4","price":15,"quantity":2}'
curl -i -X PATCH "$products/$id" -H 'Content-Type: application/json' -d '{"quantity":0}'
curl -I "$products"
curl -i -X OPTIONS "$products"
curl -i -X DELETE "$products/$id"
~~~

Product responses contain success, message and data. Errors contain success set to false, message and an errors object with field messages when available. HEAD and 204 responses have no body.

## Troubleshooting

- **400 or 422** — Check JSON syntax, Content-Type, required fields and query ranges in Swagger. PATCH accepts a partial object.
- **404 or 405** — Check the version prefix, current ID and Allow header.
- **409** — Choose a unique name or update the existing product.
- **413** — Reduce the body size or adjust BODY_LIMIT_BYTES.
- **500 or database startup errors** — Check server logs, SQLite support and write access to the database directory. Stop other writers before retrying a locked database.
- **Browser blocks a request** — Add its exact origin including scheme and port to CORS_ORIGINS and restart.
