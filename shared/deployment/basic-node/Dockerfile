FROM node:24-bookworm-slim
ENV HOST=0.0.0.0 PORT=8080
WORKDIR /app
COPY . .
USER node
RUN node --test
EXPOSE 8080
CMD ["node","server.mjs"]
