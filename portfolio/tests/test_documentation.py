import base64
import io
from urllib.error import HTTPError, URLError
from unittest.mock import MagicMock, patch

from django.core.cache import cache
from django.test import SimpleTestCase, override_settings

from portfolio.github import (
    MAX_RESPONSE_BYTES, DocumentationError, NoRedirects, api_get,
    document_text, documentation_index, valid_document_path,
)
from portfolio.projects import PROJECTS
from portfolio.rendering import render_document

PROJECT = PROJECTS["gitm8"]
PATHS = ["README.md", "docs/guide.md", "docs/nested/first steps.md"]


@override_settings(CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}})
class GitHubTests(SimpleTestCase):
    def setUp(self):
        cache.clear()

    @patch("portfolio.github.build_opener")
    def test_requests_are_bounded_and_cached(self, opener):
        response = opener.return_value.open.return_value.__enter__.return_value
        response.read.return_value = b'{"default_branch": "main"}'
        self.assertEqual(api_get("b404dev/gitm8")["default_branch"], "main")
        api_get("b404dev/gitm8")
        opener.return_value.open.assert_called_once()
        response.read.assert_called_once_with(MAX_RESPONSE_BYTES + 1)
        self.assertEqual(opener.return_value.open.call_args.kwargs["timeout"], 5)
        self.assertEqual(opener.return_value.open.call_args.args[0].host, "api.github.com")

    @patch("portfolio.github.build_opener")
    def test_oversized_response(self, opener):
        response = opener.return_value.open.return_value.__enter__.return_value
        response.read.return_value = b"x" * (MAX_RESPONSE_BYTES + 1)
        with self.assertRaises(DocumentationError):
            api_get("b404dev/gitm8")

    @patch("portfolio.github.build_opener")
    def test_errors_do_not_leak_upstream_details(self, opener):
        for error in [URLError("private detail"), TimeoutError(), HTTPError("url", 403, "secret", {}, io.BytesIO())]:
            with self.subTest(error=error):
                opener.return_value.open.side_effect = error
                with self.assertRaises(DocumentationError) as caught:
                    api_get("b404dev/gitm8")
                self.assertNotIn("secret", str(caught.exception))
                self.assertNotIn("private detail", str(caught.exception))

    def test_redirects_are_disabled(self):
        self.assertIsNone(NoRedirects().redirect_request(None, None, 302, "", {}, "https://evil.example"))

    @patch("portfolio.github.api_get")
    def test_index_includes_only_readme_and_markdown_docs(self, get):
        get.side_effect = [
            {"default_branch": "release/docs"},
            {"tree": [{"type": "blob", "path": path} for path in PATHS + ["src/README.md", "docs/image.png", "docs/../secret.md"]]},
        ]
        branch, paths = documentation_index(PROJECT)
        self.assertEqual(branch, "release/docs")
        self.assertEqual(paths, PATHS)
        self.assertIn("release%2Fdocs", get.call_args.args[0])

    @patch("portfolio.github.api_get")
    def test_truncated_index_is_not_silently_incomplete(self, get):
        get.side_effect = [{"default_branch": "main"}, {"truncated": True}]
        with self.assertRaises(DocumentationError):
            documentation_index(PROJECT)

    def test_rejects_unsafe_paths(self):
        for path in ["../README.md", "/README.md", "docs/../secret.md", "docs//x.md", "docs\\x.md", "docs/%2e%2e/x.md", "docs/a\x00.md", "README.html"]:
            with self.subTest(path=path):
                self.assertFalse(valid_document_path(path))

    @patch("portfolio.github.api_get")
    def test_document_decoding_and_encoded_path(self, get):
        get.return_value = {"encoding": "base64", "size": 8, "content": base64.b64encode(b"# Hello").decode()}
        self.assertEqual(document_text(PROJECT, "main", "docs/first steps.md"), "# Hello")
        self.assertIn("first%20steps.md?ref=main", get.call_args.args[0])


