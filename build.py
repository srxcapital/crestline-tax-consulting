#!/usr/bin/env python3
"""Build the Crestline Tax & Accounting website.

Each file in content/ is one page: a JSON settings block at the top, then the
page's main HTML. This script wraps every page in the shared header, footer,
SEO tags and structured data, and writes the finished site to public/.

Usage:  python3 build.py        (wrangler deploy runs this, then uploads public/)
"""
import datetime
import hashlib
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).parent
CONTENT, STATIC, OUT = ROOT / "content", ROOT / "static", ROOT / "public"

SITE = "https://crestlinetax.com"
NAME = "Crestline Tax & Accounting"
PHONE_DISPLAY, PHONE_TEL, PHONE_INTL = "(804) 301-4498", "8043014498", "+1-804-301-4498"
EMAIL = "sumit@crestlinetax.com"
GA_ID = "G-RKVP145DMM"  # Google Analytics measurement ID (G-...); leave empty to turn analytics off
BOOKING = "https://cal.com/crestlinetax/crestline-tax-accounting"
STREET, CITY, REGION, ZIP = "5600 Roswell Road, Building C", "Sandy Springs", "GA", "30342"
# Add your profile URLs here when ready (Google Business Profile, LinkedIn, Facebook...).
# The footer social icons and the "sameAs" structured data use this list.
SOCIAL = {
    "LinkedIn": "https://www.linkedin.com/in/sumitkukreja/",
    "Facebook": "https://www.facebook.com/profile.php?id=61596784694242",
    "Instagram": "https://www.instagram.com/crestlinetax/",
    "X": "https://x.com/crestlinetax",
}

AREA_CITIES = ["Sandy Springs", "Atlanta", "Dunwoody", "Brookhaven", "Roswell", "Alpharetta", "Johns Creek", "Marietta"]

SERVICES = [  # (url slug, menu label)
    ("tax-preparation", "Tax Preparation"),
    ("tax-planning", "Tax Planning"),
    ("business-tax", "Business Tax Services"),
    ("bookkeeping", "Bookkeeping & Accounting"),
    ("business-formation-s-corp", "Business Formation & S-Corp"),
    ("cost-segregation", "Cost Segregation"),
]

def asset(path):
    """File URL with a version tag, so browsers fetch the new copy whenever the file changes."""
    return f"{path}?v={hashlib.md5((STATIC / path.lstrip('/')).read_bytes()).hexdigest()[:8]}"


LOGO = (f'<img src="/assets/images/crestline-logo.webp" alt="{html.escape(NAME)}" width="560" height="150"')


def analytics():
    """Google tag plus our click and form tracking (static/js/analytics.js)."""
    if not GA_ID:
        return ""
    return f"""<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    if (/(^|\\.)crestlinetax\\.com$/.test(location.hostname)) {{ gtag("js", new Date()); gtag("config", "{GA_ID}", {{ allow_google_signals: false, allow_ad_personalization_signals: false }}); }}
  </script>
  <script defer src="{asset("/js/analytics.js")}"></script>"""


FONTS = ("https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,500;"
         "9..40,600;9..40,700&family=Libre+Baskerville:wght@400;700&family=Montserrat:wght@600;700"
         "&family=Poppins:wght@400;500;600;700&display=swap")

