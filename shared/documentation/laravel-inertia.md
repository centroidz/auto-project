### One-time setup

Use PHP 8.3+ with PDO SQLite, Composer 2.2+ and Node.js 22.12+ with npm 10+. Check extensions with **auto-project doctor**. On a fresh project, prepare database/database.sqlite. Keep DB_CONNECTION set to sqlite and clear any inherited DB_URL or DB_DATABASE. Generate a key only for a new project with an empty APP_KEY.

~~~sh
cp -n .env.example .env
touch database/database.sqlite
composer install
php artisan key:generate
php artisan migrate
npm install
npm run build
~~~

### Start the server

~~~sh
__RUN__
~~~

Open [__APP_NAME__](__URL__/) or [check health](__URL__/up). Use **php artisan route:list** to inspect routes.

### Development

Visit [the second page](__URL__/about) to check Inertia navigation. Edit routes/web.php and resources/js/app.jsx, then run **npm run build**. For optional hot reload, run **npm run dev** in another terminal and keep using the Laravel URL.
