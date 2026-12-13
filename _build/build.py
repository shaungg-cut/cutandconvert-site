"""Builds the Cut & Convert static pages into the site repo.
Usage: python3 build.py <repo_dir>
"""
import sys, pathlib, hashlib

REPO = pathlib.Path(sys.argv[1])
CSS_V = hashlib.md5((REPO / "style.css").read_bytes()).hexdigest()[:8]
HERE = pathlib.Path(__file__).parent
MARQUEE = (HERE / "marquee.html").read_text().replace('src="logos/', 'src="/logos/')

NAV = [
    ("/local/", "Local Business", "local"),
    ("/ecommerce/", "Ecommerce", "ecommerce"),
    ("/youtube-creative/", "YouTube Creative", "youtube"),
    ("/about/", "About", "about"),
]

def head(title, desc):
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="robots" content="noindex">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/style.css?v={CSS_V}">
</head>
<body>
"""

LOGO = '<a class="logo" href="/" aria-label="Cut &amp; Convert home"><span>Cut</span><span class="amp">&amp;</span><span>Convert</span></a>'

def header(active):
    links = "\n".join(
        f'      <a href="{h}"{" aria-current=\"page\"" if key == active else ""}>{label}</a>'
        for h, label, key in NAV
    )
    return f"""<header class="site-header">
  <div class="wrap">
    {LOGO}
    <nav class="nav" aria-label="Main">
{links}
      <a class="btn btn-ink" href="#contact">Book a free audit</a>
    </nav>
  </div>
</header>
"""

def cta(title, sub, subject):
    return f"""
  <section class="cta-big" id="contact">
    <div class="wrap">
      <h2>{title}</h2>
      <p>{sub}</p>
      <div class="cta-actions">
        <a class="btn btn-coral btn-lg" href="#contact">Get your free audit</a>
        <a class="btn btn-outline btn-lg" href="mailto:shaunmalinao@gmail.com?subject={subject}">Email us directly</a>
      </div>
    </div>
  </section>
"""

FOOTER = f"""
<footer class="site-footer">
  <div class="wrap">
    {LOGO}
    <nav class="footer-nav" aria-label="Footer">
      <a href="/local/">Local Business</a>
      <a href="/ecommerce/">Ecommerce</a>
      <a href="/youtube-creative/">YouTube Creative</a>
      <a href="/about/">About</a>
    </nav>
    <span>Based in San Diego, CA · Working with clients nationwide</span>
  </div>
</footer>
"""

SERVICE = {"bounce": "local", "local": "local", "ecommerce": "ecommerce", "youtube": "youtube"}

def page(path, title, desc, active, body, scripts=""):
    h = head(title, desc)
    if active == "bounce":
        h = h.replace('family=DM+Sans:wght@400;500;600', 'family=DM+Sans:wght@400;500;600&family=Fredoka:wght@500;600;700').replace('<body>', '<body class="theme-bounce">')
        if path == "bounce/index.html":
            import json
            ld = {"@context": "https://schema.org", "@type": "ProfessionalService", "name": "Cut & Convert: Google Ads for Bounce House & Party Rental Businesses",
                  "url": "https://bounce.cutandconvert.com/", "description": desc, "areaServed": "US",
                  "address": {"@type": "PostalAddress", "addressLocality": "San Diego", "addressRegion": "CA", "addressCountry": "US"},
                  "parentOrganization": {"@type": "Organization", "name": "Cut & Convert", "url": "https://cutandconvert.com/"}}
            h = h.replace('<meta name="robots" content="noindex">', '<meta name="robots" content="index, follow, max-image-preview:large">\n  <link rel="canonical" href="https://bounce.cutandconvert.com/">\n  <meta property="og:type" content="website">\n  <meta property="og:title" content="' + title + '">\n  <meta property="og:description" content="' + desc + '">\n  <meta property="og:url" content="https://bounce.cutandconvert.com/">\n  <script type="application/ld+json">' + json.dumps(ld) + '</script>')
    hdr, ftr = header(active), FOOTER
    if active == "bounce":
        logo = LOGO.replace('<a class="logo" href="/" aria-label="Cut &amp; Convert home">', '<span class="logo" aria-label="Cut &amp; Convert">').replace('</span></a>', '</span></span>')
        hdr = f'<header class="site-header lp-header">\n  <div class="wrap">\n    {logo}\n  </div>\n</header>\n'
        ftr = f'\n<footer class="site-footer lp-footer">\n  <div class="wrap">\n    {logo}\n    <nav class="footer-nav" aria-label="Footer"><a href="https://bounce.cutandconvert.com/blog/">Blog</a></nav>\n    <span>Google Ads for bounce house and party rental businesses · Based in San Diego, CA</span>\n  </div>\n</footer>\n'
    html = h + hdr + "\n<main>\n" + body + "\n</main>\n" + ftr + scripts + "\n</body>\n</html>\n"
    import re
    state = {"prev": None, "n": 0}
    def fix(m):
        cls = m.group(1).split()
        if "page-hero" in cls:
            bg = "dark" if "has-photo" in cls else "sand"
        elif "proof" in cls:
            bg = "sand"
        elif "brands" in cls:
            bg = "white"
        elif "how" in cls:
            bg = "dark"
        elif "section" in cls or "cta-big" in cls:
            cls = [c for c in cls if c != "tinted"]
            bg = "sand" if state["prev"] == "white" else "white"
            if bg == "sand":
                cls.append("tinted")
        else:
            bg = state["prev"]
        state["prev"] = bg
        return '<section class="' + " ".join(cls) + '"'
    html = re.sub(r'<section class="([^"]*)"', fix, html)
    svc = SERVICE.get(active)
    if active != "bounce":
        html = html.replace('href="#contact"', f'href="/contact/?service={svc}"' if svc else 'href="/contact/"')
    if active == "bounce":
        # Served from bounce.cutandconvert.com, so point shared links and assets at the main site
        html = re.sub(r'(href|src)="/', r'\1="https://cutandconvert.com/', html)
    out = REPO / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
    print("wrote", out)

for name in ["home", "local", "ecommerce", "youtube", "about", "contact", "thanks", "bounce", "bounce_thanks"]:
    mod = {}
    exec((HERE / f"{name}.py").read_text(), {"MARQUEE": MARQUEE, "cta": cta}, mod)
    page(mod["PATH"], mod["TITLE"], mod["DESC"], mod["ACTIVE"], mod["BODY"], mod.get("SCRIPTS", ""))

# Bounce subdomain blog, sitemap and robots
_blog = {"head": head, "LOGO": LOGO, "REPO": REPO}
exec((HERE / "bounce_blog.py").read_text(), _blog)
_blog["build_bounce_blog"](HERE / "bounce_posts")
