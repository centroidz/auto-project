# Deploy __APP_NAME__

These instructions apply to your server and CI. For localhost, follow [README.md](README.md).

## Docker and a VPS

Run these commands in the project directory on the VPS with Docker Engine and Compose installed. For Laravel, configure the production environment described below before starting the service.

~~~sh
docker compose up -d --build
docker compose logs --tail 50 web
curl -f http://127.0.0.1:8080__HEALTH__
~~~

Compose publishes to loopback. Set WEB_PORT to change the host port. On a VPS, route a domain through a TLS reverse proxy to that address. For example, if Caddy runs on the host and DNS points to this server, use the following Caddyfile entry with your domain.

~~~text
app.example.com {
    reverse_proxy 127.0.0.1:8080
}
~~~

To update, pull the reviewed application commit, rebuild with the same Compose command and check health. Back up persistent data before migrations. Keep the previous working commit available for rollback. Do not delete volumes during normal updates.

## GitHub and Render

1. Review the generated code, dependency locks and ignored files. Commit to your own new repository. This folder has no upstream remote.
2. Enable GitHub Actions. Each push or pull request builds the container and checks the health route and home page. Check the first run before deploying.
3. In Render, create a Blueprint from the application repository. Review the service name, plan and pricing before applying. Supply any requested secrets. The service uses Docker on port 8080 with a health check at __HEALTH__. Later automatic deploys wait for passing CI. If CI is disabled, deploy manually or adjust autoDeployTrigger.
4. Keep keys in the hosting environment. Files in a container on Render are ephemeral unless you configure persistent storage. Never embed secrets in a frontend bundle.