ICON = {
    "phone": '<path d="M22 16.92v3a2 2 0 01-2.18 2 19.8 19.8 0 01-8.63-3.07 19.5 19.5 0 01-6-6A19.8 19.8 0 012.12 4.18 2 2 0 014.11 2h3a2 2 0 012 1.72c.13.96.36 1.9.7 2.81a2 2 0 01-.45 2.11L8.09 9.91a16 16 0 006 6l1.27-1.27a2 2 0 012.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0122 16.92z" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2" stroke="currentColor" stroke-width="1.8"/><path d="M3 7l9 7 9-7" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    "pin": '<path d="M12 21s-7-6.2-7-11a7 7 0 1114 0c0 4.8-7 11-7 11z" stroke="currentColor" stroke-width="1.8"/><circle cx="12" cy="10" r="2.5" stroke="currentColor" stroke-width="1.8"/>',
    "cal": '<rect x="3" y="5" width="18" height="16" rx="2" stroke="currentColor" stroke-width="1.8"/><path d="M3 10h18M8 3v4M16 3v4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    "list": '<path d="M8 7h8M8 12h8M8 17h5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><rect x="4" y="3" width="16" height="18" rx="2" stroke="currentColor" stroke-width="1.8"/>',
    "chev": '<path d="M2 4l4 4 4-4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>',
}
SOCIAL_SVG = {
    "Facebook": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M14 9h3V6h-3c-2.2 0-4 1.8-4 4v2H7v3h3v7h3v-7h3l1-3h-4v-2c0-.6.4-1 1-1z"/></svg>',
    "LinkedIn": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M6.5 9H3.5v12h3V9zM5 3.5A1.75 1.75 0 105 7a1.75 1.75 0 000-3.5zM21 15.5c0-2.5-.5-4.5-3.5-4.5-1.4 0-2.3.7-2.7 1.3h-.1V9h-3v12h3v-6.3c0-1.7.4-3.2 2.4-3.2s2 1.8 2 3.3V21h3v-5.5z"/></svg>',
    "X": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/></svg>',
    "Instagram": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg>',
}


def svg(name, cls=""):
    c = f' class="{cls}"' if cls else ""
    box = "0 0 12 12" if name == "chev" else "0 0 24 24"
    return f'<svg{c} viewBox="{box}" fill="none" aria-hidden="true">{ICON[name]}</svg>'


def book_button(label="Book a Consultation", cls="btn btn-primary"):
    return (f'<a class="{cls}" href="{BOOKING}" target="_blank" rel="noopener">'
            f'{svg("cal")}{label}</a>')


def header(nav):
    def link(href, label, key):
        active = ' class="active" aria-current="page"' if nav == key else ""
        return f'<a href="{href}"{active}>{label}</a>'

    svc_items = "".join(f'<a href="/services/{s}/">{html.escape(l)}</a>' for s, l in SERVICES)
    svc_active = " active" if nav == "services" else ""
    return f"""<a class="skip-link" href="#main">Skip to content</a>
<header class="topbar">
  <div class="container navbar">
    <a class="brand" href="/" aria-label="{html.escape(NAME)} home">
      {LOGO} />
    </a>
    <nav class="nav-links" id="navLinks" aria-label="Main">
      {link("/", "Home", "home")}
      {link("/about/", "About Us", "about")}
      <div class="nav-dropdown dd-left">
        <button class="nav-dropdown-toggle{svc_active}" type="button" aria-expanded="false" aria-haspopup="true">
          Services {svg("chev", "chevron")}
        </button>
        <div class="nav-dropdown-menu">
          {svc_items}
          <a class="menu-all" href="/services/">All services →</a>
        </div>
      </div>
      {link("/resources/", "Resources", "resources")}
      {link("/contact/", "Contact", "contact")}
    </nav>
    <div class="nav-actions">
      <a class="phone-link" href="tel:{PHONE_TEL}">{svg("phone")}{PHONE_DISPLAY}</a>
      {book_button()}
      <button class="menu-toggle" id="menuToggle" aria-label="Menu" aria-controls="navLinks" aria-expanded="false">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
      </button>
    </div>
  </div>
</header>"""


SOCIAL_LABEL = {"LinkedIn": "Sumit Kukreja", "Facebook": "Crestline Tax & Accounting"}  # shown instead of an @handle


def social_button(name, url):
    """Brand-colored logo button; the network name and handle are kept for screen readers."""
    handle = html.escape(SOCIAL_LABEL.get(name) or "@" + url.rstrip("/").rsplit("/", 1)[-1])
    return (f'<a class="social-btn social-{name.lower()}" href="{url}" target="_blank" rel="noopener" '
            f'aria-label="{name} {handle}" title="{name}"><span class="social-ico" aria-hidden="true">{SOCIAL_SVG.get(name, "")}</span></a>')


def social_badge(name):
    return f'<span class="social-ico social-{name.lower()}" aria-hidden="true">{SOCIAL_SVG[name]}</span>'


