### One-time setup

Use Python 3.10+ with venv, pip and SQLite 3.35+.

~~~sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python manage.py migrate
~~~

### Start the server

~~~sh
__RUN__
~~~

Open [__APP_NAME__](__URL__/). The default port is __PORT__.

### Development

Run **.venv/bin/python manage.py test** with an isolated database. Edit products/models.py, then run **.venv/bin/python manage.py makemigrations products** and **.venv/bin/python manage.py migrate**. SQLite defaults to products.sqlite. Set DATABASE_PATH in your shell to change it. DJANGO_ALLOWED_HOSTS defaults to loopback hosts and DJANGO_SECRET_KEY defaults to an ephemeral development key.

Use GET and POST on /api/v1/products and GET, PUT, PATCH and DELETE on /api/v1/products/{id}. List results use the standard DRF pagination envelope. Try ?search=note&ordering=-price&page=1. No authentication is configured.

~~~sh
curl -X POST __URL__/api/v1/products -H 'Content-Type: application/json' -d '{"name":"Notebook","price":"5.50","quantity":3}'
curl __URL__/api/v1/products
~~~
