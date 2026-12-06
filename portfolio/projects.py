"""The curated portfolio. Add another entry here to feature another repository."""

PROJECTS = {
    "gitm8": {
        "slug": "gitm8",
        "name": "gitm8",
        "owner": "b404dev",
        "repository": "gitm8",
        "description": (
            "A keyboard-driven Git dashboard for the work you do every day. "
            "It uses the Git installed on your machine, so your existing settings, hooks, and signing still work."
        ),
        "highlights": (
            "Preview changed files and review diffs before staging or committing.",
            "Switch branches, rebase, and browse recent commits from the dashboard.",
            "Open or create pull requests through the GitHub CLI.",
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
        "description": (
            "A terminal dashboard for troubleshooting a single Linux host. "
            "See what’s running, what’s listening, and what’s using storage in one place."
        ),
        "highlights": (
            "Inspect systemd services and running processes alongside Docker containers and single-node Kubernetes pods.",
            "Check listening ports, storage, and Sysdig activity from the same screen.",
            "Review actions before they run.",
        ),
        "language": "Go",
        "category": "Observability",
        "url": "https://github.com/b404dev/systemdoc",
    },
    "abduction": {
        "slug": "abduction",
        "name": "Abduction",
        "owner": "b404dev",
        "repository": "Abduction",
        "description": (
            "A desktop app for exploring and reviewing local Git repositories, "
            "built with Go, TypeScript, and Wails."
        ),
        "highlights": (
            "Switch between repositories, search tracked files, and read highlighted code and rendered Markdown.",
            "Browse Git history, branches, repository statistics, and pull requests.",
            "Chat about the code you’re viewing with Codex or Claude, or run local security scans with optional tools.",
        ),
        "language": "Go + TypeScript",
        "category": "Developer tools",
        "url": "https://github.com/b404dev/Abduction",
    },
    "clusterly": {
        "slug": "clusterly",
        "name": "Clusterly",
        "status": "To be released",
        "category": "Kubernetes",
        "description": (
            "A native macOS console for Kubernetes. It works with the kubectl and Helm tools "
            "already on your Mac and shows the commands it runs."
        ),
        "highlights": (
            "Explore node and pod health with a cluster map, usage charts, and live pod logs.",
            "Open a terminal pointed at the selected cluster and browse Helm releases.",
            "Preview commands and confirm changes before applying them.",
        ),
    },
}