def footer():
    svc_links = "".join(f'<a href="/services/{s}/">{html.escape(l)}</a>' for s, l in SERVICES)
    socials = ""
    if SOCIAL:
        icons = "".join(social_button(n, u) for n, u in SOCIAL.items())
        socials = f'<div class="footer-follow"><h2 class="footer-h">Follow Us</h2><div class="socials">{icons}</div></div>'
    year = datetime.date.today().year
    return f"""<footer>
  <div class="footer-main">
    <div class="container footer-grid">
      <div class="footer-brand">
        {LOGO} loading="lazy" />
      </div>
      <div class="footer-col">
        <h2 class="footer-h">Services</h2>
        {svc_links}
      </div>
      <div class="footer-col">
        <h2 class="footer-h">Company</h2>
        <a href="/about/">About Us</a>
        <a href="/services/">All Services</a>
        <a href="/resources/">Tax Resources</a>
        <a href="/contact/">Contact</a>
        <a href="/areas/">Areas We Serve</a>
        <a href="/areas/atlanta/">Atlanta Tax Help</a>
        <a href="/areas/dunwoody/">Dunwoody Tax Help</a>
        <a href="/areas/roswell/">Roswell Tax Help</a>
        <a href="/areas/alpharetta/">Alpharetta Tax Help</a>
      </div>
      <div class="footer-col">
        <h2 class="footer-h">Contact Us</h2>
        <div class="contact-item">{svg("phone")}<a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></div>
        <div class="contact-item">{svg("mail")}<a href="mailto:{EMAIL}">{EMAIL}</a></div>
        <div class="contact-item">{svg("pin")}<span>{STREET}<br />{CITY}, {REGION}&nbsp;{ZIP}</span></div>
        {socials}
      </div>
    </div>
  </div>
  <div class="footer-bottom">
    <div class="container footer-bottom-inner">
      <div>© {year} {html.escape(NAME)}. All rights reserved.</div>
      <div class="footer-legal">
        <a href="/privacy-policy/">Privacy Policy</a><span class="sep">|</span><a href="/terms-of-service/">Terms of Service</a>
      </div>
    </div>
  </div>
</footer>"""


def mobile_bar(path):
    """Call and Book buttons that stay at the bottom of the screen on phones."""
    if path == "/links/":
        return ""
    return f"""<div class="mobile-bar" role="region" aria-label="Contact Crestline">
  <a class="btn btn-outline" href="tel:{PHONE_TEL}">{svg("phone")}Call</a>
  {book_button("Book free consultation")}
</div>"""


def business_schema():
    data = {
        "@type": "AccountingService",
        "@id": f"{SITE}/#business",
        "name": NAME,
        "url": f"{SITE}/",
        "logo": f"{SITE}/assets/images/crestline-logo.png",
        "image": f"{SITE}/assets/images/og-card.jpg",
        "description": "Tax preparation, tax planning, bookkeeping, business tax, S-Corp and cost "
                       "segregation services for individuals and businesses.",
        "telephone": PHONE_INTL,
        "email": EMAIL,
        "address": {"@type": "PostalAddress", "streetAddress": STREET, "addressLocality": CITY,
                    "addressRegion": REGION, "postalCode": ZIP, "addressCountry": "US"},
        "geo": {"@type": "GeoCoordinates", "latitude": 33.907392, "longitude": -84.3791035},
        "hasMap": "https://www.google.com/maps?cid=2528175526781439753",
        "openingHoursSpecification": [{
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
            "opens": "09:00", "closes": "17:00"}],
        "founder": {"@type": "Person", "name": "Sumit Kukreja", "jobTitle": "Founder",
                    "sameAs": ["https://www.linkedin.com/in/sumitkukreja/"]},
        "areaServed": [{"@type": "City", "name": f"{c}, GA"} for c in AREA_CITIES]
                      + [{"@type": "Country", "name": "United States"}],
        "knowsAbout": [l for _, l in SERVICES],
    }
    if SOCIAL:
        data["sameAs"] = list(SOCIAL.values()) + ["https://www.google.com/maps?cid=2528175526781439753"]
    return data


