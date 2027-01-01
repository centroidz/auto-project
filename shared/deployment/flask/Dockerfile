FROM python:3.12-slim
ENV PORT=8080 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn
COPY . .
USER 10001
RUN python -m unittest
EXPOSE 8080
CMD ["sh","-c","exec gunicorn --bind 0.0.0.0:$PORT 'app:create_app()'"]
