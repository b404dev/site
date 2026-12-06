# Working on this site

Keep the code human-readable and simple. Prefer Django templates, plain CSS,
small functions, descriptive names, and Django's built-in features. Add a
dependency or abstraction only when it solves a current problem.

## Tests

Maintain a small suite covering the core behaviours: the homepage, documentation
navigation and rendering, GitHub failures/cache, and security boundaries.

- Reuse existing tests. Do not rewrite them to match implementation details.
- Add or change tests for meaningful behaviour changes, security changes, or a
  real bug that needs regression coverage.
- Copy, CSS, logging, and routine refactors do not need new tests unless they
  expose a concrete behaviour or accessibility issue.
- Run the relevant existing checks once after changes. Repeat only after another
  change or a failure that needs investigation.
- Do not grow the suite simply to increase coverage numbers.

## Debugging and logging

Prioritise readable logs that explain what happened. Preserve request IDs and
log useful outcomes, upstream failures, and timings at sensible levels. Keep
cache hits and static request noise at DEBUG. Never log tokens, request bodies,
authorization headers, or query strings. Unexpected errors should retain useful
tracebacks. Document new operational settings in README.md.

## Security

Only fetch configured GitHub repositories through the fixed API host. Keep
outbound limits and redirect blocking. Render repository Markdown through the
sanitizer before marking it safe. Preserve template escaping and production
settings checks. Do not add public admin, login, or upload endpoints without an
explicit need.
