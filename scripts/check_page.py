"""Check index.html: tags balance, ids are unique, local links and anchors resolve."""

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

VOID = set("area base br col embed hr img input link meta source track wbr".split())


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids, self.links, self.errors, self.stack = set(), [], [], []
        self.feed(text)
        self.close()
        self.errors += [f"<{tag}> is never closed" for tag in self.stack]

    def handle_starttag(self, tag, attrs):
        self.handle_startendtag(tag, attrs)
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        for name, value in attrs:
            if name in ("href", "src"):
                self.links.append(value or "")
            elif name == "id":
                if value in self.ids:
                    self.errors.append(f"duplicate id '{value}'")
                self.ids.add(value)

    def handle_endtag(self, tag):
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        else:
            self.errors.append(f"line {self.getpos()[0]}: unexpected </{tag}>")


def link_error(link, root, ids):
    url = urlsplit(link)
    if url.scheme or url.netloc:
        return None
    if url.path:
        # The site lives under /portfolio/, so a leading slash would leave it.
        if url.path.startswith("/") or not (root / unquote(url.path)).is_file():
            return f"broken local link '{link}'"
    elif url.fragment not in ids:
        return f"'{link}' points at a missing anchor"
    return None


def main():
    root = Path(__file__).resolve().parent.parent
    page = Page((root / "index.html").read_text(encoding="utf-8"))
    css = (root / "styles.css").read_text(encoding="utf-8")
    links = page.links + re.findall(r"url\(\s*['\"]?([^'\")]+)", css)
    errors = page.errors + [link_error(link, root, page.ids) for link in links]
    errors = [error for error in errors if error]
    for error in errors:
        print(error)
    print(f"index.html: {len(links)} links, {len(errors)} problems")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