def faq_schema(body):
    items = []
    for q, a in re.findall(r'<details class="faq">\s*<summary>(.*?)</summary>\s*<div class="faq-a">(.*?)</div>',
                           body, re.S):
        text = lambda s: html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s))).strip()
        items.append({"@type": "Question", "name": text(q),
                      "acceptedAnswer": {"@type": "Answer", "text": text(a)}})
    return {"@type": "FAQPage", "mainEntity": items} if items else None


def breadcrumbs(meta):
    trail = [("Home", "/")] + [tuple(c) for c in meta.get("breadcrumbs", [])] + [(meta["crumb"], meta["path"])]
    links = "".join(
        f'<li><a href="{u}">{html.escape(n)}</a></li>' if i < len(trail) - 1
        else f'<li aria-current="page">{html.escape(n)}</li>'
        for i, (n, u) in enumerate(trail))
    schema = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(trail)]}
    return f'<nav class="breadcrumbs" aria-label="Breadcrumb"><ol>{links}</ol></nav>', schema


def render(meta, body):
    path = meta["path"]
    url = SITE + path
    graph = [business_schema()]
    if path == "/":
        graph.append({"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/", "name": NAME,
                      "publisher": {"@id": f"{SITE}/#business"}})
    if "crumb" in meta:
        crumb_html, crumb_schema = breadcrumbs(meta)
        body = body.replace("{{breadcrumbs}}", crumb_html)
        graph.append(crumb_schema)
    if meta.get("service"):
        graph.append({"@type": "Service", "name": meta["service"], "serviceType": meta["service"],
                      "url": url, "provider": {"@id": f"{SITE}/#business"},
                      "areaServed": {"@type": "Country", "name": "United States"},
                      "description": meta["description"]})
    if meta.get("video"):
        v = meta["video"]
        graph.append({"@type": "VideoObject", "name": v["name"], "description": v["description"],
                      "thumbnailUrl": SITE + v["thumbnail"], "contentUrl": SITE + v["src"],
                      "uploadDate": v["uploadDate"], "duration": v["duration"],
                      "publisher": {"@id": f"{SITE}/#business"}})
    if meta.get("article"):
        graph.append({"@type": "Article", "headline": meta["h1"], "description": meta["description"],
                      "datePublished": meta["date"], "dateModified": meta.get("updated", meta["date"]),
                      "mainEntityOfPage": url, "image": f"{SITE}/assets/images/og-card.jpg",
                      "author": {"@type": "Organization", "name": NAME, "url": f"{SITE}/"},
                      "publisher": {"@id": f"{SITE}/#business"}})

    if "{{sidebar}}" in body:
        others = "".join(f'<li><a href="/services/{s}/">{html.escape(l)}</a></li>'
                         for s, l in SERVICES if f"/services/{s}/" != path)
        body = body.replace("{{sidebar}}", f"""<aside class="sidebar">
  <div class="side-card dark">
    <h2 class="side-h">Talk to a tax professional</h2>
    <p>Book a consultation to review your situation and options.</p>
    {book_button("Book an Appointment")}
    <a class="phone" href="tel:{PHONE_TEL}">or call {PHONE_DISPLAY}</a>
  </div>
  <div class="side-card">
    <h2 class="side-h">Other services</h2>
    <ul>{others}</ul>
  </div>
</aside>""")
    if "{{cta}}" in body:
        body = body.replace("{{cta}}", f"""<section class="mid-cta" style="padding-bottom:64px">
  <div class="container">
    <div class="mid-cta-banner">
      <img class="mid-cta-image" src="/assets/images/cta-desk.jpg" alt="Tax planning documents and laptop on a desk" width="720" height="295" loading="lazy" />
      <div class="mid-cta-copy">
        <div class="section-kicker">Ready to Get Started?</div>
        <h2>Book Your Consultation Today</h2>
        <p>Let's build a strategy that saves you money and gives you peace of mind.</p>
      </div>
      {book_button("Book an Appointment")}
    </div>
  </div>
</section>""")

    body = (body.replace("{{book}}", book_button("Book an Appointment"))
                .replace("{{book_outline}}", book_button("Book an Appointment", "btn btn-outline"))
                .replace("{{phone}}", f'<a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>')
                .replace("{{phone_display}}", PHONE_DISPLAY).replace("{{phone_tel}}", PHONE_TEL)
                .replace("{{email}}", f'<a href="mailto:{EMAIL}">{EMAIL}</a>')
                .replace("{{booking_url}}", BOOKING)
                .replace("{{svg_cal}}", svg("cal")).replace("{{svg_list}}", svg("list"))
                .replace("{{svg_phone}}", svg("phone")).replace("{{svg_mail}}", svg("mail")).replace("{{svg_instagram}}", social_badge("Instagram")).replace("{{svg_x}}", social_badge("X")).replace("{{svg_linkedin}}", social_badge("LinkedIn")).replace("{{svg_facebook}}", social_badge("Facebook")).replace("{{social_row}}", "".join(social_button(n, u) for n, u in SOCIAL.items()))
                .replace("{{svg_pin}}", svg("pin")))

    faq = faq_schema(body)
    if faq:
        graph.append(faq)
    schema = json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=1, ensure_ascii=False)

    title = html.escape(meta["title"])
    desc = html.escape(meta["description"])
    robots = '<meta name="robots" content="noindex, follow" />' if meta.get("noindex") else ""
    canonical = "" if meta.get("noindex") else f'<link rel="canonical" href="{url}" />'
    og_type = "article" if meta.get("article") else "website"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
  <meta name="description" content="{desc}" />
  {canonical}
  {robots}
  <meta property="og:type" content="{og_type}" />
  <meta property="og:site_name" content="{html.escape(NAME)}" />
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{desc}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:image" content="{SITE}/assets/images/og-card.jpg" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta name="twitter:card" content="summary_large_image" />
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png" />
  <link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png" />
  <link rel="apple-touch-icon" href="/apple-touch-icon.png" />
  <meta name="theme-color" content="#15233b" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="{FONTS}" rel="stylesheet" />
  <link rel="stylesheet" href="{asset("/css/styles.css")}" />
  <link rel="stylesheet" href="{asset("/css/pages.css")}" />
  {analytics()}
  <script type="application/ld+json">
{schema}
  </script>
