### One-time setup

Use Python 3.10+ with venv and pip.

~~~sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
~~~

### Start the server

~~~sh
__RUN__
~~~

Open [__APP_NAME__](__URL__/). The default port is __PORT__.

### Development

Edit app.py to extend the API blueprint. Run **.venv/bin/python -m unittest** and try [the greeting](__URL__/api/v1/hello/world).
