"""The curated portfolio. Add another entry here to feature another repository."""

PROJECTS = {
    "clusterly": {
        "slug": "clusterly",
        "name": "Clusterly",
        "status": "Launch preview",
        "category": "Kubernetes",
        "summary": "View cluster",
        "description": "A Kubernetes console for macOS that uses the kubectl and Helm tools on your Mac.",
        "highlights": (
            "Check node readiness and spot pods that need attention.",
            "Track CPU and memory usage across the cluster and by node.",
            "Browse Helm releases and preview changes before applying them.",
        ),
    },
    "abduction": {
        "slug": "abduction",
        "name": "Abduction",
        "owner": "b404dev",
        "repository": "Abduction",
        "summary": "Read code",
        "description": "A desktop workspace for browsing local Git repositories.",
        "highlights": (
            "Search source, read Markdown, and browse Git history and pull requests.",
            "Add Codex, Claude, or local security scanners as optional tools.",
        ),
        "language": "Go + TypeScript",
        "category": "Developer tools",
        "url": "https://github.com/b404dev/Abduction",
    },
    "gitm8": {
        "slug": "gitm8",
        "name": "gitm8",
        "owner": "b404dev",
        "repository": "gitm8",
        "summary": "Stage changes",
        "description": "A keyboard-driven Git dashboard that uses your existing Git.",
        "highlights": (
            "Review diffs, stage files, and commit with your existing hooks and signing.",
            "Rebase, switch branches, and open pull requests.",
        ),
        "language": "Go",
        "category": "Developer tools",
        "url": "https://github.com/b404dev/gitm8",
    },
    "systemdoc": {
        "slug": "systemdoc",
        "name": "systemdoc",
        "owner": "b404dev",
        "repository": "systemdoc",
        "summary": "Inspect Linux",
        "description": "A terminal dashboard for troubleshooting a Linux host.",
        "highlights": (
            "Inspect services, processes, containers, and pods.",
            "Check ports, disk use, and Sysdig activity.",
        ),
        "language": "Go",
        "category": "Observability",
        "url": "https://github.com/b404dev/systemdoc",
    },
}
