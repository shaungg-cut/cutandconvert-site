# Builds the bounce subdomain's SEO files and blog. Exec'd from build.py with head, LOGO, REPO in scope.
import json, re, html as H
import markdown as MD
from pathlib import Path

BASE = "https://bounce.cutandconvert.com"
MAIN = "https://cutandconvert.com"
POSTS_DIR = Path(__file__).parent / "bounce_posts" if "__file__" in globals() else None

def load_posts(d):
    posts = []
    for f in sorted(d.glob("20[0-9][0-9]-*.md"), reverse=True):
        meta_raw, body = f.read_text().split("\n---\n", 1)
        meta = dict(l.split(": ", 1) for l in meta_raw.strip().splitlines())
        slug = f.stem[11:]
        body_html = MD.markdown(body, extensions=["extra", "sane_lists"])
        words = len(re.sub("<[^>]+>", " ", body_html).split())
        posts.append({**meta, "slug": slug, "html": body_html, "mins": max(1, round(words / 220))})
    return posts

def nice_date(d):
    import datetime
    return datetime.date.fromisoformat(d).strftime("%B %-d, %Y")

def seo_head(title, desc, canonical, og_type="website", ld=None):
    h = head(title, desc)
    h = h.replace('family=DM+Sans:wght@400;500;600', 'family=DM+Sans:wght@400;500;600&family=Fredoka:wght@500;600;700')
    h = h.replace('<meta name="robots" content="noindex">', f'''<meta name="robots" content="index, follow, max-image-preview:large">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="{og_type}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:site_name" content="Cut &amp; Convert">
  <meta name="twitter:card" content="summary_large_image">''')
    if ld:
        h = h.replace("</head>", '  <script type="application/ld+json">' + json.dumps(ld) + "</script>\n</head>")
    h = h.replace('<body>', '<body class="theme-bounce">')
    return re.sub(r'(href|src)="/', r'\1="' + MAIN + '/', h)

LOGO_SPAN = '<span>Cut</span><span class="amp">&amp;</span><span>Convert</span>'
BLOG_HEADER = f'''<header class="site-header lp-header blog-header">
  <div class="wrap">
    <a class="logo" href="{BASE}/" aria-label="Cut &amp; Convert for party rental businesses">{LOGO_SPAN}</a>
    <nav class="nav" aria-label="Main">
      <a href="{BASE}/blog/">Blog</a>
      <a class="btn btn-coral" href="{BASE}/#contact">Get more bookings</a>
    </nav>
  </div>
</header>
'''
BLOG_FOOTER = f'''
<footer class="site-footer lp-footer">
  <div class="wrap">
    <a class="logo" href="{BASE}/">{LOGO_SPAN}</a>
    <nav class="footer-nav" aria-label="Footer"><a href="{BASE}/">Google Ads for rental businesses</a><a href="{BASE}/blog/">Blog</a></nav>
    <span>Based in San Diego, CA</span>
  </div>
</footer>
</body>
</html>
'''
CTA = f'''  <section class="cta-big bh-post-cta">
    <div class="wrap">
      <h2>Want more weekends <em>booked</em>?</h2>
      <p>We set up and run Google Ads for bounce house and party rental businesses, so parents in your area find you first.</p>
      <div class="cta-actions"><a class="btn btn-coral btn-lg" href="{BASE}/#contact">Get more bookings</a></div>
      <p class="bh-reassure">Free 15-minute call. We handle the setup.</p>
    </div>
  </section>
'''

def write(rel, html):
    out = REPO / "bounce" / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
    print("wrote", out)

def build_bounce_blog(posts_dir):
    posts = load_posts(posts_dir)
    org = {"@type": "Organization", "name": "Cut & Convert", "url": MAIN}
    for p in posts:
        url = f"{BASE}/blog/{p['slug']}/"
        ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"], "description": p["description"],
              "datePublished": p["date"], "dateModified": p.get("updated", p["date"]), "mainEntityOfPage": url,
              "author": {"@type": "Person", "name": "Shaun Malinao", "url": f"{MAIN}/about/"}, "publisher": org}
        body = f'''<main>
  <article class="post">
    <header class="post-head">
      <div class="wrap narrow">
        <a class="post-back" href="{BASE}/blog/">← All articles</a>
        <h1>{H.escape(p["title"])}</h1>
        <p class="post-meta">By Shaun Malinao · <time datetime="{p["date"]}">{nice_date(p["date"])}</time> · {p["mins"]} min read</p>
      </div>
    </header>
    <div class="wrap narrow post-body">
{p["html"]}
      <aside class="post-author">
        <p class="post-author-name">About the author</p>
        <p><strong>Shaun Malinao</strong> is the founder of Cut &amp; Convert and has spent 10+ years running Google and YouTube ads, from national brands to local businesses. <a href="{MAIN}/about/">More about Shaun</a>.</p>
        <p class="post-how">How this article was made: drafted with help from AI, then fact-checked and edited by Shaun before publishing.</p>
      </aside>
    </div>
  </article>
{CTA}</main>'''
        write(f"blog/{p['slug']}/index.html", seo_head(H.escape(p["title"]) + " | Cut &amp; Convert", H.escape(p["description"]), url, "article", ld) + BLOG_HEADER + body + BLOG_FOOTER)
    cards = "\n".join(f'''      <a class="post-card" href="{BASE}/blog/{p['slug']}/">
        <p class="post-meta"><time datetime="{p["date"]}">{nice_date(p["date"])}</time> · {p["mins"]} min read</p>
        <h2>{H.escape(p["title"])}</h2>
        <p class="muted">{H.escape(p["description"])}</p>
        <span class="post-more">Read article →</span>
      </a>''' for p in posts)
    idx = f'''<main>
  <section class="page-hero bh-hero blog-hero">
    <div class="wrap">
      <span class="pill">Blog</span>
      <h1>Grow your <span class="bh-hl">rental business.</span></h1>
      <p class="lede">Practical marketing tips for bounce house and party rental owners: Google Ads, your Google listing, reviews and booking more weekends.</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap post-grid">
{cards}
    </div>
  </section>
{CTA}</main>'''
    write("blog/index.html", seo_head("Bounce House &amp; Party Rental Marketing Blog | Cut &amp; Convert",
          "Marketing tips for bounce house and party rental businesses: Google Ads, Google Business Profile, reviews and getting more bookings.", f"{BASE}/blog/") + BLOG_HEADER + idx + BLOG_FOOTER)
    urls = [(f"{BASE}/", posts[0]["date"] if posts else None), (f"{BASE}/blog/", posts[0]["date"] if posts else None)] + [(f"{BASE}/blog/{p['slug']}/", p.get("updated", p["date"])) for p in posts]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f"  <url><loc>{u}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>\n" for u, d in urls) + "</urlset>\n"
    write("sitemap.xml", sm)
    write("robots.txt", f"User-agent: *\nDisallow: /thanks/\n\nSitemap: {BASE}/sitemap.xml\n")
    return posts
