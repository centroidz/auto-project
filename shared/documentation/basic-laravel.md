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

Edit routes/web.php and resources/views/welcome.blade.php. This starter needs no JavaScript build.
