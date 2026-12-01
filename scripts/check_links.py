"""Fail if any page links to a file, page or #anchor that does not exist.

Checks every href/src in the site's HTML files, plus the portrait image the
hero script downloads. File names are compared case-sensitively, because
GitHub Pages serves "avatar.PNG" and "avatar.png" as different files.

Run from the repository root:  python3 scripts/check_links.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
pages = {p.name: p.read_text(encoding="utf-8") for p in sorted(ROOT.glob("*.html"))}
ids = {name: re.findall(r'\sid="([^"]+)"', text) for name, text in pages.items()}
files = {p.name for p in ROOT.iterdir() if p.is_file()}

problems = []
for name, text in pages.items():
    for dup in sorted({i for i in ids[name] if ids[name].count(i) > 1}):
        problems.append(f'{name}: id "{dup}" is used more than once; ids must be unique per page')

    targets = re.findall(r'\s(?:href|src)="([^"]+)"', text)
    targets += re.findall(r'const IMAGE_URL = "([^"]+)"', text)
    for target in targets:
        if re.match(r"^(https?:|mailto:)", target) or target in ("#", "./"):
            continue
        path, _, anchor = target.partition("#")
        path = path or name
        if path not in files:
            problems.append(f'{name}: "{target}" points to a file that does not exist '
                            f"(names are case-sensitive on GitHub Pages)")
            continue
        if anchor and anchor not in ids.get(path, []):
            problems.append(f'{name}: "{target}" points to #{anchor}, but {path} has no element with id="{anchor}"')

if problems:
    print("Broken links found. Fix the link or add the missing file/id:")
    print("\n".join(f"  - {p}" for p in problems))
    sys.exit(1)
print(f"OK: all links in {len(pages)} pages resolve.")
