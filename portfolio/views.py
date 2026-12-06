from itertools import groupby
import logging
from pathlib import PurePosixPath

from django.http import Http404
from django.shortcuts import render
from django.views.decorators.http import require_safe

from .github import DocumentationError, document_text, documentation_index, valid_document_path
from .projects import PROJECTS
from .rendering import render_document

logger = logging.getLogger("portfolio.docs")


def navigation_groups(paths):
    def folder(path):
        return str(PurePosixPath(path).parent)

    groups = []
    for name, files in groupby(sorted(paths, key=lambda path: (folder(path), path)), key=folder):
        entries = [
            {
                "path": path,
                "label": PurePosixPath(path).stem.replace("-", " ").replace("_", " "),
            }
            for path in files
        ]
        groups.append(("Overview" if name == "." else name, entries))
    return groups


@require_safe
def home(request):
    return render(request, "portfolio/home.html", {"projects": PROJECTS.values()})


@require_safe
def documentation(request, slug, document=None):
    project = PROJECTS.get(slug)
    if not project or not project.get("repository") or (document is not None and not valid_document_path(document)):
        logger.warning("docs.rejected project=%r document=%r", slug, document)
        raise Http404
    context = {"project": project, "groups": [], "document": document}
    status = 200
    try:
        branch, paths = documentation_index(project)
        if not paths:
            logger.info("docs.empty project=%s branch=%r", slug, branch)
            context["empty"] = True
        else:
            document = document or next((path for path in paths if path.lower() == "readme.md"), paths[0])
            if document not in paths:
                logger.warning("docs.not_found project=%s document=%r", slug, document)
                raise Http404
            context["document"] = document
            context["groups"] = navigation_groups(paths)
            text = document_text(project, branch, document)
            context["content"] = render_document(text, project, branch, document, paths)
            logger.info("docs.rendered project=%s branch=%r document=%r pages=%s", slug, branch, document, len(paths))
    except DocumentationError as error:
        logger.warning("docs.unavailable project=%s document=%r reason=%s", slug, document, error)
        context["error"] = str(error)
        status = 503
    return render(request, "portfolio/docs.html", context, status=status)
