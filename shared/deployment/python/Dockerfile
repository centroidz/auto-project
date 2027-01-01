FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=8080
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt \
    && mkdir -p data && chown 10001:10001 data

FROM base AS test
COPY requirements-dev.txt .
RUN python -m pip install --no-cache-dir -r requirements-dev.txt
COPY . .
USER 10001
RUN python -m unittest

FROM base
COPY --from=test /app ./
USER 10001
EXPOSE 8080
CMD ["sh","-c","exec python -m uvicorn main:app --host 0.0.0.0 --port \"$PORT\""]
