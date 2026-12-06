"""Bounded, read-only GitHub access for the configured portfolio projects."""

import base64
import binascii
import hashlib
import json
import logging
import socket
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import HTTPRedirectHandler, Request, build_opener

from django.conf import settings
from django.core.cache import cache

MAX_RESPONSE_BYTES = 4 * 1024 * 1024
MAX_DOCUMENT_BYTES = 512 * 1024
logger = logging.getLogger("portfolio.github")


class DocumentationError(Exception):
    """A public-safe error; never include credentials or upstream response bodies."""


class GitHubNotFound(DocumentationError):
    """GitHub returned 404 for this resource."""


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        return None


def api_get(path):
    # Callers construct paths from trusted project configuration and encoded segments.
    url = "https://api.github.com/repos/" + path
    key = "github:" + hashlib.sha256(url.encode()).hexdigest()
    cached = cache.get(key)
    if cached is not None:
        logger.debug("github.cache_hit resource=%r", path)
        return cached
    logger.info("github.fetch resource=%r cache=miss", path)
    started = time.monotonic()
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "b404dev-portfolio"}
    if settings.GITHUB_TOKEN:
        headers["Authorization"] = "Bearer " + settings.GITHUB_TOKEN
    request = Request(url, headers=headers)
    try:
        with build_opener(NoRedirects).open(request, timeout=5) as response:
            body = response.read(MAX_RESPONSE_BYTES + 1)
        if len(body) > MAX_RESPONSE_BYTES:
            raise DocumentationError("This repository response is too large to display here.")
        result = json.loads(body)
        if not isinstance(result, dict):
            raise DocumentationError("GitHub returned an unexpected response. Please try again.")
    except HTTPError as error:
        logger.warning("github.failed resource=%r status=%s duration_ms=%.0f", path, error.code, (time.monotonic() - started) * 1000)
        message = "GitHub is temporarily unavailable. Please try again shortly."
        if error.code in (403, 429):
            message = "GitHub’s request limit was reached. Please try again later."
        elif error.code == 404:
            raise GitHubNotFound("The repository or document could not be found on GitHub.") from None
        raise DocumentationError(message) from None
    except (URLError, socket.timeout, OSError, ValueError) as error:
        logger.warning("github.failed resource=%r reason=%s duration_ms=%.0f", path, type(error).__name__, (time.monotonic() - started) * 1000)
        raise DocumentationError("Could not reach GitHub. Please try again shortly.") from None
    cache.set(key, result, 900)
    logger.info("github.fetched resource=%r bytes=%s duration_ms=%.0f cache_seconds=900", path, len(body), (time.monotonic() - started) * 1000)
    return result


def valid_document_path(path):
    parts = path.split("/")
    return (
        bool(path)
        and not any(part in ("", ".", "..") for part in parts)
        and not any(char in path for char in ("\\", "\x00", "%"))
        and path.lower().endswith(".md")
    )


def documentation_index(project):
    repository = project["owner"] + "/" + project["repository"]
    metadata = api_get(repository)
    branch = metadata.get("default_branch")
    if not isinstance(branch, str) or not branch:
        raise DocumentationError("GitHub did not provide a default branch.")
    tree = api_get(repository + "/git/trees/" + quote(branch, safe="") + "?recursive=1")
    if tree.get("truncated"):
        raise DocumentationError("This repository is too large to index here. Please browse it on GitHub.")
    paths = sorted(
        item["path"] for item in tree.get("tree", [])
        if item.get("type") == "blob" and valid_document_path(item.get("path", ""))
        and (item["path"].lower() == "readme.md" or item["path"].startswith("docs/"))
    )
    if len(paths) > 1000:
        raise DocumentationError("This repository has too many documentation pages to display here.")
    return branch, paths


def document_text(project, branch, path):
    if not valid_document_path(path):
        raise DocumentationError("Invalid documentation path.")
    repository = project["owner"] + "/" + project["repository"]
    result = api_get(repository + "/contents/" + quote(path, safe="/") + "?ref=" + quote(branch, safe=""))
    if not isinstance(result, dict) or result.get("encoding") != "base64" or result.get("size", 0) > MAX_DOCUMENT_BYTES:
        raise DocumentationError("This document is too large or cannot be displayed here.")
    try:
        decoded = base64.b64decode(result["content"], validate=False)
        if len(decoded) > MAX_DOCUMENT_BYTES:
            raise DocumentationError("This document is too large to display here.")
        return decoded.decode("utf-8")
    except (KeyError, UnicodeDecodeError, binascii.Error):
        raise DocumentationError("This document could not be read as Markdown.") from None
