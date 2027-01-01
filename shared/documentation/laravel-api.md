### One-time setup

Use PHP 8.3+ with PDO SQLite, Composer 2.2+. Check extensions with **auto-project doctor**. On a fresh project, prepare database/database.sqlite. Keep DB_CONNECTION set to sqlite and clear any inherited DB_URL or DB_DATABASE. Generate a key only for a new project with an empty APP_KEY.

~~~sh
cp -n .env.example .env
touch database/database.sqlite
composer install
php artisan key:generate
php artisan migrate
~~~

### Start the server

~~~sh
__RUN__
~~~

Open [__APP_NAME__](__URL__/) or [check health](__URL__/up). Use **php artisan route:list** to inspect routes.

### Development

The API has no authentication. Send JSON with Accept and Content-Type set to application/json. Use /api/v1/products for GET and POST. Use /api/v1/products/{id} for GET, PUT, PATCH and DELETE. GET supports search, page and limit (1–100). POST requires a unique name, a nonnegative price with up to two decimal places and a nonnegative integer quantity. PUT also requires description. PATCH changes only supplied fields.

~~~sh
curl -i -X POST __URL__/api/v1/products -H 'Content-Type: application/json' -d '{"name":"Notebook","description":"A5","price":5.50,"quantity":3}'
curl __URL__/api/v1/products
~~~

Edit app/Http/Controllers/ProductController.php and app/Models/Product.php. Add schema changes under database/migrations and run **php artisan migrate**.
