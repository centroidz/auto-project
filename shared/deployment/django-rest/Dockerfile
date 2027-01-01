FROM python:3.12-slim
ENV PORT=8080 PYTHONDONTWRITEBYTECODE=1 DATABASE_PATH=/app/data/products.sqlite
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn && mkdir data && chown 10001:10001 data
COPY . .
USER 10001
RUN python manage.py test
EXPOSE 8080
CMD ["sh","-c","python manage.py migrate --noinput && exec gunicorn --bind 0.0.0.0:$PORT config.wsgi"]
