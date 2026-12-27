"""Render the bilingual PHP site for Cloudflare static assets."""
from pathlib import Path
from html.parser import HTMLParser
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "geralt2"
OUTPUT = ROOT / "static-export"
PAGES = ("index", "about", "gallery", "world")
LANGUAGES = ("ru", "en")

# Render the real templates with an isolated PHP session for each invocation.
RENDER = """
session_start();
$_SESSION['lang'] = $argv[1];
session_write_close();
$_SERVER['REQUEST_URI'] = '/' . $argv[2];
require $argv[2];
"""


def path(lang, page):
    return f"/{lang}/" + ("" if page == "index" else page)


def render(lang, page, sessions):
    html = subprocess.run(
        ["php", "-d", f"session.save_path={sessions}", "-r", RENDER,
         lang, f"{page}.php"],
        cwd=SOURCE, check=True, stdout=subprocess.PIPE, encoding="utf-8",
    ).stdout
    if f'<html lang="{lang}">' not in html or "Warning:" in html:
        raise ValueError(f"Failed to render {lang}/{page}")

    # Absolute links work both on the public homepage and under /ru/ and /en/.
    for target in PAGES:
        html = html.replace(f'href="{target}.php', f'href="{path(lang, target)}')
    for target in LANGUAGES:
        html = html.replace(f'href="?lang={target}"', f'href="{path(target, page)}"')
    html = re.sub(r"""(["'])(css|js|images)/""", r"\1/\2/", html)
    return html.replace("</head>", '<link rel="icon" href="data:,">'
                        '<script src="/js/language.js"></script></head>')


class CheckLinks(HTMLParser):
    """Reject broken page links before publishing, including on the root copy."""

    def __init__(self, urls):
        super().__init__()
        self.urls = urls

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return
        href = dict(attrs).get("href", "")
        if href.startswith(("https://", "http://", "#")):
            return
        if href.partition("#")[0] not in self.urls:
            raise ValueError(f"Unresolved site link: {href}")


def build():
    with tempfile.TemporaryDirectory() as sessions:
        pages = {(lang, page): render(lang, page, sessions)
                 for lang in LANGUAGES for page in PAGES}

    urls = {path(lang, page) for lang, page in pages}
    for html in pages.values():
        CheckLinks(urls).feed(html)

    for folder in ("css", "js", "images"):
        shutil.copytree(SOURCE / folder, OUTPUT / folder, dirs_exist_ok=True)
    for (lang, page), html in pages.items():
        dest = OUTPUT / lang / f"{page}.html"
        dest.parent.mkdir(exist_ok=True)
        dest.write_text(html, encoding="utf-8")
    (OUTPUT / "index.html").write_text(pages["ru", "index"], encoding="utf-8")

    redirects = [
        f"/{page}{suffix} {path('ru', page)} 302"
        for page in PAGES for suffix in ("", ".html", ".php")
    ]
    (OUTPUT / "_redirects").write_text("\n".join(redirects) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
