# Geralt's World

The PHP site lives in `geralt2/`. The public site at `https://geralt.m1strell.com/` is a static export on Cloudflare Workers.

To update it, start the PHP server from `geralt2/` with `php -S 127.0.0.1:8087`, then run `python export_static.py` from the repository root. Check the generated `static-export/` pages. Deploy with `npx wrangler deploy --assets ./static-export --name geralt-world --compatibility-date 2026-12-27 --routes "geralt.m1strell.com/*"`.

The exporter creates Russian and English pages and copies CSS, JavaScript, and images. Language selection uses separate static paths.
