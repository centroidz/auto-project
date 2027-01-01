FROM node:24-bookworm-slim AS test
WORKDIR /app
COPY package*.json ./
RUN if [ -f package-lock.json ]; then npm ci; else npm install; fi
COPY . .
RUN npm test && npm prune --omit=dev

FROM node:24-bookworm-slim
ENV NODE_ENV=production PORT=8080 HOST=0.0.0.0
WORKDIR /app
COPY --from=test /app ./
RUN mkdir -p data && chown node:node data
USER node
EXPOSE 8080
CMD ["node","server.mjs"]
