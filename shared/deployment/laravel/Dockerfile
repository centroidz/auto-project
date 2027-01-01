FROM php:8.4-apache-bookworm AS base
WORKDIR /var/www/html
RUN apt-get update && apt-get install -y --no-install-recommends libpq-dev \
    && docker-php-ext-install pdo_pgsql pdo_mysql opcache \
    && rm -rf /var/lib/apt/lists/* \
    && a2enmod rewrite \
    && sed -i 's/^Listen 80$/Listen 8080/' /etc/apache2/ports.conf \
    && cp "$PHP_INI_DIR/php.ini-production" "$PHP_INI_DIR/php.ini"
COPY apache.conf /etc/apache2/sites-available/000-default.conf

FROM base AS packages
COPY --from=composer:2 /usr/bin/composer /usr/local/bin/composer
ENV COMPOSER_ALLOW_SUPERUSER=1
RUN apt-get update && apt-get install -y --no-install-recommends unzip git
COPY . .
RUN composer install --no-dev --prefer-dist --no-interaction --optimize-autoloader

FROM node:24-bookworm-slim AS assets
WORKDIR /app
COPY package*.json ./
RUN if [ -f package-lock.json ]; then npm ci; else npm install; fi
COPY --from=packages /var/www/html/ ./
RUN npm run build

FROM base
ENV APP_ENV=production APP_DEBUG=false LOG_CHANNEL=stderr \
    SESSION_DRIVER=file CACHE_STORE=file QUEUE_CONNECTION=sync \
    DB_CONNECTION=sqlite DB_DATABASE=/var/www/html/database/data/app.sqlite
COPY --from=packages /var/www/html/ ./
COPY --from=assets /app/public/build/ ./public/build/
RUN mkdir -p database/data storage/framework/cache/data storage/framework/sessions storage/framework/views storage/logs \
    && touch database/data/app.sqlite \
    && chown -R www-data:www-data storage bootstrap/cache database/data
USER www-data
EXPOSE 8080
CMD ["sh","-c","test -n \"$APP_KEY\" || { echo 'Set APP_KEY first' >&2; exit 1; }; exec apache2-foreground"]
