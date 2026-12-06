"""Render the portfolio and public repository docs for a static host."""

import re
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.template.loader import render_to_string
from django.test.utils import override_settings
from django.urls import get_script_prefix, set_script_prefix

from portfolio.github import DocumentationError, GitHubNotFound, document_text, documentation_index
from portfolio.projects import PROJECTS
from portfolio.rendering import render_document
from portfolio.views import navigation_groups


def write_page(target, template, context=None):
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(render_to_string(template, context), encoding="utf-8")


class Command(BaseCommand):
    help = "Build plain HTML, CSS and repository docs into dist/."

    def add_arguments(self, parser):
        parser.add_argument("--base-path", default="", help="URL prefix, for example /billsite on GitHub Pages.")
        parser.add_argument("--offline", action="store_true", help="Build a local preview without fetching docs.")

    def handle(self, *args, base_path, offline, **options):
        prefix = base_path.rstrip("/")
        if not re.fullmatch(r"(?:/[A-Za-z0-9_.-]+)*", prefix) or {".", ".."}.intersection(prefix.split("/")):
            raise CommandError("Use a URL path such as /billsite, or leave --base-path empty.")

        output = settings.BASE_DIR / "dist"
        old_prefix = get_script_prefix()
        try:
            with override_settings(
                ROOT_URLCONF="config.static_urls",
                STATIC_URL=prefix + "/static/",
                STORAGES={"staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}},
                GITHUB_TOKEN="",
                CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}},
            ), TemporaryDirectory(prefix=".pages-build-", dir=settings.BASE_DIR) as work_dir:
                set_script_prefix(prefix or "/")
                staged = Path(work_dir) / "site"
                self.build(staged, offline)
                if output.exists():
                    shutil.rmtree(output)
                staged.rename(output)
        finally:
            set_script_prefix(old_prefix)
        self.stdout.write(f"Built static site in {output}")

    def build(self, output, offline):
        write_page(output / "index.html", "portfolio/home.html", {"projects": PROJECTS.values()})
        write_page(output / "404.html", "404.html")
        shutil.copytree(settings.BASE_DIR / "portfolio" / "static", output / "static")
        (output / ".nojekyll").touch()
        for project in PROJECTS.values():
            if project.get("repository"):
                self.build_docs(output, project, offline)

    def build_docs(self, output, project, offline):
        slug = project["slug"]
        directory = output / "projects" / slug / "docs"
        context = {"project": project, "static_export": True}
        template = "portfolio/docs.html"

        if offline:
            context["error"] = "Repository documentation is skipped in this offline preview."
            write_page(directory / "index.html", template, context)
            return

        try:
            branch, paths = documentation_index(project)
        except GitHubNotFound as error:
            self.stderr.write(f"{slug}: {error}")
            context["error"] = str(error)
            write_page(directory / "index.html", template, context)
            return
        except DocumentationError as error:
            raise CommandError(f"{slug}: {error}") from error

        if not paths:
            write_page(directory / "index.html", template, {**context, "empty": True})
            return

        overview = next((path for path in paths if path.lower() == "readme.md"), paths[0])
        context["groups"] = navigation_groups(paths)
        for path in paths:
            try:
                text = document_text(project, branch, path)
            except DocumentationError as error:
                raise CommandError(f"{slug}/{path}: {error}") from error
            page = {**context, "document": path, "content": render_document(text, project, branch, path, paths)}
            write_page(directory / path / "index.html", template, page)
            if path == overview:
                write_page(directory / "index.html", template, page)
        self.stdout.write(f"{slug}: built {len(paths)} documentation page(s)")
