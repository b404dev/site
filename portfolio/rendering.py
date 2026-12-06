"""Render Markdown, resolve repository links, then sanitize the final HTML."""

import posixpath
from html import escape
from html.parser import HTMLParser
from urllib.parse import quote, unquote, urlsplit, urlunsplit

import markdown
import nh3
from django.urls import reverse
from django.utils.safestring import mark_safe
from markdown.extensions import Extension
from markdown.treeprocessors import Treeprocessor


class TaskLists(Treeprocessor):
    def run(self, root):
        # Work on parsed list items so fenced code examples remain untouched.
        for item in root.iter("li"):
            target = item[0] if len(item) and item[0].tag == "p" else item
            text = target.text or ""
            if text[:4].lower() in ("[x] ", "[ ] "):
                target.text = ("☑ " if text[1].lower() == "x" else "☐ ") + text[4:]


class TaskListExtension(Extension):
    def extendMarkdown(self, md):
        md.treeprocessors.register(TaskLists(md), "task_lists", 15)


class RepositoryLinks(HTMLParser):
    def __init__(self, project, branch, document, paths):
        super().__init__(convert_charrefs=False)
        self.project, self.branch, self.document, self.paths = project, branch, document, paths
        self.output = []

    def resolve(self, value, image=False):
        parsed = urlsplit(value)
        if parsed.scheme or parsed.netloc or not parsed.path:
            return value
        path = posixpath.normpath(posixpath.join(posixpath.dirname(self.document), unquote(parsed.path)))
        if parsed.path.startswith("/"):
            path = posixpath.normpath(unquote(parsed.path).lstrip("/"))
        if path == ".." or path.startswith("../") or "\\" in path:
            return "#"
        if not image and path in self.paths:
            destination = reverse("document", args=[self.project["slug"], path])
        else:
            base = "https://raw.githubusercontent.com/" if image else "https://github.com/"
            middle = "/" if image else "/blob/"
            repository = self.project["owner"] + "/" + self.project["repository"]
            destination = (
                base + repository + middle
                + quote(self.branch, safe="") + "/" + quote(path, safe="/")
            )
        return urlunsplit(("", "", destination, parsed.query, parsed.fragment))

    def handle_starttag(self, tag, attrs):
        rewritten = []
        for name, value in attrs:
            is_link = tag == "a" and name == "href"
            is_image = tag == "img" and name == "src"
            if value is not None and (is_link or is_image):
                value = self.resolve(value, image=tag == "img")
            attribute = " " + name
            if value is not None:
                attribute += '="' + escape(value, quote=True) + '"'
            rewritten.append(attribute)
        self.output.append("<" + tag + "".join(rewritten) + ">")

    def handle_endtag(self, tag):
        self.output.append("</" + tag + ">")

    def handle_data(self, data):
        self.output.append(escape(data))

    def handle_entityref(self, name):
        self.output.append("&" + name + ";")

    def handle_charref(self, name):
        self.output.append("&#" + name + ";")


def render_document(text, project, branch, document, paths):
    html = markdown.markdown(
        text,
        extensions=["tables", "fenced_code", "toc", "sane_lists", TaskListExtension()],
    )
    links = RepositoryLinks(project, branch, document, paths)
    links.feed(html)
    cleaned = nh3.clean(
        "".join(links.output),
        tags={
            "p", "br", "hr", "h1", "h2", "h3", "h4", "h5", "h6",
            "a", "img", "pre", "code", "blockquote", "ul", "ol", "li",
            "strong", "em", "del", "s", "table", "thead", "tbody", "tr",
            "th", "td", "details", "summary",
        },
        attributes={
            "a": {"href", "title"},
            "img": {"src", "alt", "title"},
            "code": {"class"},
            **{tag: {"id"} for tag in ("h1", "h2", "h3", "h4", "h5", "h6")},
        },
        url_schemes={"https", "http", "mailto"},
        clean_content_tags={"script", "style", "iframe", "svg", "math", "object", "template"},
        link_rel="noopener noreferrer",
    )
    # This is the only trusted HTML boundary in the application.
    return mark_safe(cleaned)
