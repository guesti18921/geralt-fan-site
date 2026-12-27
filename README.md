# Geralt's World

The PHP site lives in `geralt2/`. Cloudflare Workers serves a static export at https://geralt.m1strell.com/.

Run `python export_static.py` from the repository root with PHP CLI and Python 3 on PATH. The exporter renders each template in Russian and English, checks internal page links and copies assets to `static-export/`. It does not need a local PHP server.

Preview with `npx wrangler dev --assets ./static-export --name geralt-world --compatibility-date 2026-12-27 --local`. Check navigation from the root, language switching, gallery and bestiary. Old root links such as `/world.html` and `/gallery.php` redirect to the Russian sections. The language switcher uses explicit paths and a session cookie remembers the language on the homepage.

Publish with `npx wrangler deploy --assets ./static-export --name geralt-world --compatibility-date 2026-12-27 --routes "geralt.m1strell.com/*"`.
