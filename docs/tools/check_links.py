"""Lists every file in the repo that no page links to.

Starts from README.md and ONBOARDING.md, follows every relative link in markdown pages
(markdown links and <img src="..."> tags), and marks each linked file. A link to a folder
covers everything inside it. Every tracked file left unmarked gets printed, grouped by
folder, so each one gets a link from a page or a reason to stay.

Run from anywhere inside the repo:
    python docs/tools/check_links.py
"""
import os
import re
import subprocess
import sys
from collections import defaultdict
from urllib.parse import unquote

LINK = re.compile(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)|<img[^>]*?src=\"([^\"]+)\"", re.IGNORECASE)


def repo_root():
    out = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True)
    return out.stdout.strip()


def tracked_files(root):
    out = subprocess.run(["git", "ls-files"], cwd=root, capture_output=True, text=True, check=True)
    return [line for line in out.stdout.splitlines() if line]


def links_in(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    for m in LINK.finditer(text):
        target = m.group(1) or m.group(2)
        if re.match(r"^[a-z]+:", target, re.IGNORECASE) or target.startswith("#"):
            continue                        # web links, mail links and anchors on the same page
        yield unquote(target.split("#")[0].split("?")[0])


def main():
    root = repo_root()
    files = tracked_files(root)
    linked_files, linked_dirs, broken = set(), set(), []
    queue = ["README.md", "ONBOARDING.md"]
    seen = set()
    while queue:
        page = queue.pop()
        if page in seen:
            continue
        seen.add(page)
        linked_files.add(page)
        for target in links_in(os.path.join(root, page)):
            rel = os.path.normpath(os.path.join(os.path.dirname(page), target)).replace("\\", "/")
            full = os.path.join(root, rel)
            if os.path.isdir(full):
                linked_dirs.add(rel.rstrip("/") + "/")
                readme = rel.rstrip("/") + "/README.md"
                if os.path.isfile(os.path.join(root, readme)):
                    queue.append(readme)
            elif os.path.isfile(full):
                linked_files.add(rel)
                if rel.lower().endswith(".md"):
                    queue.append(rel)
            else:
                broken.append((page, target))

    def covered(path):
        return path in linked_files or any(path.startswith(d) for d in linked_dirs)

    orphans = defaultdict(list)
    for path in files:
        if not covered(path):
            orphans[os.path.dirname(path) or "."].append(os.path.basename(path))

    if broken:
        print(f"Broken links ({len(broken)}):")
        for page, target in broken:
            print(f"  {page} -> {target}")
        print()
    total = sum(len(v) for v in orphans.values())
    print(f"{len(seen)} pages read from README.md and ONBOARDING.md. {total} files have no link to them:")
    for folder in sorted(orphans):
        names = orphans[folder]
        print(f"  {folder}/ ({len(names)}): " + ", ".join(sorted(names)[:8]) + (" ..." if len(names) > 8 else ""))
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
