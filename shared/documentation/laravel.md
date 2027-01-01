### One-time setup

Use PHP 8.3+, Composer 2.2+, Node.js 22.12+ and npm 10+. Enable PDO SQLite and the other PHP extensions listed by **auto-project doctor**. The default database is a local SQLite file.

On a fresh copy, prepare the environment and install the PHP packages.

~~~sh
cp -n .env.example .env
touch database/database.sqlite
composer install
~~~

Check that DB_CONNECTION is sqlite and that your shell and .env do not override DB_URL or DB_DATABASE with a remote database. Generate a key only for a fresh project with an empty APP_KEY.

~~~sh
php artisan key:generate
php artisan migrate
npm install
npm run build
~~~

### Start the server

~~~sh
__RUN__
~~~

Open [the app](__URL__/) or [the health endpoint](__URL__/up). If port __PORT__ is busy, run **php artisan serve --port=8001** and open http://127.0.0.1:8001.

To keep memory use down, run only the PHP server after building assets. Repeat **npm run build** after frontend changes. For live frontend updates, optionally run **npm run dev** in another terminal while editing. Keep using the Laravel URL in your browser.