class RenderingTests(SimpleTestCase):
    def render(self, text, document="README.md"):
        return str(render_document(text, PROJECT, "main", document, PATHS))

    def test_relative_links_images_and_heading_anchors(self):
        html = self.render("# Hello\n[Guide](guide.md#hello)\n![Demo](../assets/demo.png)", "docs/start.md")
        self.assertIn('id="hello"', html)
        self.assertIn('/projects/gitm8/docs/docs/guide.md#hello', html)
        self.assertIn('https://raw.githubusercontent.com/b404dev/gitm8/main/assets/demo.png', html)

    def test_spaces_and_unsupported_files(self):
        html = self.render("[Steps](docs/nested/first%20steps.md) [Source](main.go)")
        self.assertIn('/docs/docs/nested/first%20steps.md', html)
        self.assertIn('https://github.com/b404dev/gitm8/blob/main/main.go', html)

    def test_code_tables_and_task_lists(self):
        html = self.render("```sh\necho hello\n```\n\n| A | B |\n|---|---|\n| 1 | 2 |\n\n- [x] Done\n- [ ] Todo")
        for expected in ["<pre>", "<table>", "☑ Done", "☐ Todo"]:
            self.assertIn(expected, html)

    def test_hostile_html_is_removed(self):
        html = self.render('<script>alert(1)</script><img src="x" onerror="alert(1)"><iframe src="https://evil.example"></iframe><a href="javascript:alert(1)">bad</a><svg onload="alert(1)"></svg>')
        for forbidden in ["<script", "onerror", "onload", "javascript:", "<iframe", "<svg", "alert(1)"]:
            self.assertNotIn(forbidden, html)


class ViewTests(SimpleTestCase):
    def test_home_and_security_headers(self):
        response = self.client.get("/")
        self.assertContains(response, "Small tools.")
        self.assertContains(response, "Read the docs")
        self.assertContains(response, 'href="/projects/ipam/docs/"')
        self.assertContains(response, 'href="https://github.com/b404dev/IPAM"')
        self.assertIn("object-src 'none'", response.headers["Content-Security-Policy"])
        self.assertEqual(response.headers["X-Frame-Options"], "DENY")

    @patch("portfolio.views.documentation_index")
    def test_unknown_projects_never_reach_github(self, index):
        self.assertEqual(self.client.get("/projects/unknown/docs/").status_code, 404)
        index.assert_not_called()

    @patch("portfolio.views.documentation_index", return_value=("main", PATHS))
    @patch("portfolio.views.document_text", return_value="# Getting started")
    def test_readme_and_nested_routes(self, text, index):
        for url in ["/projects/gitm8/docs/", "/projects/gitm8/docs/docs/guide.md"]:
            response = self.client.get(url)
            self.assertContains(response, "Getting started")
            self.assertContains(response, 'aria-current="page"')

    @patch("portfolio.views.documentation_index", return_value=("main", PATHS))
    @patch("portfolio.views.document_text")
    def test_undiscovered_paths_are_not_fetched(self, text, index):
        self.assertEqual(self.client.get("/projects/gitm8/docs/secret.md").status_code, 404)
        text.assert_not_called()

    @patch("portfolio.views.documentation_index", side_effect=DocumentationError("Please try later."))
    def test_github_failure_has_retry_and_repository_link(self, index):
        response = self.client.get("/projects/gitm8/docs/")
        self.assertEqual(response.status_code, 503)
        self.assertContains(response, "Retry", status_code=503)
        self.assertContains(response, PROJECT["url"], status_code=503)

    @patch("portfolio.views.documentation_index", return_value=("main", []))
    def test_empty_repository(self, index):
        self.assertContains(self.client.get("/projects/gitm8/docs/"), "No Markdown documentation found.")

    def test_write_requests_are_rejected(self):
        self.assertEqual(self.client.post("/").status_code, 405)
