# b404dev — personal projects

A small Django site for Billy Slade's open-source projects. Server-rendered pages,
plain CSS, no JavaScript build system. Documentation comes from each configured
repository's README and Markdown files under `docs/`.

## Static hosting on GitHub Pages

Build the homepage, styles and public repository docs into `dist/`:

```sh
python manage.py build_static
python -m http.server 8000 --bind 127.0.0.1 --directory dist
```

The preview server only serves files. Django runs during the build and can still
run locally for development. Use `python manage.py build_static --offline` to
preview the design without GitHub access. That preview links back to GitHub from
the docs pages and does not include repository content. Use `--base-path=/billsite`
when publishing under that URL prefix. Leave it empty for a root domain.

On GitHub, set **Settings → Pages → Build and deployment → Source** to
**GitHub Actions**. The included workflow builds and publishes on pushes to
`main`, on manual runs, and daily at 04:23 UTC. It reads the base path from Pages
and fetches public docs without a GitHub API credential. A push to a separate
project repo is picked up at the next rebuild. Run **Publish portfolio** manually
if you need the update sooner. GitHub may delay scheduled runs or disable them
after 60 days of inactivity on a public repository.

If a repository returns a 404, its page links visitors to GitHub. Temporary API
failures stop the build so the previous deployment stays available. Each build
logs which docs it exported. The static site has no Django request logs.

## Run locally

Requires **Python 3.12 or newer**. The macOS system Python 3.9 is too old.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py runserver
```

Visit http://127.0.0.1:8000. No database setup or migrations are needed.
Environment files are examples only; the application does not automatically load
`.env`. Export variables in your shell or configure them in your hosting service.

## Change content

- Edit `portfolio/projects.py` to add projects or change their curated copy.
  Use a unique slug and a trusted GitHub owner/repository. Repositories must be public.
- Edit `portfolio/templates/portfolio/home.html` for the introduction and layout.
- Edit `portfolio/static/portfolio/site.css` for styling.
- Documentation code lives in `portfolio/github.py` and `portfolio/rendering.py`.

The homepage uses decorative terminal illustrations and a screenshot of Abduction.
The homepage does not call GitHub. Documentation is fetched on first access and
cached for 15 minutes, including the file index. Nested folders appear in the sidebar.
Only the root README and `.md` files in `docs/` are included. MDX, executable HTML,
GitHub-specific alerts, and relative links to undocumented Markdown files are not
rendered as extra pages; unsupported file links open on GitHub. Task lists are
displayed as static checkbox symbols.

GitHub failures show a retry page. Large files (>512 KiB), truncated trees, and
repositories with over 1,000 documentation files link visitors back to GitHub.
The optional `GITHUB_TOKEN` environment variable raises public API limits; use a
token with the minimum read permissions. It is never sent to visitors.

## Test

```sh
python manage.py check
python manage.py test
```

Tests mock GitHub; they work offline once packages are installed. They cover safe
rendering, routes, caching, limits, upstream errors, and relative links.

## Read the logs

Logs go to the terminal (stderr), or your host's application log viewer. Every
page request has a generated ID, also returned in the `X-Request-ID` response
header. GitHub and documentation events during that request share the same ID.
Timestamps use the server's local timezone; run production with `TZ=UTC` for consistency.

```text
2026-12-06 17:00:00 INFO    portfolio.github request=3d8a92012a04 github.fetch resource='b404dev/gitm8' cache=miss
2026-12-06 17:00:00 INFO    portfolio.github request=3d8a92012a04 github.fetched resource='b404dev/gitm8' bytes=2100 duration_ms=152 cache_seconds=900
2026-12-06 17:00:01 INFO    portfolio.docs request=3d8a92012a04 docs.rendered project=gitm8 branch='main' document='README.md' pages=5
2026-12-06 17:00:01 INFO    portfolio.request request=3d8a92012a04 request.complete method=GET path='/projects/gitm8/docs/' status=200 duration_ms=640
```

These are illustrative lines, not a claim of a successful live GitHub fetch.
`INFO` shows page timings, upstream requests, and successful document renders.
`WARNING` shows upstream failures, missing documents, and unsuccessful requests.
Use `LOG_LEVEL=DEBUG python manage.py runserver` to also see cache hits and static
requests. Query strings, request bodies, tokens, and authorization headers are not
included in application logs. Request paths and repository document names are logged;
do not put secrets in URLs. Unexpected application errors retain Django tracebacks.

When reporting an issue, send the URL, what you expected, and log lines with the
same request ID. Include any traceback, but redact private information first.

## Host it

Run on a Python host with a TLS reverse proxy. Do not use Django's development
server for public traffic. Example environment and startup commands:

```sh
export DJANGO_SETTINGS_MODULE=config.settings.production
export DJANGO_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(64))')"
export DJANGO_ALLOWED_HOSTS=example.com,www.example.com
python manage.py collectstatic --noinput
python manage.py check --deploy
gunicorn config.wsgi:application --bind 127.0.0.1:8000 --workers 2 --access-logfile -
```

Set a persistent, unique `DJANGO_SECRET_KEY` in the host's secret store rather than
generating a new key at every restart. Configure the proxy to forward only your
domain and to redirect HTTP to HTTPS. If it terminates TLS, set
`DJANGO_TRUST_PROXY=1` **only** when it overwrites `X-Forwarded-Proto` and clients
cannot reach Gunicorn directly. Otherwise leave it unset. Container platforms may
require binding to `0.0.0.0` on their internal port instead of loopback.

WhiteNoise serves collected static assets. Keep `.cache/docs` writable by the app
user and inaccessible to the public; the cache is disposable and needs no backup.
Use edge request limits and sensible worker/time limits at your chosen host.
Production settings enforce HTTPS, secure cookies, a one-hour HSTS policy,
explicit hosts, and generic error pages. HSTS subdomains and preload are disabled
until you deliberately configure your domain for them. Keep dependency security
patches current and run deployment checks after configuration changes.

The Content Security Policy allows local scripts/styles and a short list of
GitHub/badge image hosts. Other remote images will be blocked; explicitly allow
additional trusted image hosts in `portfolio/middleware.py` if needed. No scripts,
iframes, or embedded applications from repository Markdown are permitted.

## Verification in the initial workspace

The system Python is 3.9.6. A bundled Python 3.12 was found and used to create
`.venv`, but package installation is unavailable in this environment. Syntax
checks are possible, but Django tests, a real browser preview, and live GitHub
integration still require the dependencies above. The site has not been deployed.
