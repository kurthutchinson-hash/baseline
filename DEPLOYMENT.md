# Deploying Baseline

Installed in /home/one1/baseline on Labs. The preferred /opt was root-owned and noninteractive sudo required a password. The home location follows the existing Compose convention. Docker is enabled at boot. Compose v1.29.2 works with PYTHONNOUSERSITE=1, which avoids an incompatible user-site requests package. No global software changes were made.

## Fresh installation on Labs

Use an empty directory named baseline. Copy the release files. Prebuilt dist is included. To rebuild from source with Node 24, run the following in the release root.

```sh
(cd web && npm ci && npm run build)
mkdir -p dist
cp -R web/dist/. dist/
```

The following assumes a new installation. Keep the existing .env during upgrades. The password must stay private. UID 10001 needs read and traverse permissions inside the bind mount.

```sh
test -e .env || (umask 077; echo DB_PASSWORD=$(openssl rand -hex 32) > .env)
chmod 600 .env
chmod 705 .
chmod a+r *.py schema.sql
chmod -R a+rX engine dist
export PYTHONNOUSERSITE=1
docker build -t baseline:1 .
docker-compose up -d
docker-compose ps
curl -f http://10.11.12.6:8095/health
curl -f http://10.11.12.6:8095/api/health
curl -f http://10.11.12.6:8095/api/status
```

The first full build initializes PostgreSQL. Wait for /api/health to return 200. The root health path checks the process. The API health path also checks for a stored forecast.

## Owner-managed HAProxy recommendation

```haproxy
backend be_baseline
    mode http
    option httpchk GET /api/health
    http-check expect status 200
    http-request set-header X-Forwarded-For %[src]
    http-request set-header X-Forwarded-Host baseline.qsaf.net
    http-request set-header X-Forwarded-Proto https
    server labs 10.11.12.6:8095 check inter 10s fall 3 rise 2
```

Route the HTTPS host baseline.qsaf.net to this backend. Overwrite inbound forwarding headers. Set TRUSTED_PROXY in .env to the exact source address seen by the container, or comma-separated addresses without spaces. No address was supplied, so forwarded headers are ignored by default. Until configured, visitors through one proxy share its rate limit. Restrict access to the backend by network policy when appropriate. DNS, proxy, TLS and firewall were left untouched.

To reload container environment changes on this legacy Compose installation, stop and remove only the stateless web container, then recreate it.

```sh
export PYTHONNOUSERSITE=1
docker-compose stop web
docker-compose rm -f web
docker-compose up -d --no-deps web
```

## Rollback

Retain the previous release tarball, a protected copy of .env and a database dump before upgrading. Tag the current image with a unique rollback tag before rebuilding. For a code rollback stop only worker and web, restore the prior files in the same path with .env intact, restore the prior image tag as baseline:1, remove only the stopped app containers and run docker-compose up -d. For incompatible schema changes first follow OPERATIONS.md. Never use down -v. Recheck HTTP and scheduled jobs. To withdraw the site without touching other services, stop only this Compose project.

## Research installation
After the original schema initializes, follow [BENCHMARK.md](BENCHMARK.md) for the database backup, additive research migrations, bounded job, immutable publication and verification. On Labs these steps have been completed.
