# Crestline Tax & Accounting website

A 15-page version of crestlinetax.com that keeps your current design and adds what Google needs.

## What's in this folder

| Folder / file | What it is |
|---|---|
| `public/` | **The finished website. This is what you upload.** |
| `content/` | One file per page, holding its text. Edit these to change wording. |
| `static/` | Styles, script, images and favicon, copied into `public/` as-is. |
| `build.py` | Rebuilds `public/` after you edit anything. Run `python3 build.py`. |

## Before you go live: fill these in

1. **About page** (`content/about.html`): replace the yellow `[EDIT: …]` boxes with your story, title, credentials and bio, and add your photo. The yellow boxes are visible on the page until you replace them.
2. **Stats** on the Home and About pages ("10+ years"): confirm they're accurate, or edit them.
3. **Social profiles**: add your URLs to the `SOCIAL` list near the top of `build.py`. The footer icons appear only once at least one URL is added.

Then run `python3 build.py`.

## How to publish (Cloudflare)

The site runs on Cloudflare's free plan as a Worker named `crestline-tax` (settings in `wrangler.jsonc`). Publish with:

    npx wrangler deploy

This runs `build.py` and uploads `public/`. DNS is also at Cloudflare; the domain itself is still registered at GoDaddy.

- **Contact form**: `worker/index.js` emails each message to sumit@crestlinetax.com from website@crestlinetax.com.
- **Google reviews**: the home page section appears once the `GOOGLE_PLACES_KEY` secret is set on the Worker.
- **www and http** forward to https://crestlinetax.com (Cloudflare redirect rule and "Always Use HTTPS").

## After launch: get found on Google

1. **Google Search Console** (search.google.com/search-console): add crestlinetax.com, verify it, then submit `https://crestlinetax.com/sitemap.xml` under **Sitemaps**. Use **URL Inspection → Request indexing** for the home page.
2. **Google Business Profile** (business.google.com): create or claim the listing for 5600 Roswell Road, Building C, Sandy Springs, GA 30342. Use exactly the same name, address and phone number as the website, add your hours, services and photos, and link to the site. This is what gets you into map results.
3. **Reviews**: ask happy clients for Google reviews.
4. **Bing Webmaster Tools**: import your site from Search Console in one click.
5. **Keep publishing**: add a new guide in `content/resources/` about once a month. Copy an existing article file, change the settings block at the top, add a card for it in `content/resources/index.html`, then rebuild.

## What changed from the old site

- **One page became 15**: Home, About, a Services overview, 6 service pages, Contact (with a form and map), a Resources hub, 2 guides, Privacy and Terms.
- **Search basics added**: page titles and descriptions with your location, sitemap.xml, robots.txt, and canonical URLs.
- **Structured data added**: business, service, FAQ, breadcrumb and article data, so Google understands what you offer.
- **Sharing and branding**: link previews for social sharing, favicons, and a branded 404 page.
- **Images**: 5.3 MB down to about 0.8 MB, with descriptive text on photos.
- **Fonts**: trimmed from 5 font families to 4 (the unused Playfair Display was removed).
- **Navigation**: a Services dropdown with real page links, and empty social links removed.
- **Mobile menu fixed**: it used to open as a narrow box in the middle of the screen. It now opens full-width.

## Deploying (as set up Dec 9, 2026)
- Netlify site: `crestline-tax` (ID 34f3fed5-df83-4734-a142-9b7bf388e5c2), domain crestlinetax.com.
- Tools live in `~/Downloads/crestline-tools` (Node.js 22 + netlify-cli). To redeploy after editing:
  ```
  cd ~/Downloads/crestlinetax-site && python3 build.py
  PATH=~/Downloads/crestline-tools/node-v22.24.0-darwin-arm64/bin:$PATH ~/Downloads/crestline-tools/netlify/node_modules/.bin/netlify deploy --prod --dir public --site 34f3fed5-df83-4734-a142-9b7bf388e5c2
  ```
- The Netlify site is linked to GitHub repo srxcapital/crestline-tax-consulting (branch main). Pushing to main
  makes Netlify run `python3 build.py` and publish `public/` (see netlify.toml), so editing and pushing is enough.
- Netlify form detection was turned on so the Contact form works (Netlify > Forms).