</head>
<body>
{header(meta.get("nav", ""))}
<main id="main">
{body}
</main>
{footer()}
{mobile_bar(path)}
<script src="{asset("/js/main.js")}"></script>
</body>
</html>
"""


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(STATIC, OUT)
    card = OUT / "save-contact.html"
    text = card.read_text(encoding="utf-8").replace("<!--analytics-->", analytics())
    text = re.sub(r'"/?((?:css|js)/[\w.]+)(?:\?v=\w+)?"', lambda m: f'"{asset("/" + m.group(1))}"', text)
    card.write_text(text, encoding="utf-8")
    today = datetime.date.today().isoformat()
    urls = []
    for f in sorted(CONTENT.rglob("*.html")):
        text = f.read_text(encoding="utf-8")
        m = re.match(r"\s*<!--meta\s*(\{.*?\})\s*-->\s*", text, re.S)
        if not m:
            raise SystemExit(f"{f}: missing <!--meta {{...}} --> block")
        meta = json.loads(m.group(1))
        page = render(meta, text[m.end():])
        rel = meta["path"].strip("/")
        dest = OUT / ("404.html" if rel == "404" else f"{rel}/index.html" if rel else "index.html")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(page, encoding="utf-8")
        if not meta.get("noindex") and meta["path"] != "/404":
            urls.append((meta["path"], meta.get("updated", meta.get("date", today)), meta.get("priority", "0.7")))
        print("built", meta["path"])

    urls.sort(key=lambda u: (u[0] != "/", u[0]))
    entries = "".join(f"  <url><loc>{SITE}{p}</loc><lastmod>{d}</lastmod><priority>{pr}</priority></url>\n"
                      for p, d, pr in urls)
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + entries + "</urlset>\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    print(f"\n{len(urls)} pages in sitemap. Publish with: npx wrangler deploy")


if __name__ == "__main__":
    main()
