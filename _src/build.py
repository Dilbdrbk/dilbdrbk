#!/usr/bin/env python3
"""Build dilbdrbk.com.np from the sources in _src/.

    python _src/build.py

Reads _src/site.json (identity, contact, profiles), _src/faq.json,
_src/pages/*.html (page bodies) and _src/posts/*.md or *.html (blog posts),
then writes the static site into the repo root: one index.html per page,
404.html, sitemap.xml, robots.txt and llms.txt. GitHub Pages ignores _src/
because the folder name starts with an underscore.

Markdown posts are converted by _src/mdpost.py. Their [[tool:x]] and
[[chart:x]] lines insert _src/blocks/tool-x.html and chart-x.html; post images
live in assets/img/blog/ and are made by `python _src/make_images.py --blog`.
"""
from __future__ import annotations

import datetime
import hashlib
import html
import json
import pathlib
import re
import sys
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "_src"
sys.path.insert(0, str(SRC))
sys.dont_write_bytecode = True  # keep _src/ free of __pycache__
import mdpost  # noqa: E402  (lives next to this file)

BLOCKS = SRC / "blocks"
BLOG_IMG = "/assets/img/blog"
SITE = json.loads((SRC / "site.json").read_text(encoding="utf-8"))
FAQ = json.loads((SRC / "faq.json").read_text(encoding="utf-8"))
SEO_EXPERT_FAQ = json.loads((SRC / "faq-seo-expert.json").read_text(encoding="utf-8"))
SEO_EXPERT_SERVICES = json.loads((SRC / "services-seo-expert.json").read_text(encoding="utf-8"))
GLOSSARY = json.loads((SRC / "glossary.json").read_text(encoding="utf-8"))
RESUME = json.loads((SRC / "resume.json").read_text(encoding="utf-8"))
RESUME_PDF = "/assets/dil-bahadur-bk-resume.pdf"  # made by _src/make_resume_pdf.py
BASE = SITE["url"].rstrip("/")
PERSON_ID = f"{BASE}/#person"
PORTRAIT = "/assets/img/dil-bahadur-bk.jpg"
HERO_PORTRAIT = "/assets/img/dil-bahadur-bk-portrait.webp"
OG_IMAGE = "/assets/img/og-dil-bahadur-bk.jpg"
KEYWORDS = "Dil Bahadur B.K., Semantic SEO Specialist, SEO Specialist, Semantic SEO, Entity SEO, Topical Authority, Technical SEO, Local SEO, Nepal"

NAV = [
    ("/seo-expert-in-nepal/", "SEO Expert"),
    ("/expertise/", "Expertise"),
    ("/how-search-works/", "How Search Works"),
    ("/resume/", "Resume"),
    ("/industries/", "Industries"),
    ("/about/", "About"),
    ("/blog/", "Blog"),
    ("/tools/", "Tools"),
    ("/checklists/", "Checklists"),
    ("/games/", "Games"),
]

# The header menu: three dropdown groups, then direct links. The footer keeps the flat NAV list.
NAV_MENU = [
    ("/seo-expert-in-nepal/", "SEO Expert"),
    ("About", [("/about/", "About Me"), ("/expertise/", "Expertise"), ("/industries/", "Industries"),
               ("/resume/", "Resume"), ("/profiles/", "Profiles"), ("/editorial-policy/", "Editorial Policy")]),
    ("Resources", [("/blog/", "Blog"), ("/videos/", "Videos"), ("/how-search-works/", "How Search Works"),
                   ("/checklists/", "Checklists"), ("/tools/", "Tools"), ("/games/", "Games")]),
    ("/case-studies/", "Case Studies"),
    ("/contact/", "Contact"),
]
PHONE_ICON = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6'
              'l2.2-2.2a1 1 0 0 1 1-.25c1.1.37 2.3.57 3.6.57a1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1'
              'h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg>')
CHAT_ICON = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M21 11.5a8.5 8.5 0 0 1-12.3 7.6'
             'L3.5 20.5l1.4-4.9A8.5 8.5 0 1 1 21 11.5Z"/></svg>')

# Every page: where it lives, its body file and its search snippet.
# `updated` feeds sitemap lastmod; bump it when a page's content changes.
# The header, footer and Person schema sit on every page. Bump this when they change so the
# sitemap lastmod stays accurate for pages whose own content did not change.
LAYOUT_UPDATED = "2026-12-14"

PAGES = [
    dict(path="/", body="home.html", crumb="Home", updated="2026-12-17", kind="home",
         title="Semantic SEO Specialist in Nepal | Dil Bahadur B.K.",
         description="Dil Bahadur B.K., a semantic SEO specialist in Nepal, earns Google rankings, AI Overview mentions and LLM citations through entity maps and technical SEO."),
    dict(path="/seo-expert-in-nepal/", body="seo-expert-in-nepal.html", crumb="SEO Expert in Nepal", updated="2027-01-02", kind="page",
         css=["/assets/css/seo-expert.css"], service="SEO Expert in Nepal", published="2026-12-31",
         title="SEO Expert in Nepal | Best SEO Expert in Nepal | Dil Bahadur B.K.",
         description="Hire Dil Bahadur B.K., a results-focused SEO expert in Nepal with proven #1 Google rankings, tested strategies, clear NPR prices and a free SEO audit.",
         summary="Dil Bahadur B.K. is an SEO expert in Nepal who earns Google rankings and AI citations through semantic, technical and local SEO."),
    dict(path="/about/", body="about.html", crumb="About", updated="2027-01-01", kind="profile",
         title="About Dil Bahadur B.K. | From Link Building to Semantic SEO",
         description="Dil Bahadur B.K. started in link building in December 2023 and moved into entity-based SEO, topical authority and AI search. Read the full story."),
    dict(path="/expertise/", body="expertise.html", crumb="Expertise", updated="2027-01-01", kind="page",
         title="SEO Expertise: Semantic, Local & AI Search | Dil Bahadur B.K.",
         description="Twelve areas of SEO expertise: semantic and entity SEO, topical maps, technical, on-page, local and off-page SEO, programmatic SEO, GEO, AEO and Reddit SEO."),
    dict(path="/how-search-works/", body="how-search-works.html", crumb="How Search Works", updated="2026-10-25", kind="guide",
         title="How Search Works: Ranking & AI Answers | Dil Bahadur B.K.",
         description="How a page is crawled, understood and ranked, how AI search composes an answer, how an entity becomes a topical map, and how I test SEO ideas."),
    # Employer names appear only in the body of the Resume page, never in its
    # title, description, schema or llms.txt summary.
    dict(path="/resume/", body="resume.html", crumb="Resume", updated="2026-11-26", kind="page",
         title="Dil Bahadur B.K. Resume: SEO Career, Skills & Tools",
         description="The resume of Dil Bahadur B.K. lists six SEO roles since 2023, skills, tools, 25+ industries and education, with a PDF to download.",
         summary="Resume: SEO career since December 2023, from link building to semantic SEO specialist; skills, tools, industries and education, with a PDF to download."),
    dict(path="/industries/", body="industries.html", crumb="Industries", updated="2027-01-01", kind="page",
         title="Industries: Local, Nationwide & E-commerce SEO | Dil Bahadur B.K.",
         description="SEO across 25+ industries: current e-commerce and B2B projects, local services such as plumbing and HVAC, and nationwide niches such as SaaS and finance."),
    dict(path="/blog/", body="blog.html", crumb="Blog", updated="2026-11-25", kind="blog",
         title="SEO Blog | Dil Bahadur B.K.",
         description="Dil Bahadur B.K. writes about semantic SEO, topical authority, entity SEO and AI search, with named sources and free tools in the guides."),
    dict(path="/profiles/", body="profiles.html", crumb="Profiles", updated="2026-11-25", kind="page",
         title="Dil Bahadur B.K. Online: LinkedIn, GitHub & Other Profiles",
         description="Every official profile of Dil Bahadur B.K. in one place, such as LinkedIn and GitHub, so you can confirm which accounts are real."),
    dict(path="/contact/", body="contact.html", crumb="Contact", updated="2027-01-01", kind="contact",
         title="Contact Dil Bahadur B.K. | Hire for SEO Projects",
         description="Contact Dil Bahadur B.K. by email, phone or LinkedIn to discuss an SEO project. Based in Nepal (NPT, UTC+5:45)."),
    dict(path="/tools/", body="tools.html", crumb="Tools", updated="2026-11-03", kind="page",
         title="Free SEO Tools | Dil Bahadur B.K.",
         description="Free SEO tools run in your browser with no sign-up and no data sent, starting with a SERP snippet preview that checks titles and meta descriptions."),
    dict(path="/tools/serp-snippet-preview/", body="serp-snippet-preview.html", crumb="SERP Snippet Preview", updated="2026-11-03", kind="page", trail=[("Tools", "/tools/")],
         title="Free SERP Snippet Preview Tool | Dil Bahadur B.K.",
         description="The SERP snippet preview tool shows your title and meta description as Google displays them on desktop and mobile, with pixel meters and cut-off marks."),
    dict(path="/checklists/", body="checklists.html", crumb="Checklists", updated="2026-11-01", kind="page",
         title="Free SEO Checklists | Dil Bahadur B.K.",
         description="Free SEO checklists turn audits into tickable steps, starting with a 56-point SEO audit checklist for technical, on-page, local and AI search."),
    dict(path="/seo-audit-checklist/", body="seo-audit-checklist.html", crumb="SEO Audit Checklist", updated="2026-10-31", kind="page",
         title="SEO Audit Checklist: 56 Checks | Dil Bahadur B.K.",
         description="An SEO audit checklist of 56 checks covers technical SEO, on-page, content, local, off-page and AI search, so you find and fix what blocks rankings."),
    dict(path="/case-studies/", body="case-studies.html", crumb="Case Studies", updated="2027-01-01", kind="page",
         title="SEO Case Studies: Before and After | Dil Bahadur B.K.",
         description="SEO case studies from real client sites: a page rewrite that reached #1 and 16 months of traffic through Google updates, each with its method and data."),
    dict(path="/case-studies/google-core-and-spam-updates/", body="case-study-google-updates.html",
         crumb="Google Updates", updated="2026-12-02", kind="guide",
         trail=[("Case Studies", "/case-studies/")],
         og_image="/assets/img/blog/case-study-google-updates.jpg",
         og_image_alt="Case study: a US closet and storage brand's Google clicks per day through 9 core and spam updates, ending with its best month.",
         title="Google Core and Spam Update Case Study | Dil Bahadur B.K.",
         description="A US closet and storage brand kept its Google clicks through 9 core and spam updates in 16 months, with monthly technical audits and update monitoring."),
    dict(path="/case-studies/diesel-turbocharger-collection-page/", body="case-study-turbocharger-collection.html",
         crumb="Turbocharger Collection Page", updated="2026-11-22", kind="guide",
         trail=[("Case Studies", "/case-studies/")],
         og_image="/assets/img/blog/case-study-turbocharger-collection.jpg",
         og_image_alt="Case study: a diesel turbocharger collection page moved from around position 20 to #1 on US Google, with AI Overview citations.",
         title="Collection Page SEO Case Study | Dil Bahadur B.K.",
         description="A diesel parts store's turbocharger page went from position 20 to #1 on US Google, with AI Overview citations, after an intro rewritten as triples."),
    dict(path="/videos/", body="videos.html", crumb="Videos", updated="2026-12-23", kind="page", videos=True,
         og_image="/assets/img/videos/one-minute-seo-fixes-12-how-a-machine-reads-your-page.jpg",
         og_image_alt="One-Minute SEO Fixes episode 12: how a machine reads your page, in five NLP steps.",
         title="SEO Videos: One-Minute SEO Fixes | Dil Bahadur B.K.",
         description="One-Minute SEO Fixes is a short video series: each episode shows one SEO, entity or AI search fix in under a minute, with the source it comes from."),
    # Semantic SEO Games: the same scripts as the standalone repo Dilbdrbk/semantic-seo-games.
    dict(path="/games/", body="games.html", crumb="Games", updated="2026-12-14", kind="page", css=["/assets/css/games.css"],
         title="Semantic SEO Games: Beginner to Pro | Dil Bahadur B.K.",
         description="Free semantic SEO games teach entities, attributes, triples and search intent one level at a time, with a source behind every answer. No sign-up needed."),
    dict(path="/games/entity-or-keyword/", body="game-entity-or-keyword.html", crumb="Entity or Keyword?", updated="2026-12-14", kind="page",
         trail=[("Games", "/games/")], css=["/assets/css/games.css"],
         title="Entity or Keyword? Semantic SEO Game | Dil Bahadur B.K.",
         description="Sort 12 cards into entities, attributes and search phrases in this free semantic SEO game, with a Wikidata ID behind every answer."),
    dict(path="/games/glossary-match/", body="game-glossary-match.html", crumb="Glossary Match", updated="2026-12-14", kind="page",
         trail=[("Games", "/games/")], css=["/assets/css/games.css"],
         title="Glossary Match: Semantic SEO Terms | Dil Bahadur B.K.",
         description="Match 12 semantic SEO terms, such as entity, triple, Knowledge Graph and sameAs, to their meanings in a free game with a source for each definition."),
    dict(path="/games/triple-builder/", body="game-triple-builder.html", crumb="Triple Builder", updated="2026-12-14", kind="page",
         trail=[("Games", "/games/")], css=["/assets/css/games.css"],
         title="Triple Builder: Knowledge Graph Game | Dil Bahadur B.K.",
         description="Turn plain sentences into subject, predicate and object triples, the way a knowledge graph stores facts, in a free game sourced from Wikidata."),
    dict(path="/editorial-policy/", body="editorial-policy.html", crumb="Editorial Policy", updated="2026-10-29", kind="page",
         title="Editorial Policy: How SEO Guides Are Checked | Dil Bahadur B.K.",
         description="How Dil Bahadur B.K. researches, fact-checks and updates every SEO guide: a six-tier source hierarchy, claim-by-claim checks, AI use and corrections."),
    dict(path="/privacy-policy/", body="privacy-policy.html", crumb="Privacy Policy", updated="2026-12-14", kind="page",
         title="Privacy Policy: No Cookies, No Tracking | Dil Bahadur B.K.",
         description="The privacy policy of dilbdrbk.com.np: no cookies, no analytics and no stored form data, plus what Cloudflare, GitHub Pages and Google Fonts process."),
]

# The dbk. wordmark, made by make_images.py at 3x its 24 px display height.
def asset(path: str) -> str:
    """Path plus a short content hash, so browsers refetch the file whenever it changes."""
    digest = hashlib.md5((ROOT / path.lstrip("/")).read_bytes()).hexdigest()[:8]
    return f"{path}?v={digest}"


LOGO_IMG = f'<img class="brand-logo" src="{asset("/assets/img/logo-dbk.webp")}" width="63" height="24" alt="Dil Bahadur B.K., home">'


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def absolute(path: str) -> str:
    return BASE + path


def human_date(iso: str) -> str:
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%B')} {d.year}"


# ---------------------------------------------------------------- schema.org

def person_node() -> dict:
    node = {
        "@type": "Person",
        "@id": PERSON_ID,
        "name": SITE["name"],
        # Name spellings only; role titles live in jobTitle and knowsAbout.
        "alternateName": SITE["alternateNames"],
        "givenName": SITE["givenName"],
        "familyName": SITE["familyName"],
        "jobTitle": SITE["jobTitle"],
        "description": "Semantic SEO specialist in Nepal who drives organic traffic and leads through topical authority and entity-based, technical and local SEO.",
        "url": BASE + "/",
        "mainEntityOfPage": absolute("/about/"),
        "image": {"@type": "ImageObject", "url": absolute(PORTRAIT), "width": 480, "height": 480},
        "email": "mailto:" + SITE["email"],
        "telephone": SITE["phoneHref"],
        "address": {"@type": "PostalAddress", "addressCountry": SITE["country"]},
        "nationality": {"@type": "Country", "name": SITE["countryName"]},
        "hasOccupation": {
            "@type": "Occupation",
            "name": SITE["jobTitle"],
            "occupationLocation": {"@type": "Country", "name": SITE["countryName"]},
            "skills": ", ".join(SITE["knowsAbout"]),
        },
        "alumniOf": [{"@type": e.get("type", "EducationalOrganization"), "name": e["name"]} for e in SITE["education"]],
        "hasCredential": [
            {
                "@type": "EducationalOccupationalCredential",
                "name": e["credential"],
                "credentialCategory": "diploma" if "Diploma" in e["credential"] else "certificate",
                "recognizedBy": {"@type": e.get("type", "EducationalOrganization"), "name": e["name"]},
            }
            for e in SITE["education"]
        ],
        "knowsAbout": SITE["knowsAbout"],
        "sameAs": [p["url"] for p in SITE["profiles"] if not p.get("listing") and p.get("sameAs", True)],
    }
    return node


def person_ref() -> dict:
    """Short Person for author, publisher and founder fields; the @id ties it to the full Person block."""
    return {"@type": "Person", "@id": PERSON_ID, "name": SITE["name"], "url": BASE + "/"}


def website_node() -> dict:
    """Home page WebSite: the site name Google shows in results, published by the Person."""
    return {
        "@type": "WebSite",
        "@id": BASE + "/#website",
        "name": SITE["name"],
        "alternateName": ["Dil Bahadur BK", "dbk"],
        "url": BASE + "/",
        "inLanguage": "en",
        "about": {"@id": PERSON_ID},
        "publisher": person_ref(),
    }


def webpage_node(page: dict) -> dict:
    """Home WebPage: ties the page to the WebSite and the Person and names the hero portrait as its main image."""
    return {
        "@type": "WebPage",
        "@id": BASE + "/#webpage",
        "url": BASE + "/",
        "name": page["title"],
        "description": page["description"],
        "inLanguage": "en",
        "isPartOf": {"@id": BASE + "/#website"},
        "about": {"@id": PERSON_ID},
        "primaryImageOfPage": {"@type": "ImageObject", "url": absolute(HERO_PORTRAIT), "width": 800, "height": 800},
        "dateModified": page["updated"],
    }


def breadcrumb_node(page: dict, trail: list[tuple[str, str]]) -> dict:
    items = [("Home", "/")] + trail
    return {
        "@type": "BreadcrumbList",
        "@id": absolute(page["path"]) + "#breadcrumb",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": name, "item": absolute(path)}
            for i, (name, path) in enumerate(items, start=1)
        ],
    }


# The service cards on the home page are the list of offers, so the schema always matches them.
SERVICE_CARD = re.compile(r'<li class="card"><a href="(/expertise/#[^"]+)"><span class="idx">\d+</span><h3>(.*?)</h3>')
# The SEO expert page shows the same services as panels.
SERVICE_PANEL = re.compile(r'data-service="(/expertise/#[^"]+)">.*?<h3>(.*?)</h3>', re.S)
SERVICE_DESCRIPTION = ("Semantic SEO services that earn rankings in Google and a place in AI answers through "
                       "entity-based SEO, topical maps and technical, on-page, local and off-page SEO.")


def service_node(home_body: str) -> dict:
    """Home page ProfessionalService: what is offered, by whom and where."""
    offers = [(href, html.unescape(name)) for href, name in
              SERVICE_CARD.findall(home_body) or SERVICE_PANEL.findall(home_body)]
    if not offers:
        raise ValueError("no service cards found on the home page for the ProfessionalService offers")
    return {
        "@type": "ProfessionalService",
        "@id": BASE + "/#service",
        "name": f'{SITE["name"]}, {SITE["jobTitle"]}',
        "url": BASE + "/",
        "image": absolute(OG_IMAGE),
        "description": SERVICE_DESCRIPTION,
        "founder": person_ref(),
        "address": {"@type": "PostalAddress", "addressCountry": SITE["country"]},
        "telephone": SITE["phoneHref"],
        "areaServed": SITE["areaServed"],
        "makesOffer": [
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": name, "url": absolute(href)}}
            for href, name in offers
        ],
    }


def wiki_thing(name: str, article: str, qid: str) -> dict:
    """A schema Thing tied to its Wikipedia article and Wikidata item (both checked by hand)."""
    return {"@type": "Thing", "name": name,
            "sameAs": [f"https://en.wikipedia.org/wiki/{article}", f"https://www.wikidata.org/wiki/{qid}"]}


# Checked against Wikipedia and Wikidata on 1 January 2027. Each topic appears in the page text.
SERVICE_PAGE_ABOUT = [
    ("Search engine optimization", "Search_engine_optimization", "Q180711"),
    ("Nepal", "Nepal", "Q837"),
]
SERVICE_PAGE_MENTIONS = [
    ("Google Search", "Google_Search", "Q9366"),
    ("Google Search Console", "Google_Search_Console", "Q328216"),
    ("AI Overviews", "AI_Overviews", "Q131861047"),
    ("Generative engine optimization", "Generative_engine_optimization", "Q134083964"),
    ("Semantic search", "Semantic_search", "Q1891170"),
    ("Local SEO", "Local_search_engine_optimisation", "Q30324357"),
    ("Keyword research", "Keyword_research", "Q6398555"),
    ("Link building", "Link_building", "Q1569371"),
]


def service_page_nodes(page: dict, body: str) -> list[dict]:
    """A hire page: its WebPage with linked topics, and the same ProfessionalService as the home page
    (a LocalBusiness type, same @id) with the page's service cards as the offer catalog."""
    url = absolute(page["path"])
    service = service_node(body)
    offers = service.pop("makesOffer")
    service.update({
        "alternateName": page["service"],
        "description": page["summary"],
        "mainEntityOfPage": {"@id": url + "#webpage"},
        "email": "mailto:" + SITE["email"],
        "logo": absolute("/assets/img/logo-dbk.webp"),
        "areaServed": [{"@type": "Country", "name": SITE["countryName"]}] + SITE["areaServed"],
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "SEO services", "url": url + "#semantic-seo-services",
                            "itemListElement": offers},
    })
    webpage = {
        "@type": "WebPage",
        "@id": url + "#webpage",
        "url": url,
        "name": page["title"],
        "description": page["description"],
        "inLanguage": "en",
        "isPartOf": {"@type": "WebSite", "@id": BASE + "/#website", "name": SITE["name"], "url": BASE + "/"},
        "breadcrumb": {"@id": url + "#breadcrumb"},
        "mainEntity": {"@id": service["@id"]},
        "author": person_ref(),
        "primaryImageOfPage": {"@type": "ImageObject", "url": absolute(HERO_PORTRAIT), "width": 800, "height": 800},
        "datePublished": page["published"],
        "dateModified": page["updated"],
        "about": [wiki_thing(*t) for t in SERVICE_PAGE_ABOUT],
        "mentions": [wiki_thing(*t) for t in SERVICE_PAGE_MENTIONS],
    }
    return [webpage, service]


def schema_blocks(page: dict, body: str = "", graph: list[dict] | None = None) -> list[dict]:
    """One JSON-LD block per job, the same pattern on every page: the Person everywhere,
    the ProfessionalService on the home page, and a post's BlogPosting with its breadcrumb."""
    context = {"@context": "https://schema.org"}
    blocks = [{**context, **person_node()}]
    if page["kind"] == "home":
        blocks.append({**context, **service_node(body)})
    if graph:
        blocks.append({**context, "@graph": graph})
    return blocks


def ld_scripts(blocks: list[dict]) -> str:
    return "\n".join(f'<script type="application/ld+json">\n{json_ld(block)}\n</script>' for block in blocks)


def json_ld(data: dict) -> str:
    raw = json.dumps(data, ensure_ascii=False, indent=1)
    return raw.replace("</", "<\\/")


# ---------------------------------------------------------------- layout

def head(page: dict, schema: list[dict], noindex: bool = False) -> str:
    url = absolute(page["path"])
    extra_css = "".join(f'\n<link rel="stylesheet" href="{asset(c)}">' for c in page.get("css", []))
    og_type = {"home": "profile", "profile": "profile", "post": "article", "guide": "article"}.get(page["kind"], "website")
    robots = "noindex, follow" if noindex else "index, follow, max-image-preview:large, max-snippet:-1"
    canonical = "" if page["path"] == "/404" else f'\n<link rel="canonical" href="{url}">'
    verification = (
        f'\n<meta name="google-site-verification" content="{esc(SITE["googleSiteVerification"])}">'
        if SITE.get("googleSiteVerification") else ""
    )
    image = absolute(page.get("og_image", OG_IMAGE))
    image_alt = esc(page.get("og_image_alt", f'{SITE["name"]}, {SITE["jobTitle"]}'))
    keywords = ", ".join(page["keywords"]) if page.get("keywords") else KEYWORDS
    article = ""
    if page["kind"] == "post":
        article = (
            f'\n<meta property="article:published_time" content="{page["date"]}">'
            f'\n<meta property="article:modified_time" content="{page["updated"]}">'
            f'\n<meta property="article:author" content="{absolute("/about/")}">'
        )
        if page.get("section"):
            article += f'\n<meta property="article:section" content="{esc(page["section"])}">'
        article += "".join(f'\n<meta property="article:tag" content="{esc(k)}">' for k in page.get("keywords", []))
    if og_type == "profile":
        article = (
            f'\n<meta property="profile:first_name" content="{esc(SITE["givenName"])}">'
            f'\n<meta property="profile:last_name" content="{esc(SITE["familyName"])}">'
        )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(page["title"])}</title>
<meta name="description" content="{esc(page["description"])}">
<link rel="author" href="{absolute("/about/")}">
<meta name="author" content="{esc(SITE["name"])}">
<meta name="keywords" content="{esc(keywords)}">
<meta name="robots" content="{robots}">{canonical}{verification}
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{esc(SITE["name"])}">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="{esc(page["title"])}">
<meta property="og:description" content="{esc(page["description"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{image_alt}">{article}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(page["title"])}">
<meta name="twitter:description" content="{esc(page["description"])}">
<meta name="twitter:image" content="{image}">
<meta name="twitter:image:alt" content="{image_alt}">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/icon.png" type="image/png" sizes="96x96">
<link rel="apple-touch-icon" href="/apple-touch-icon.png" sizes="180x180">
<meta name="theme-color" content="#262626">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..100,400..900&display=swap">
<link rel="stylesheet" href="{asset("/assets/css/site.css")}">{extra_css}
<script>document.documentElement.classList.add('js')</script>
{ld_scripts(schema)}
</head>"""


def header(current: str) -> str:
    def here(href: str) -> str:
        return ' aria-current="page"' if href == current else ""

    items = []
    for n, (first, second) in enumerate(NAV_MENU):
        if isinstance(second, list):
            inside = any(href == current for href, _ in second)
            links = "\n".join(f'          <li><a href="{href}"{here(href)}>{label}</a></li>' for href, label in second)
            items.append(
                f'      <li class="has-sub{" is-current" if inside else ""}">'
                f'<button class="sub-btn" type="button" aria-expanded="false" aria-controls="sub-{n}">{first}'
                f'<svg viewBox="0 0 12 12" aria-hidden="true" focusable="false"><path d="M2.5 4.5 6 8l3.5-3.5"/></svg></button>\n'
                f'        <ul class="sub" id="sub-{n}">\n{links}\n        </ul></li>')
        else:
            items.append(f'      <li><a href="{first}"{here(first)}>{second}</a></li>')
    menu = "\n".join(items)
    contact_current = here("/contact/")
    return f"""<body>
<a class="skip" href="#main">Skip to content</a>
<header class="topbar">
  <a class="brand" href="/">{LOGO_IMG}</a>
  <nav class="nav" aria-label="Main">
    <ul id="nav-list">
{menu}
    </ul>
  </nav>
  <div class="top-actions">
    <a class="call-link" href="tel:{SITE["phoneHref"]}">{PHONE_ICON}<span>{esc(SITE["phone"])}</span></a>
    <a class="hire-btn" href="/contact/" data-open-form{contact_current}>{CHAT_ICON}<span>Hire Me</span></a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav-list">Menu</button>
  </div>
</header>
<div class="cta-dock" role="region" aria-label="Quick contact">
  <a class="dock-hire" href="/contact/" data-open-form>{CHAT_ICON}<span>Hire Me</span></a>
  <a class="dock-call" href="tel:{SITE["phoneHref"]}" aria-label="Call {esc(SITE["phone"])}">{PHONE_ICON}</a>
</div>
<main id="main">"""


def lead_dialog() -> str:
    """'Hire me' pop-up. Without a formEndpoint in site.json it opens the visitor's
    email app with the message filled in; with one, it posts there directly."""
    endpoint = esc(SITE.get("formEndpoint", ""))
    key = SITE.get("formAccessKey", "")
    key_input = f'\n      <input type="hidden" name="access_key" value="{esc(key)}">' if key else ""
    return f"""<dialog class="lead" id="lead-dialog" aria-labelledby="lead-title">
  <div class="lead-inner">
    <button class="lead-close" type="button" data-close-form aria-label="Close">&times;</button>
    <p class="lead-kicker">Request a review</p>
    <h2 class="lead-title" id="lead-title">Start your semantic SEO project</h2>
    <p class="lead-sub">Share where your site is now and what you want from search. I read every message and reply myself.</p>
    <form class="lead-form" data-endpoint="{endpoint}" data-email="{SITE["email"]}">{key_input}
      <input class="lead-hp" type="text" name="_gotcha" tabindex="-1" autocomplete="off" aria-hidden="true">
      <input type="hidden" name="subject" value="Website review request">
      <div class="lead-row">
        <label>Name <span aria-hidden="true">*</span><input name="name" type="text" autocomplete="name" required placeholder="Your name"></label>
        <label>Email <span aria-hidden="true">*</span><input name="email" type="email" autocomplete="email" required placeholder="you@company.com"></label>
      </div>
      <label>Website<input name="website" type="text" inputmode="url" autocomplete="url" placeholder="yourbusiness.com"></label>
      <label>What do you want to improve? <span aria-hidden="true">*</span><textarea name="message" rows="4" required placeholder="Where traffic is now, your goals, what seems stuck"></textarea></label>
      <button class="btn btn-arrow lead-submit" type="submit">Send request</button>
      <p class="lead-status" role="status" aria-live="polite"></p>
    </form>
    <p class="lead-alt">Prefer email? <a href="mailto:{SITE["email"]}">{SITE["email"]}</a><br>I only use your details to reply. <a href="/privacy-policy/">Privacy policy</a></p>
  </div>
</dialog>"""


# Line icons (24px, stroked in CSS) for the footer, the post byline, share row and sidebar.
ICONS = {
    "email": '<rect x="3.5" y="5.5" width="17" height="13" rx="2"/><path d="m4 7.5 8 6 8-6"/>',
    "phone": '<rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="M11 18.5h2"/>',
    "message": '<path d="M21 11.5a8.5 8.5 0 0 1-12.3 7.6L3.5 20.5l1.4-4.9A8.5 8.5 0 1 1 21 11.5Z"/>',
    "location": '<path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0c0 5.4-6.5 11-6.5 11Z"/><circle cx="12" cy="10" r="2.4"/>',
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    "check": '<circle cx="12" cy="12" r="8.5"/><path d="m8.5 12.2 2.3 2.3 4.7-4.9"/>',
    "list": '<path d="M9 6.5h11M9 12h11M9 17.5h11M4.5 6.5h.01M4.5 12h.01M4.5 17.5h.01"/>',
    "x": '<path d="M4.5 4.5l15 15M19.5 4.5l-15 15"/>',
    "linkedin": '<rect x="3.5" y="3.5" width="17" height="17" rx="3"/><path d="M8 10.5V16M8 7.8v.01M11.5 16v-5.5M11.5 13a2.5 2.5 0 0 1 5 0v3"/>',
    "facebook": '<path d="M14.5 3.5H13a3.5 3.5 0 0 0-3.5 3.5v13.5M6.5 10.5h7"/>',
    "whatsapp": '<path d="M20.5 12a8.5 8.5 0 0 1-12.4 7.6L3.5 20.5l1.1-4.3A8.5 8.5 0 1 1 20.5 12Z"/><path d="M9.2 8.6c-.4 2.6 3 6.1 5.7 5.9l.9-1.2-1.8-1-.8.7c-.9-.4-1.7-1.2-2.1-2.1l.7-.8-1-1.8Z"/>',
    "copy": '<path d="M10.5 13.5a3.5 3.5 0 0 0 5 0l3-3a3.5 3.5 0 0 0-5-5l-1 1"/><path d="M13.5 10.5a3.5 3.5 0 0 0-5 0l-3 3a3.5 3.5 0 0 0 5 5l1-1"/>',
}


def icon(name: str) -> str:
    return f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">{ICONS[name]}</svg>'


FOOTER_BIO = ("I'm an entity-first semantic SEO consultant in Nepal. I design clear topical maps and strong technical "
              "foundations, so brands win lasting rankings in Google and a trusted place in AI answers.")


def footer() -> str:
    """Three columns: who (photo, role, bio, profile chips), site links, and contact rows."""
    nav = "\n".join(f'        <li><a href="{h}">{l}</a></li>' for h, l in [("/", "Home")] + NAV + [("/case-studies/", "Case Studies"), ("/videos/", "Videos"), ("/profiles/", "Profiles"), ("/contact/", "Contact")])
    chips = "\n".join(
        f'        <li><a href="{esc(p["url"])}" rel="{"noopener" if p.get("listing") else "me noopener"}" target="_blank">{esc(p["platform"])}</a></li>'
        for p in SITE["profiles"][:4]
    ) + '\n        <li><a class="footer-chip-all" href="/profiles/">All profiles</a></li>'

    def row(name: str, key: str, value: str) -> str:
        return (f'        <li><span class="footer-ico">{icon(name)}</span>'
                f'<span><span class="footer-k">{key}</span>{value}</span></li>')

    rows = "\n".join([
        row("email", "Email", f'<a class="footer-v" href="mailto:{SITE["email"]}">{SITE["email"]}</a>'),
        row("phone", "Phone", f'<a class="footer-v" href="tel:{SITE["phoneHref"]}">{SITE["phone"]}</a>'),
        row("message", "Message", f'<a class="footer-v" href="{esc(SITE["linkedin"])}" rel="me noopener" target="_blank">Message on LinkedIn</a>'),
        row("location", "Based in", f'<span class="footer-v">{SITE["countryName"]}</span>'),
    ])
    return f"""</main>
<footer class="footer">
  <div class="footer-grid">
    <div class="footer-brand">
      <a class="footer-id" href="/about/">
        <img class="footer-avatar" src="{asset("/assets/img/dil-bahadur-bk.webp")}" width="56" height="56" alt="" loading="lazy">
        <span><span class="footer-name">{esc(SITE["name"])}</span><span class="footer-role">{esc(SITE["jobTitle"])}</span></span>
      </a>
      <p class="footer-bio">{FOOTER_BIO}</p>
      <ul class="footer-chips" aria-label="Profiles">
{chips}
      </ul>
    </div>
    <nav class="footer-col" aria-label="Footer">
      <p class="footer-head">Navigate</p>
      <ul class="footer-links">
{nav}
      </ul>
    </nav>
    <div class="footer-col">
      <p class="footer-head">Get in touch</p>
      <ul class="footer-contact">
{rows}
      </ul>
    </div>
  </div>
  <div class="footer-base">
    <span>&copy; <span data-year>2026</span> {esc(SITE["name"])}</span>
    <span class="footer-legal"><a href="/editorial-policy/">Editorial Policy</a><a href="/privacy-policy/">Privacy Policy</a></span>
    <span>{SITE["countryName"]} <time data-clock>--:--</time> NPT</span>
  </div>
</footer>
{lead_dialog()}
<script src="{asset("/assets/js/site.js")}" defer></script>
</body>
</html>
"""


# ---------------------------------------------------------------- content

TOKEN = re.compile(r"\{\{(\w+)\}\}")


def fill(text: str, tokens: dict) -> str:
    def sub(m: re.Match) -> str:
        if m.group(1) not in tokens:
            raise KeyError(f"unknown token {{{{{m.group(1)}}}}}")
        return tokens[m.group(1)]
    return TOKEN.sub(sub, text)


# Old URLs that moved: each gets a small page that sends visitors and crawlers on.
REDIRECTS = {"/experience/": "/resume/"}


def redirect_html(target: str) -> str:
    url = absolute(target)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Moved to {esc(target)} | {esc(SITE["name"])}</title>
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={target}">
<script>location.replace("{target}" + location.hash)</script>
</head>
<body>
<p>This page has moved to <a href="{target}">{url}</a>.</p>
</body>
</html>
"""


# ---------------------------------------------------------------- resume

def month_label(ym: str) -> str:
    d = datetime.date.fromisoformat(ym + "-01")
    return f"{d.strftime('%b')} {d.year}"


def duration_label(start: str, end: str) -> str:
    """Months counted the way LinkedIn does: both the first and the last month count."""
    s, e = datetime.date.fromisoformat(start + "-01"), datetime.date.fromisoformat(end + "-01")
    months = (e.year - s.year) * 12 + (e.month - s.month) + 1
    years, rest = divmod(months, 12)
    parts = ([f"{years} year" + ("s" if years > 1 else "")] if years else []) + \
            ([f"{rest} month" + ("s" if rest > 1 else "")] if rest else [])
    return " ".join(parts)


def career_path_html() -> str:
    """Oldest to newest: each step links to its role below. Works without JavaScript."""
    steps = []
    for role in reversed(RESUME["roles"]):
        current = ' class="is-current"' if not role["end"] else ""
        steps.append(
            f'      <li{current}><a href="#role-{role["id"]}"><span class="cp-dot" aria-hidden="true"></span>'
            f'<span class="cp-date">{month_label(role["start"])}</span><span class="cp-role">{esc(role["path"])}</span></a></li>'
        )
    return '    <ol class="career-path" role="list">\n' + "\n".join(steps) + "\n    </ol>"


def resume_stats_html() -> str:
    first = RESUME["roles"][-1]["start"][:4]
    tools = sum(len(g["items"]) for g in RESUME["tools"])
    stats = [
        ("In SEO since", first, ""),
        ("Roles, from data entry to team lead", str(len(RESUME["roles"])), str(len(RESUME["roles"]))),
        ("Industries worked in", "25+", "25"),
        ("Tools in daily use", str(tools), str(tools)),
    ]
    rows = []
    for label, value, count in stats:
        attrs = f' data-count="{count}"' + (' data-suffix="+"' if value.endswith("+") else "") if count else ""
        rows.append(f"      <div><dt>{esc(label)}</dt><dd{attrs}>{value}</dd></div>")
    return '    <dl class="stats stats-4">\n' + "\n".join(rows) + "\n    </dl>"


def roles_html() -> str:
    items = []
    for role in RESUME["roles"]:
        if role["end"]:
            dates = f'{month_label(role["start"])} to {month_label(role["end"])}'
            meta = [esc(role["company"]), dates, duration_label(role["start"], role["end"]), role["type"]]
        else:
            meta = [esc(role["company"]), f'{month_label(role["start"])} to present', role["type"]]
        if role.get("location"):
            meta.append(role["location"])
        badge = '<span class="role-badge">Current role</span>' if not role["end"] else ""
        bullets = "".join(f"<li>{esc(b)}</li>" for b in role["bullets"])
        items.append(
            f'      <li class="role" id="role-{role["id"]}">\n'
            f'        <div class="role-head">{badge}<h3>{esc(role["title"])}</h3>'
            f'<p class="role-meta">{" <span>&middot;</span> ".join(meta)}</p></div>\n'
            + (f"        <ul>{bullets}</ul>\n" if bullets else "")
            + "      </li>"
        )
    return '    <ol class="timeline resume-roles">\n' + "\n".join(items) + "\n    </ol>"


def resume_tokens() -> dict:
    pdf = asset(RESUME_PDF) if (ROOT / RESUME_PDF.lstrip("/")).exists() else RESUME_PDF
    groups = lambda key: "\n".join(  # noqa: E731
        f'      <div><h3 class="list-title">{esc(g["group"])}</h3><ul class="tags tags-sm" role="list">'
        + "".join(f"<li>{esc(i)}</li>" for i in g["items"]) + "</ul></div>"
        for g in RESUME[key]
    )
    credentials = [("Methodology", m["name"], f'Learned from {m["by"]}') for m in SITE["methodologies"]] + [
        ("Diploma" if "Diploma" in e["credential"] else "Training",
         e["credential"].replace("Diploma in ", "").replace(" Training", ""), e["name"])
        for e in SITE["education"]
    ]
    return {
        "resumeSummary": esc(RESUME["summary"]),
        "resumePdf": pdf,
        "careerPath": career_path_html(),
        "resumeStats": resume_stats_html(),
        "roles": roles_html(),
        "expertiseTags": "\n".join(f"      <li>{esc(t)}</li>" for t in RESUME["expertise"]),
        "knowledgeCards": "\n".join(
            f'      <li class="card card-static"><h3>{esc(k["title"])}</h3><p>{esc(k["text"])}</p></li>'
            for k in RESUME["knowledge"]
        ),
        "toolGroups": groups("tools"),
        "industryGroups": groups("industries"),
        "credentialCards": "\n".join(
            f'      <li class="card card-static"><span class="idx">{kind}</span><h3>{esc(name)}</h3><p>{esc(org)}</p></li>'
            for kind, name, org in credentials
        ),
    }


def service_explorer_html() -> str:
    """SEO expert page: services in three groups. seo-expert.js turns the groups and the services into tabs;
    without JavaScript every group and every service shows in full."""
    tabs, groups = [], []
    for g, group in enumerate(SEO_EXPERT_SERVICES):
        on = g == 0
        tabs.append(f'<button class="svc-group-tab" type="button" role="tab" id="svc-gt-{g}" aria-controls="svc-g-{g}" '
                    f'aria-selected="{str(on).lower()}"{"" if on else " tabindex=-1"}>{esc(group["group"])}</button>')
        picks, panels = [], []
        for k, s in enumerate(group["services"]):
            sid, first = s["id"], k == 0
            art = (SRC / "visuals" / f"{sid}.svg").read_text(encoding="utf-8").strip()
            points = "".join(f"<li>{esc(t)}</li>" for t in s["points"])
            picks.append(f'<button class="svc-pick" type="button" role="tab" id="svc-t-{sid}" aria-controls="svc-{sid}" '
                         f'aria-selected="{str(first).lower()}"{"" if first else " tabindex=-1"}>{esc(s["name"])}</button>')
            panels.append(
                f'<div class="svc-panel" id="svc-{sid}" role="tabpanel" aria-labelledby="svc-t-{sid}" data-service="/expertise/#{sid}">'
                f'<div class="svc-visual">{art}</div><div class="svc-copy"><h3>{esc(s["name"])}</h3><p>{esc(s["text"])}</p>'
                f'<ul class="svc-points" role="list">{points}</ul>'
                f'<p class="svc-receive"><span>You receive</span>{esc(s["receive"])}</p>'
                f'<a class="arrow-link" href="/expertise/#{sid}">See {esc(s["name"])} in detail</a></div></div>')
        groups.append(
            f'<div class="svc-group" id="svc-g-{g}" role="tabpanel" aria-labelledby="svc-gt-{g}">'
            f'<p class="svc-group-name nojs-only">{esc(group["group"])}</p>'
            f'<div class="svc-picks js-only" role="tablist" aria-label="{esc(group["group"])}">{"".join(picks)}</div>'
            + "\n".join(panels) + "</div>")
    return ('<div class="svc" data-services><div class="svc-group-tabs js-only" role="tablist" aria-label="Service groups">'
            + "".join(tabs) + "</div>\n" + "\n".join(groups) + "</div>")


def faq_points(q: dict) -> str:
    """Optional list under an FAQ answer: each point has a name, a count and the fix; then a note on the method."""
    if not q.get("points"):
        return ""
    rows = "".join(
        f'<li><strong>{esc(p["name"])}</strong><span class="faq-count">{esc(p["count"])}</span>'
        f'<span class="faq-fix">{esc(p["fix"])}</span></li>'
        for p in q["points"]
    )
    return f'<ul class="faq-points">{rows}</ul><p class="faq-note">{esc(q["note"])}</p>'


def faq_html(items: list[dict] = FAQ) -> str:
    return "\n".join(
        f'<details class="faq-item"><summary><span>{esc(q["q"])}</span></summary><p>{esc(q["a"])}</p>{faq_points(q)}</details>'
        for q in items
    )


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def glossary_html() -> str:
    return "\n".join(
        f'      <div id="term-{slug(g["term"])}"><dt>{esc(g["term"])}</dt><dd>{esc(g["definition"])}</dd></div>'
        for g in GLOSSARY
    )


def profiles_html(detailed: bool) -> str:
    """Profile tiles: platform + arrow; the Profiles page also shows each handle."""
    rows = []
    for p in SITE["profiles"]:
        rel = "noopener" if p.get("listing") else "me noopener"
        handle = f'<span class="web-tile-handle">{esc(p["handle"])}</span>' if detailed else ""
        rows.append(
            f'      <li><a class="web-tile" href="{esc(p["url"])}" rel="{rel}" target="_blank">'
            f'<span class="web-tile-name">{esc(p["platform"])}{handle}</span>'
            f'<span class="web-tile-arrow" aria-hidden="true">&rarr;</span></a></li>'
        )
    return "\n".join(rows)


POST_META = re.compile(r"\A\s*<!--(.*?)-->", re.S)


def cta_html(kind: str) -> str:
    if kind == "inline":
        return (
            '<aside class="post-cta" aria-label="Entity SEO service">\n'
            '  <p class="post-cta-kicker">Need this for your site?</p>\n'
            '  <p class="post-cta-title">Get an entity map and a topical map</p>\n'
            '  <p class="post-cta-text">I map your central entity, its attributes and related entities, '
            'then turn them into a page plan with structured data.</p>\n'
            '  <div class="actions"><a class="btn btn-arrow" href="/contact/" data-open-form>Request an entity review</a></div>\n'
            '</aside>'
        )
    if kind == "services":
        return (
            '<div class="actions post-actions"><a class="btn btn-arrow" href="/contact/" data-open-form>Hire Me</a>'
            '<a class="btn btn-ghost" href="/expertise/#semantic-seo">See my expertise</a></div>'
        )
    raise ValueError(f"unknown [[cta:{kind}]]")


def post_block(name: str, args: list[str]) -> str:
    """HTML for a [[name:args]] line in a Markdown post."""
    if name == "cta":
        return cta_html(args[0])
    if name == "figure":
        stem, size, alt, caption = args
        width, height = size.split("x")
        # A stem that starts with "/" is a site path, such as a case study image.
        src = asset(f"{stem}.webp" if stem.startswith("/") else f"{BLOG_IMG}/{stem}.webp")
        return (
            f'<figure class="post-figure"><img src="{src}" width="{width}" height="{height}" alt="{esc(alt)}" '
            f'loading="lazy" decoding="async"><figcaption>{esc(caption)}</figcaption></figure>'
        )
    if name == "proof":
        # A highlighted card for first-hand results: label|headline|text|stats|href|link text,
        # with stats written as "value~label;value~label".
        label, head, text, stats, href, link = (args + [""] * 6)[:6]
        cells = "".join(
            f'<div><p class="post-proof-value">{esc(v)}</p><p class="post-proof-key">{esc(k)}</p></div>'
            for v, k in (s.split("~", 1) for s in stats.split(";") if "~" in s)
        )
        return (
            f'<aside class="post-proof"><p class="post-proof-label">{esc(label or "From my case study")}</p>'
            f'<p class="post-proof-head">{mdpost.inline(head)}</p>'
            + (f'<div class="post-proof-stats">{cells}</div>' if cells else "")
            + (f'<p class="post-proof-text">{mdpost.inline(text)}</p>' if text else "")
            + (f'<a class="post-proof-link" href="{esc(href)}">{esc(link or "Read the case study")}</a>' if href else "")
            + "</aside>"
        )
    if name == "video":
        # One One-Minute SEO Fixes episode from VIDEOS, with an optional note line: [[video:25|note]].
        v = next(v for v in VIDEOS if v["ep"] == args[0])
        note = f'<p class="post-video-note">{mdpost.inline(args[1])}</p>' if len(args) > 1 and args[1] else ""
        poster = asset(f'/assets/img/videos/{v["slug"]}.webp')
        mp4 = asset(f'/assets/video/{v["slug"]}.mp4')
        return (
            f'<div class="post-video" data-ep="{v["ep"]}"><div class="post-video-frame">'
            f'<video controls preload="none" playsinline width="1080" height="1920" poster="{poster}" '
            f'aria-label="One-Minute SEO Fixes episode {v["ep"]}: {esc(v["title"])}"><source src="{mp4}" type="video/mp4"></video></div>'
            f'<div class="post-video-text"><p class="video-meta"><span>One-Minute SEO Fixes</span><span>Episode {v["ep"]}</span>'
            f'<span>{v["seconds"]} seconds</span></p>'
            f'<p class="post-video-title">{esc(v["title"])}</p><p class="video-desc">{esc(v["description"])}</p>{note}'
            f'<p class="video-source">Source: <a href="{esc(v["source"][1])}" rel="noopener" target="_blank">{esc(v["source"][0])}</a></p>'
            f'<a class="arrow-link" href="/videos/#ep{v["ep"]}">Transcript and all episodes</a></div></div>'
        )
    if name in ("tool", "chart"):
        return (BLOCKS / f"{name}-{args[0]}.html").read_text(encoding="utf-8").strip()
    raise ValueError(f"unknown block [[{name}]]")


def load_posts() -> list[dict]:
    posts = []
    for f in sorted((SRC / "posts").iterdir()):
        if f.name.startswith("_") or f.suffix not in (".md", ".html"):
            continue
        raw = f.read_text(encoding="utf-8")
        if f.suffix == ".md":
            doc = mdpost.convert(raw, post_block)
            meta = dict(doc["meta"], title=doc["title"], description=doc["description"])
            body_html, words, links = doc["html"], doc["words"], doc["links"]
            headings = [(level, mdpost.inline(text), hid) for level, text, hid in doc["headings"]]
        else:
            m = POST_META.match(raw)
            if not m:
                raise ValueError(f"{f.name}: missing the JSON header comment")
            meta = json.loads(m.group(1))
            body_html = raw[m.end():].strip()
            words = len(re.sub(r"<[^>]+>", " ", body_html).split())
            links = list(dict.fromkeys(re.findall(r'href="(https?://[^"]+)"', html.unescape(body_html))))
            headings = [(int(lvl), esc(html.unescape(re.sub(r"<[^>]+>", "", inner)).strip()), hid)
                        for lvl, hid, inner in re.findall(r'<h([23]) id="([^"]+)"[^>]*>(.*?)</h\1>', body_html, re.S)]
        post = dict(
            meta,
            slug=f.stem,
            path=f"/blog/{f.stem}/",
            crumb=meta["title"],
            kind="post",
            updated=meta.get("updated", meta["date"]),
            title_tag=f'{meta.get("seoTitle", meta["title"])} | {SITE["name"]}',
            body_html=body_html,
            headings=headings,
            words=words,
            links=links,
            minutes=max(1, round(words / 230)),
        )
        if meta.get("image"):
            post["og_image"] = f'{BLOG_IMG}/{meta["image"]}.jpg'
            post["og_image_alt"] = meta.get("imageAlt", meta["title"])
        posts.append(post)
    return sorted(posts, key=lambda p: p["date"], reverse=True)


def posts_list_html(posts: list[dict]) -> str:
    if not posts:
        return (
            '<div class="empty">'
            '<p class="empty-title">Posts are on their way from LinkedIn.</p>'
            '<p>I write about semantic SEO, topical authority, local SEO and AI search on LinkedIn. '
            'Those posts will be collected here. Until then, you can read them where they started.</p>'
            f'<p><a class="btn" href="{SITE["linkedinActivity"]}" rel="noopener" target="_blank">Read my posts on LinkedIn</a></p>'
            '</div>'
        )
    items = []
    for p in posts:
        thumb = ""
        if p.get("image"):
            src = asset(f'{BLOG_IMG}/{p["image"]}-thumb.webp')
            thumb = f'<img class="post-thumb" src="{src}" width="640" height="336" alt="" loading="lazy" decoding="async">'
        items.append(
            f'<li class="post-row"><a href="{p["path"]}">{thumb}<span class="post-row-text">'
            f'<span class="post-row-meta"><time datetime="{p["date"]}">{human_date(p["date"])}</time>'
            f'<span>{p["minutes"]} min read</span></span>'
            f'<span class="post-title">{esc(p["title"])}</span>'
            f'<span class="post-desc">{esc(p["description"])}</span></span></a></li>'
        )
    return '<ul class="post-list">' + "\n".join(items) + "</ul>"


# Free checklists, newest first. Each one is a page in PAGES; its cover comes from make_images.py.
CHECKLISTS = [
    dict(path="/seo-audit-checklist/", image="seo-audit-checklist", date="2026-10-31", checks=56,
         title="SEO Audit Checklist: 56 Checks for Any Website",
         description="A 56-point SEO audit checklist covers technical SEO, on-page, content, local, off-page and AI search, with a running score and a printable PDF."),
]


# One-Minute SEO Fixes videos, newest first. Files are self-hosted, so no third-party player or tracking loads.
VIDEOS = [
    dict(slug='one-minute-seo-fixes-26-freshness-two-piles', ep="26", date='2026-12-18', seconds=52, theme='Core updates',
         title='Which Pages Need Freshness Before January',
         description="Google's January 2027 core update focuses on how its systems evaluate content, including freshness, for longer and more complex questions. The two-pile check splits pages whose answers change from pages whose answers stay the same.",
         source=('Google Search Status Dashboard, January 2027 core update', 'https://status.search.google.com/incidents/fU879N8NogSGvAqh2dqp'),
         guide=('/blog/january-2027-core-update/', 'January 2027 core update guide'),
         transcript="Google just told you what its next core update looks at. The January core update focuses on how Google evaluates content, including freshness, especially for longer, more complex questions. Google already runs freshness systems. Search a movie that just came out, and you want new reviews, not old articles from when filming began. So which of your pages should you look at before January? Here is our two-pile check. Pile one. Long questions where the answer changes, like the cost of a new roof this year. Prices, rules, versions. Update the facts that changed. Pile two. Answers that do not change. Leave them alone. Google asks: are you adding or removing lots of content just to seem fresh? Its own answer: no, it will not help. The two piles are ours. Everything else comes straight from Google's own pages."),
    dict(slug='one-minute-seo-fixes-25-core-update-holiday-trap', ep="25", date='2026-12-17', seconds=51, theme='Core updates',
         title='The Core Update Holiday Trap',
         description='Google released the December 2026 core update on 2 December and posted the date on 16 December. Made on 17 December, the day before Google marked the rollout complete on 18 December. The holiday-proof check waits a full week, reads position before clicks and compares last year.',
         source=('Google Search Status Dashboard, December 2026 core update', 'https://status.search.google.com/incidents/AXrqxXXdtSjj3672ux7X'),
         guide=('/blog/december-2026-core-update/', 'December 2026 core update guide'),
         transcript="A core update from Google ran for two weeks before its dashboard said so. On December sixteenth, the dashboard said the December update began on December second. It may take up to three weeks. To measure it, Google says compare a week after the update with a week before it. Here is the trap. The week before holds Thanksgiving, Black Friday and Cyber Monday. Go back further, and you hit the November update. So here is our holiday-proof check. One. Wait until the dashboard says complete. Then give it a full week. Two. Look at position before clicks. Google says dropping from two to four needs no drastic action. Four to twenty-nine needs a deeper look. Three. For clicks, look at last year. Did the same drop happen then? The trap is ours. The check is ours too. Everything else comes straight from Google's own pages."),
    dict(slug='one-minute-seo-fixes-24-hidden-photo-details', ep="24", date='2026-12-16', seconds=57, theme='Product images',
         title='Your Product Photo Could Show Where You Live',
         description='Google says shoppers may be able to download the original image file, hidden details included. The strip or keep check removes location and camera data, and keeps the creator, copyright and AI label.',
         source=('Google Merchant Center Help, Image link', 'https://support.google.com/merchants/answer/6324350'),
         transcript="Your product photo could tell shoppers where you live. Google says shoppers may be able to download the original image file, hidden details included. That covers photos in your product feed, and photos Google crawled from your website. New ones, and old ones. Those details can show the camera, the creator, the copyright, or an AI label. If your camera saved the location, that can be in the file too. If you shoot at home, that is your home. But do not wipe everything. Here is our strip or keep check. One. Location and camera. Strip them before you upload. Two. Creator and copyright. Keep them. Google recommends it. Three. The AI label. Never remove it. Google requires it on AI-generated product images. Already online? Swap in a clean file. The strip or keep check is ours, and so is the home example. Everything else comes straight from Google's own pages."),
    dict(slug='one-minute-seo-fixes-23-product-image-size-deadline', ep="23", date='2026-12-15', seconds=55, theme='Merchant Center',
         title='Are Your Product Photos Too Small for Google?',
         description='From 31 January 2027, every product image in Merchant Center needs at least 500 by 500 pixels, for ads and free listings. The fix order covers the warning list, the image link and a bigger original.',
         source=('Google Merchant Center Help, How to fix: Image too small', 'https://support.google.com/merchants/answer/12159030'),
         transcript="Your product photos may be too small for Google. The deadline is January 31st. From that day, every product image in Merchant Center must be at least 500 by 500 pixels. Today, the minimum is 100 by 100, or 250 for clothing. This is not only about ads. Free listings need it too. Google disapproves products when the image is too small. Here is our fix order. One. Get the list. In Merchant Center, open Needs attention, then View history. Look for the warning: image too small for upcoming enforcement. Two. Open the image link, not the photo on your computer. If it loads a thumbnail, link the full-size file. Three. Still too small? Get a bigger original. Google can upscale some images. If that lowers quality, your small image stays. The fix order is ours. Everything else comes straight from Google's own pages."),
    dict(slug='one-minute-seo-fixes-22-programmatic-pages-source-test', ep="22", date='2026-12-14', seconds=50, theme='Programmatic SEO',
         title='Programmatic Pages Are Not Spam. Empty Ones Are.',
         description="Google's spam policy calls it scaled content abuse when many pages are made mainly to manipulate rankings. The source test hides everything a page pulled in and asks what is left for the reader.",
         source=('Google Search Central, Spam policies: scaled content abuse', 'https://developers.google.com/search/docs/essentials/spam-policies#scaled-content'),
         guide=('/blog/how-to-create-a-topical-map/', 'Guide to creating a topical map'),
         transcript="Programmatic pages are not spam. Empty ones are. Picture a page for every city. Each one pulls three public data tables, plus an AI summary on top. Google's spam policy calls it scaled content abuse when many pages are made mainly to manipulate rankings, not to help users. No matter how they are made. Google's examples include stitching content from other pages, or using AI to make many pages, without adding value. Here is our source test. One. Hide everything you pulled in. What is left that the sources do not already show? Two. Did a person fact-check the AI text? Google says to review it before publishing. Three. Nothing left? Keep that page out of Search, as Google says. The source test is ours. Everything else comes straight from Google's own pages."),
    dict(slug='one-minute-seo-fixes-20-ga4-ai-report', ep="20", date='2026-12-12', seconds=55, theme='Google Analytics',
         title='Google Analytics Shows AI Clicks. Not What Came Next.',
         description='The Generative AI report in Google Analytics shows impressions, clicks and click-through rate from AI Overviews and AI Mode, but not sessions, users or key events. Three rules keep the report from being misread.',
         source=('Google Analytics Help, Generative AI report', 'https://support.google.com/analytics/answer/19061024'),
         transcript="Google Analytics now shows your AI Overview clicks. But it cannot show what those visitors did next. Since December tenth, Google Analytics has a new Generative AI report. It shows impressions, clicks and click-through rate for each page, from AI Overviews, plus AI Mode. It only appears after you link Search Console. The data starts on May eighteenth, 2026. Here is the catch. Google says these numbers are shown separately. They are not combined with sessions, users or key events. Here are our three rules. One. Clicks are not sessions. Do not expect the two numbers to match. Two. Use it to pick pages. High impressions with a low click-through rate go first, as Google suggests. Three. Do not read it as revenue. This report cannot tell you which AI visitor bought something. The three rules are ours. Everything else comes straight from Google's own pages."),
    dict(slug='one-minute-seo-fixes-19-old-pages-fake-dates', ep="19", date='2026-12-11', seconds=52, theme='Content updates',
         title='Old Is Not the Problem. Fake Dates Are.',
         description="Google's rater guidelines added a section on outdated content on 10 December 2026. Three questions decide whether an old post needs an update, a clear date or no change at all.",
         source=('Google, Search Quality Evaluator Guidelines, section 9.4', 'https://static.googleusercontent.com/media/guidelines.raterhub.com/en//searchqualityevaluatorguidelines.pdf'),
         guide=('/editorial-policy/', 'How my guides are written and checked'),
         transcript="Refreshing every old post for Google? Old is not the problem. Fake dates are. On December tenth, Google's search quality rater guidelines got a new section on outdated content. Updating a page often does not make it high quality. A page never updated is not automatically low quality. Old pages can still rate high if it is clear they are not updated. Fake dates that make old content look new should rate low. Quality raters do not set rankings. Google says the guidelines may help you check your own content. Here are our three questions. One. Does it need current facts, like a contact page? Keep it updated. Two. Is it a dated story? Leave it, but show its date clearly. Three. Did the content really change? If not, do not touch the date. The three questions are ours. Everything else comes straight from Google's own pages."),
    dict(slug='one-minute-seo-fixes-18-ai-clicks-already-in-your-total', ep="18", date='2026-12-10', seconds=55, theme='Search Console API',
         title='Your AI Clicks Are Already in Your Total',
         description='The Search Console API now returns clicks, impressions and click-through rate from AI features, and the default overall scope already includes them. Three checks stop a report from counting AI clicks twice.',
         source=('Google Search Central Blog, Generative AI performance data in the Search Console API', 'https://developers.google.com/search/blog/2026/12/search-console-api-ai-platforms'),
         transcript="Building an AI traffic report? Your AI clicks are already inside your Search Console total. Do not count them twice. On December ninth, Google added generative AI data to the Search Console API: clicks, impressions and click-through rate from AI Overviews plus AI Mode. No queries, and no position. But the default scope, overall, already includes those AI features. Run our three checks. Check one. Subtract, do not add. Overall minus AI gives you the other Search results. Check two. No rows means zero. With no AI impressions that period, Google returns no rows. Your connection is not broken. Check three. Do not compare with last year yet. The data starts May 18, 2026, so this holiday season has nothing to compare with. The three checks are ours. Everything else comes straight from Google's own pages."),
    dict(slug='one-minute-seo-fixes-17-branded-label-change', ep="17", date='2026-12-09', seconds=50, theme='Search Console',
         title='Branded Clicks Dropped? Check the Label First',
         description='Google made its branded query classification more precise from 5 December 2026, so a branded filter may show fewer clicks and impressions. Three checks separate a label change from a real brand problem.',
         source=('Search Console Help, Data anomalies in Search Console', 'https://support.google.com/webmasters/answer/6211453'),
         transcript="Branded clicks dropped in Search Console? Google changed the label, not your traffic. Google says its branded query classification is now more precise. Starting December fifth, you may see fewer clicks and impressions when you filter to branded queries. Google says the change is internal to Search Console and does not affect Search. Run our three checks before you report a brand problem. Check one. Turn the filter off. If total clicks hold steady, the drop is only the label. Check two. Mark the date. Right-click the performance chart, add an annotation on December fifth, and write: branded label change. Check three. Mind the weekday. December fifth was a Saturday, so compare Saturdays with Saturdays, not with Fridays. The three checks are ours. Everything else comes straight from Google's own pages."),
    dict(slug='one-minute-seo-fixes-15-redirect-blocked-by-robots', ep="15", date='2026-12-07', seconds=56, theme='Crawling',
         title='Blocked by robots.txt? Check the Redirect',
         description="Google's crawlers check robots.txt at every redirect hop, so a blocked destination makes the original URL count as blocked too. The three-step check follows the chain and fixes the right hop.",
         source=('Google Search Central, Troubleshoot Google Search crawling errors', 'https://developers.google.com/search/docs/crawling-indexing/troubleshoot-crawling-errors'),
         guide=('/seo-audit-checklist/', 'SEO audit checklist'),
         transcript="Search Console says your page is blocked by robots.txt, but your robots.txt allows it? Check the redirect. Google just added this to its crawling errors guide. Its crawlers check robots.txt at every redirect hop. If the destination is blocked, your original URL counts as blocked too, and Search Console reports it that way. Google names two traps: a redirect to another domain with its own robots.txt, or a login page that appears after a few page views. Here is our three-step check. Step one. Follow the redirect chain, hop by hop. Step two. Open the robots.txt of every host in that chain, not just yours. Step three. Fix that hop: point the redirect elsewhere, or unblock the page if it is yours. Editing your own file does nothing when the block lives on another domain. The three-step check is ours. Everything else comes straight from Google's own docs."),
    dict(slug="one-minute-seo-fixes-14-discover-ai-slop", ep="14", date="2026-12-04", seconds=56, theme="Google Discover",
         title="Discover Now Filters AI Slop: A 3-Point Check",
         description="Google slides shown at Search Central Live Zurich on 4 December 2026 say Discover now uses Search signals that target AI slop. "
                     "The 3-point check covers pages made for readers, honest titles and images at least 1,200 pixels wide.",
         source=("Google Search Central, Discover and your website", "https://developers.google.com/search/docs/appearance/google-discover"),
         transcript="Scaling AI articles to chase Google Discover? Read this first. At Search Central Live in Zurich on December 4, a Google slide said "
                    "Discover is now aligned to Search signals that precisely target AI slop. Another slide showed a gate: content that breaks policy, "
                    "or fails a quality check, gets filtered out before it reaches the feed. Google's own Discover page already says it uses many of "
                    "the same signals as Search to find helpful, people-first content. So, our three-point Discover check. One. Is it made for readers, "
                    "not just made at scale? Cut the pages nobody would miss. Two. Is the title honest? Google says no clickbait, and no misleading "
                    "titles or images. Three. Is the image big? Google recommends at least 1,200 pixels wide, with max image preview set to large. "
                    "The slides come via Search Engine Journal. The check is ours. Everything else comes straight from Google."),
    dict(slug='one-minute-seo-fixes-13-favorites-button-checks', ep="13", date='2026-12-04', seconds=49, theme='Google favorites',
         title="Before You Add Google's Favorites Button",
         description='Google says a site that readers pick as a favorite is more likely to show for them in Top Stories, AI Mode and AI Overviews. Three checks confirm the site is eligible before the button goes live.',
         source=('Google Search Central, Guide to favorites', 'https://developers.google.com/search/docs/appearance/favorites'),
         transcript="Google just updated its Add to favorites button. Before you add it to your site, run three checks. The prize: when readers pick your site as a favorite, Google says your content is more likely to show in Top Stories, plus AI Mode and AI Overviews, with a Favorite badge. Check one. Search your domain in Google's favorites tool. If it does not show up, stop there. Check two. Only domains and subdomains are eligible. A subfolder, like slash blog, is not. Check three. Did you switch off Search generative AI features in Search Console? Then the badge cannot show in AI Mode or AI Overviews. Pass all three? Add two lines of code and pick a label: source or creator. The three checks are ours. Everything else comes straight from Google's own docs."),
    dict(slug="one-minute-seo-fixes-12-how-a-machine-reads-your-page", ep="12", date="2026-12-04", seconds=64, theme="Semantic SEO",
         title="How a Machine Reads Your Page: 5 NLP Steps for Writers",
         description="Five NLP steps, from words to intent, each with an everyday example and one check for your page: lexical, syntax, semantic, "
                     "discourse and pragmatic. Each step ends on what Google says about search terms, neural matching, passage ranking or BERT.",
         source=("Google Search Central, A guide to Google Search ranking systems", "https://developers.google.com/search/docs/appearance/ranking-systems-guide"),
         guide=("/blog/what-is-semantic-seo/", "Guide to semantic SEO"),
         transcript="Writing pages that need to rank? If a machine can't understand your page, it can't match it to the right searches. Here are the "
                    "five NLP steps it reads in. Follow them while you write. One. Lexical: words and their forms. Running is run, plus an ending. "
                    "Google says using your readers' search terms could help you perform in search. Two. Syntax: who did what. The dog chased the cat. "
                    "Google says useful, well written content likely matters more than any other tip in its SEO guide. Three. Semantic: meaning. Apple, "
                    "the fruit or the company? Google's neural matching matches concepts in pages and searches. Four. Discourse: linked sentences. Sara "
                    "bought a phone. She loves it. Google's passage ranking reads page sections to judge relevance. Five. Pragmatic: intent. Can you open "
                    "the window? That is a request. Google's BERT reads how word combinations express meaning and intent. Google does not publish its "
                    "full pipeline, so treat this as a model. The checks are ours. The quotes are Google's."),
    dict(slug='one-minute-seo-fixes-11-ai-answer-got-your-page-wrong', ep="11", date='2026-12-03', seconds=48, theme='AI Overviews',
         title='AI Answer Got Your Page Wrong? Fix It in This Order',
         description="Start with your own wording, then check who gets the credit, then use the Feedback link under the AI answer. Google's Removals tool is for urgent cases, because it hides the page from all of Google Search.",
         source=('Google Search Central, Attribution and factuality in Search generative AI features', 'https://developers.google.com/search/docs/fundamentals/gen-ai-attribution-factuality'),
         transcript="An AI answer says something wrong about your page? Fix it in this order. On December second, Google folded its AI features page into one guide that links to a fix-it table. Step one: read your own page. Wrong or unclear wording? Update it. Google picks it up on the next crawl, or you can request a recrawl. Step two: is another site credited for your words? If it is a syndication partner, ask them to block indexing. If it is a copier, you may file a DMCA request. Step three: the answer links the wrong source? Use the Feedback link under the AI answer. Urgent? Google offers the Removals tool, but it hides the page from all of Google Search for about six months, not only AI. The order is ours. Everything else comes straight from Google's own docs."),
    dict(slug="one-minute-seo-fixes-10-google-sandbox", ep="10", date="2026-12-02", seconds=59, theme="New sites",
         title="Is Your Client's Site in the Google Sandbox?",
         description="The Google sandbox is an SEO theory from 2004, and Google's John Mueller has said there is no sandbox. "
                     "A 3-question check in URL Inspection, the Performance report and Manual Actions shows whether a new site is new or broken.",
         source=("Google Search Central, Get your website on Google", "https://developers.google.com/search/docs/fundamentals/get-on-google"),
         guide=("/blog/topical-authority-vs-domain-authority/", "Guide to topical and domain authority"),
         transcript="Handling a client's new site that will not rank? Before you blame the Google sandbox, know this. What is the sandbox? It is an SEO "
                    "theory from 2004: a new site ranks for a few weeks, then drops, as if Google keeps it in a sandbox until it earns trust. But "
                    "Google's John Mueller has said it plainly: there is no sandbox. What Google does say: it can take a few weeks for Google to notice a "
                    "new site, and some changes can take several months to show. So, our three-question check. New, or broken? One. Is the page "
                    "indexed? Check URL Inspection. Not indexed is a crawl problem, not a sandbox. Two. Are impressions slowly climbing in the "
                    "Performance report? Then it is just new. Keep publishing. Three. Any manual action? Open the Manual Actions report. So, what do you "
                    "tell your client? Not a sandbox. It is new, or broken, and now you can show which. The check is ours. Everything else comes "
                    "straight from Google."),
    dict(slug='one-minute-seo-fixes-09-linked-is-not-visited', ep="09", date='2026-12-02', seconds=48, theme='AI reports',
         title='Linked Is Not Visited: Read Your AI Overview Clicks',
         description="Search Console's generative AI reports now show clicks and click-through rate. Impression share tells you whether AI answers link to you, and click-through rate tells you whether people visit.",
         source=('Google Search Central Blog, Deeper insights into your Search generative AI performance', 'https://developers.google.com/search/blog/2026/12/search-generative-ai-insights'),
         guide=('/blog/how-to-get-cited-by-chatgpt/', 'Guide to getting cited by ChatGPT and AI Overviews'),
         transcript="Search Console now counts your clicks from AI Overviews. But being linked is not the same as being visited. On December first, Google added clicks and click-through rate to its generative AI reports, for Search and Discover. A new Insights card shows query groups, not single queries, because AI searches are too unique to list. It is rolling out gradually. Each group gets an impression share: the percent of AI answers with a link to you, shown as a range. Our check: share tells you if you are linked. Click-through rate tells you if you are visited. Lots of AI impressions but few clicks? Cited, not visited. Then use Google's tip: study your high click-through pages, and compare. The check is ours. Everything else comes straight from Google's own blog and guide."),
    dict(slug="one-minute-seo-fixes-08-ai-overviews-off-switch", ep="08", date="2026-12-01", seconds=58, theme="AI Overviews",
         title="The AI Overviews Off Switch: Two Switches, Two Jobs",
         description="Search Console's Search generative AI setting removes a site from AI Overviews and AI Mode, while Google-Extended in robots.txt "
                     "controls AI training. Made on 1 December 2026, before the UK regulator's 3 December deadline for the opt-out.",
         source=("Search Console Help, Search generative AI control", "https://support.google.com/webmasters/answer/16908024"),
         guide=("/how-search-works/", "How Google Search works"),
         transcript="Google now has an off switch for AI Overviews. But there are two AI switches, and they do different jobs. The UK competition "
                    "regulator now requires Google to let publishers opt out of its AI search features, with no downranking elsewhere. The deadline is "
                    "December third. Google's switch is already live, worldwide. In Search Console, open Settings, then Search generative AI. Exclude "
                    "your site, and you get no links, traffic or impressions from AI Overviews or AI Mode. But that switch does not stop AI training. "
                    "Training is Google-Extended, a rule in robots.txt. And blocking Google-Extended does not take you out of AI Overviews. Google adds: "
                    "content from other sites will still appear, and it may look similar to yours. So our read: the switch removes your link, not the "
                    "answer. Check the Generative AI performance report before you flip it. The read is ours. Everything else comes straight from Google "
                    "and the UK regulator."),
    dict(slug="one-minute-seo-fixes-07-brand-only-growth", ep="07", date="2026-11-30", seconds=52, theme="Search Console",
         title="Is Your SEO Growth Only Your Brand?",
         description="Search Console's branded queries filter splits searches for your name from everything else. Compare non-branded clicks "
                     "with the same three months last year to see whether SEO reaches people who did not know you yet.",
         source=("Google Search Central Blog, Introducing the branded queries filter in Search Console", "https://developers.google.com/search/blog/2025/11/search-console-branded-filter"),
         transcript="Your Google clicks are going up. But are new people finding you, or only people who already know your name? Search Console has a "
                    "branded queries filter. Branded means searches with your brand name, its typos, or your own products. Non-branded is everything "
                    "else. Google says non-branded queries show how new users find your content, people who had no plan to visit your site. So here is "
                    "our brand-only check. In the Performance report, pick Non-branded. Compare the last three months with the same three months last "
                    "year. If total clicks grew but non-branded did not, your growth came from people who already knew you. Your SEO is not reaching new "
                    "people yet. Two notes. The filter is AI-assisted, so a few queries may be sorted wrong. And it does not change your rankings. It "
                    "only shows them. The check is ours. Everything else comes straight from Google's own docs."),
    dict(slug="one-minute-seo-fixes-06-fake-ai-authors-backfire", ep="06", date="2026-11-30", seconds=46, theme="E-E-A-T",
         title="Fake AI Authors Backfire: The Real-Person Test",
         description="Google's helpful content guide calls AI headshots, made-up names and false credentials a form of deception. "
                     "The real-person test asks whether a stranger can find the author anywhere else, such as a profile, other bylines or a talk.",
         source=("Google Search Central, Creating helpful, reliable, people-first content", "https://developers.google.com/search/docs/fundamentals/creating-helpful-content"),
         guide=("/editorial-policy/", "How my guides are written and checked"),
         transcript="Using an AI headshot and a made-up expert name on your blog? Google calls that deception. Its helpful content guide says "
                    "fabricating creator profiles, with AI-generated headshots, made-up names, or false credentials, is a form of deception. And "
                    "deception makes a page untrustworthy, to people and to Google's automated systems. Google calls it a signal of a low-quality page. "
                    "So here is our real-person test. Can a stranger find this author anywhere else? A real profile, other bylines, a talk? If not, do "
                    "not invent one. Use a real person, with real experience. And if AI helped write the post, Google suggests saying so, where readers "
                    "would expect it. The test is ours. Everything else comes straight from Google's guidelines."),
    dict(slug="one-minute-seo-fixes-05-where-are-my-review-stars", ep="05", date="2026-12-02", seconds=55, theme="Structured data",
         title="Where Are My Review Stars? A 2-Question Check",
         description="Google does not show review stars for reviews a business controls about itself, even with schema or an embedded review widget. "
                     "Store stars come from Google store ratings in Merchant Center, and product reviews on product pages can still qualify.",
         source=("Google Search Central, Review snippet structured data", "https://developers.google.com/search/docs/appearance/structured-data/review-snippet"),
         guide=("/tools/serp-snippet-preview/", "SERP snippet preview tool"),
         transcript="Added five-star review schema to your homepage? Google will not show those stars. Its review snippet rules say: when a business "
                    "controls the reviews about itself, pages with Local Business or Organization markup are not eligible for review stars. That "
                    "includes reviews shown through an embedded Google or Facebook review widget. So, our two-question check. Is the review about you, "
                    "on your own site? Then no stars, schema or not. Is your rating hard-coded, with no reviews people can see on the page? Google says "
                    "do not mark up content readers cannot see. Breaking these rules can bring a manual action that removes your rich results. Want "
                    "stars for your store? Those come from Google store ratings, managed in Merchant Center, not from schema. You usually need about one "
                    "hundred reviews from the last two years. Product reviews, on product pages, can still qualify. The check is ours. Everything else "
                    "comes straight from Google's guidelines."),
    dict(slug="one-minute-seo-fixes-04-stop-fixing-every-404", ep="04", date="2026-11-30", seconds=55, theme="Crawling",
         title="Stop Fixing Every 404 in Search Console",
         description="Google says 404s for pages that are gone do not hurt overall indexing or ranking. Three questions decide whether to restore, "
                     "redirect with a 301 or leave a 404, and the takeaway is that Google can only obey what it can crawl.",
         source=("Google Search Central, Troubleshoot Google Search crawling errors", "https://developers.google.com/search/docs/crawling-indexing/troubleshoot-crawling-errors"),
         guide=("/seo-audit-checklist/", "SEO audit checklist"),
         transcript="Stop fixing every 404 in Search Console. On November 27, Google said 404s for pages that are gone do not hurt your site's overall "
                    "indexing or ranking. And known 404s don't drain crawl budget. Ask three questions. Removed by mistake? Put it back. Moved, or a "
                    "true replacement? 301 redirect it there. Neither? Leave the 404, and drop the URL from your sitemap. Two traps. Redirecting dead "
                    "pages to your home page? Google calls that a soft 404. Blocking them in robots.txt? Google cannot see the 404. Same day, Google "
                    "added: taking a URL out of your sitemap does not stop Google from indexing it. Use noindex. Our takeaway: Google can only obey what "
                    "it can crawl. Block a URL, and it never sees your 404 or your noindex. The three questions and the takeaway are ours. The rules "
                    "are Google's."),
    dict(slug="one-minute-seo-fixes-03-google-ranking-hub", ep="03", date="2026-11-25", seconds=44, theme="Core updates",
         title="Google Will Warn You Before a Core Update",
         description="Google's Search ranking hub, published on 24 November 2026, says significant ranking updates get advance notice. "
                     "Made on 25 November, before the December core update was released on 2 December. Subscribe to the Search Status Dashboard feed, and send update feedback from Search Console with your queries and example URLs.",
         source=("Google Search Central, Our principles for ranking results", "https://developers.google.com/search/docs/ranking/principles-for-ranking-results"),
         guide=("/blog/what-is-a-google-core-update/", "Guide to Google core updates"),
         transcript="Google says it will warn you before a core update. On November 24, Google published its Search ranking hub, and it says "
                    "significant ranking updates get advance notice. The December 2026 core update is already pre-announced, with no exact date yet. "
                    "So do two things. First, subscribe to the Search Status Dashboard feed. The dashboard lists pre-announcements, start dates and "
                    "completion notices. Second, if an update hits your site, verified owners can send feedback in Search Console. Click Submit "
                    "Feedback, and name the update as a hashtag, with your queries and example URLs. One limit: Google reviews feedback in aggregate, "
                    "and says it doesn't lead to manual ranking adjustments for individual URLs."),
    dict(slug="one-minute-seo-fixes-02-block-gptbot-not-oai-searchbot", ep="02", date="2026-11-23", seconds=39, theme="ChatGPT search",
         title="Block GPTBot, Not OAI-SearchBot (ChatGPT Search Visibility)",
         description="OpenAI gives two separate robots.txt controls: GPTBot for model training and OAI-SearchBot for ChatGPT search. "
                     "Disallow GPTBot to opt out of training, and keep OAI-SearchBot allowed to stay visible in ChatGPT search.",
         source=("OpenAI, Overview of OpenAI Crawlers", "https://developers.openai.com/api/docs/bots"),
         guide=("/blog/how-to-get-cited-by-chatgpt/", "Guide to getting cited by ChatGPT"),
         transcript="If your robots.txt blocks every OpenAI bot at once, here's the cost. OpenAI gives you two separate robots.txt controls. "
                    "GPTBot crawls content that may be used to train OpenAI's models. OAI-SearchBot is what shows sites in ChatGPT search. "
                    "OpenAI says sites that block OAI-SearchBot won't be shown in ChatGPT search answers, though they can still appear as "
                    "navigational links. So if you only want to opt out of training, disallow GPTBot and keep OAI-SearchBot allowed. "
                    "OpenAI says search can take about 24 hours to reflect a robots.txt change."),
    dict(slug="one-minute-seo-fixes-01-core-update-drop", ep="01", date="2026-11-23", seconds=31, theme="Core updates",
         title="Core Update Drop? Compare These Two Weeks, Not Yesterday",
         description="Google's three steps for measuring a core update drop: confirm the update has finished, wait a full week, "
                     "then compare that week with the week before the update started.",
         source=("Google Search Central, Google Search's core updates", "https://developers.google.com/search/docs/appearance/core-updates"),
         guide=("/blog/what-is-a-google-core-update/", "Guide to Google core updates"),
         transcript="Traffic dropped during a Google core update? Don't compare yesterday with last week. Google's guidance has three steps. "
                    "First, confirm on the Search Status Dashboard that the update has finished. Second, wait at least one full week after "
                    "it ends. Third, compare that week with the week before the update started, and check Web, Images, Video and the News "
                    "tab separately. The November 2026 core update started on November 10, so check the dashboard for its end date before "
                    "you compare."),
]


def video_card(v: dict, home: bool = False) -> str:
    """One vertical episode card. The hub card carries the transcript; the home card links to it instead."""
    poster = asset(f'/assets/img/videos/{v["slug"]}.webp')
    mp4 = asset(f'/assets/video/{v["slug"]}.mp4')
    guide = (f'<p class="video-guide"><a class="arrow-link" href="{v["guide"][0]}">{esc(v["guide"][1])}</a></p>'
             if v.get("guide") and not home else "")
    extra = (f'<p class="video-guide"><a class="arrow-link" href="/videos/#ep{v["ep"]}">Source and transcript</a></p>' if home else
             f'<details class="video-transcript"><summary>Transcript</summary><p>{esc(v["transcript"])}</p></details>')
    source = "" if home else f'<p class="video-source">Source: <a href="{esc(v["source"][1])}" rel="noopener" target="_blank">{esc(v["source"][0])}</a></p>'
    return (f'<li class="video-card"{"" if home else f' id="ep{v["ep"]}"'}>'
            f'<div class="video-frame"><video controls preload="none" playsinline width="1080" height="1920" poster="{poster}" '
            f'aria-label="One-Minute SEO Fixes episode {v["ep"]}: {esc(v["title"])}"><source src="{mp4}" type="video/mp4"></video></div>'
            f'<div class="video-text">'
            f'<p class="video-meta"><span>Episode {v["ep"]}</span><span>{v["seconds"]} seconds</span><span>{esc(v["theme"])}</span></p>'
            f'<{"h3"} class="video-title">{esc(v["title"])}</h3>'
            f'<p class="video-desc">{esc(v["description"])}</p>'
            f'{source}{guide}{extra}'
            f'</div></li>')


def video_slider_html(home: bool = False) -> str:
    """Video hub: one vertical card per episode in the shared card slider, with source, guide and transcript.
    Home: only the HOME_VIDEOS picks, each linking back to its hub card."""
    picks = [v for ep in HOME_VIDEOS for v in VIDEOS if v["ep"] == ep] if home else VIDEOS
    cards = [video_card(v, home) for v in picks]
    label = "Featured One-Minute SEO Fixes episodes" if home else "One-Minute SEO Fixes episodes, newest first"
    prev = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M19 12H5M11 6l-6 6 6 6"/></svg>'
    nxt = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
    return ('<div class="edge video-slider" data-carousel>\n'
            f'<ul class="edge-track video-track" role="list" tabindex="0" aria-label="{label}">\n'
            + "\n".join(cards) + "\n</ul>\n"
            '<div class="edge-nav js-only">'
            f'<button class="edge-btn" type="button" data-dir="-1" aria-label="Previous video">{prev}</button>'
            f'<button class="edge-btn" type="button" data-dir="1" aria-label="Next video">{nxt}</button>'
            '</div>\n</div>')


# Episodes featured on the home page, in this order. Each links to its card on /videos/.
HOME_VIDEOS = ["12", "08", "10", "05"]


def video_node(v: dict, page_path: str) -> dict:
    """The VideoObject for one episode on the page at `page_path`."""
    return video_nodes({"path": page_path}, [v])[0]


def video_nodes(page: dict, videos: list[dict] | None = None) -> list[dict]:
    """One VideoObject per episode, so search engines can index the self-hosted videos."""
    return [{
        "@type": "VideoObject",
        "@id": absolute(page["path"]) + f'#ep{v["ep"]}',
        "name": v["title"],
        "description": v["description"],
        "thumbnailUrl": [absolute(f'/assets/img/videos/{v["slug"]}.jpg'), absolute(f'/assets/img/videos/{v["slug"]}.webp')],
        "uploadDate": f'{v["date"]}T00:00:00+05:45',
        "duration": f'PT{v["seconds"]}S',
        "contentUrl": absolute(f'/assets/video/{v["slug"]}.mp4'),
        "inLanguage": "en-US",
        "transcript": v["transcript"],
        "creator": person_ref(),
        "citation": v["source"][1],
        "isPartOf": {"@type": "CreativeWorkSeries", "name": "One-Minute SEO Fixes"},
    } for v in (VIDEOS if videos is None else videos)]


# Case studies, newest first. Clients stay anonymous: a broad entity, never a name, logo or link.
CASE_STUDIES = [
    dict(path="/case-studies/google-core-and-spam-updates/", image="case-study-google-updates",
         date="2026-12-02", client="US closet and storage brand", status="No lasting loss in 9 updates",
         title="Google Core and Spam Updates: 16 Months of Clicks",
         description="A US closet and storage brand's Google clicks held through 4 core and 5 spam updates, with monthly technical audits, and its best month came last."),
    dict(path="/case-studies/diesel-turbocharger-collection-page/", image="case-study-turbocharger-collection",
         date="2026-11-18", client="US diesel parts store", status="#1 for 3 US searches",
         title="Turbocharger Collection Page: Before and After",
         description="A US diesel parts store's collection page moved from around position 20 to #1 for 3 US searches, with AI Overview citations, after a semantic rewrite."),
]


# Free standalone tools, newest first. Tools that live inside blog posts stay with their posts.
TOOLS = [
    dict(path="/tools/serp-snippet-preview/", image="serp-snippet-preview", label="Tool page",
         title="SERP Snippet Preview Tool",
         description="Preview a title and meta description as Google shows them on desktop and mobile, with pixel meters and cut-off marks."),
]


def tool_cards_html(wide: bool = False, limit: int | None = None) -> str:
    """Tool cards: the Tools page uses a grid, the home Resources tab the wide blog-card layout."""
    cards = []
    for t in TOOLS[:limit]:
        src = asset(f'{BLOG_IMG}/{t["image"]}.webp')
        img = f'<img src="{src}" width="1600" height="840" alt="" loading="lazy" decoding="async">'
        meta = f'<span class="feature-meta"><span>{esc(t["label"])}</span><span>Free, runs in your browser</span></span>'
        more = "Open the tool"
        if wide:
            cards.append(f'<li class="feature-card"><a href="{t["path"]}">{img}<span class="feature-text">'
                         f'<span class="feature-tags"><span>Free tool</span></span>{meta}'
                         f'<span class="feature-title">{esc(t["title"])}</span>'
                         f'<span class="feature-desc">{esc(t["description"])}</span>'
                         f'<span class="feature-more">{more}</span></span></a></li>')
        else:
            cards.append(f'<li class="chk-card"><a href="{t["path"]}">{img}<span class="chk-card-text">{meta}'
                         f'<span class="chk-card-title">{esc(t["title"])} <span aria-hidden="true">&#8599;</span></span>'
                         f'<span class="chk-card-desc">{esc(t["description"])}</span></span></a></li>')
    cls = "feature-posts" if wide else "chk-cards"
    return f'<ul class="{cls}" role="list">\n' + "\n".join(cards) + "\n</ul>"


def case_study_cards_html(wide: bool = False) -> str:
    """Case study cards: the hub page uses a grid, the home page the wide blog-card layout."""
    cards = []
    for c in CASE_STUDIES:
        src = asset(f'{BLOG_IMG}/{c["image"]}.webp')
        img = f'<img src="{src}" width="1600" height="840" alt="" loading="lazy" decoding="async">'
        meta = (f'<span class="feature-meta"><time datetime="{c["date"]}">{human_date(c["date"])}</time>'
                f'<span>{esc(c["client"])}</span><span>{esc(c["status"])}</span></span>')
        if wide:
            cards.append(f'<li class="feature-card"><a href="{c["path"]}">{img}<span class="feature-text">'
                         f'<span class="feature-tags"><span>Case study</span></span>{meta}'
                         f'<span class="feature-title">{esc(c["title"])}</span>'
                         f'<span class="feature-desc">{esc(c["description"])}</span>'
                         f'<span class="feature-more">Read the case study</span></span></a></li>')
        else:
            cards.append(f'<li class="chk-card"><a href="{c["path"]}">{img}<span class="chk-card-text">{meta}'
                         f'<span class="chk-card-title">{esc(c["title"])} <span aria-hidden="true">&#8599;</span></span>'
                         f'<span class="chk-card-desc">{esc(c["description"])}</span></span></a></li>')
    cls = "feature-posts" if wide else "chk-cards"
    return f'<ul class="{cls}" role="list">\n' + "\n".join(cards) + "\n</ul>"


def checklist_cards_html(wide: bool = False) -> str:
    """Checklist cards: the hub page uses a grid, the home Resources tab the wide blog-card layout."""
    cards = []
    for c in CHECKLISTS:
        src = asset(f'{BLOG_IMG}/{c["image"]}.webp')
        img = f'<img src="{src}" width="1600" height="840" alt="" loading="lazy" decoding="async">'
        meta = (f'<span class="feature-meta"><span>{esc(SITE["name"])}</span>'
                f'<time datetime="{c["date"]}">{human_date(c["date"])}</time><span>{c["checks"]} checks</span></span>')
        if wide:
            cards.append(f'<li class="feature-card"><a href="{c["path"]}">{img}<span class="feature-text">'
                         f'<span class="feature-tags"><span>Checklist</span></span>{meta}'
                         f'<span class="feature-title">{esc(c["title"])}</span>'
                         f'<span class="feature-desc">{esc(c["description"])}</span>'
                         f'<span class="feature-more">Open the checklist</span></span></a></li>')
        else:
            cards.append(f'<li class="chk-card"><a href="{c["path"]}">{img}<span class="chk-card-text">{meta}'
                         f'<span class="chk-card-title">{esc(c["title"])} <span aria-hidden="true">&#8599;</span></span>'
                         f'<span class="chk-card-desc">{esc(c["description"])}</span></span></a></li>')
    cls = "feature-posts" if wide else "chk-cards"
    return f'<ul class="{cls}" role="list">\n' + "\n".join(cards) + "\n</ul>"


def featured_posts_html(posts: list[dict], limit: int | None = None) -> str:
    """Home page Resources tab: every post as the same wide card (image left, text right), in a slider."""
    if not posts:
        return '<p class="section-note">The first guides are on their way.</p>'
    cards = []
    for p in posts[:limit]:
        image = ""
        if p.get("image"):
            src = asset(f'{BLOG_IMG}/{p["image"]}.webp')
            image = f'<img src="{src}" width="1600" height="840" alt="" loading="lazy" decoding="async">'
        tags = "".join(f"<span>{esc(t)}</span>" for t in p.get("tags", [p["section"]] if p.get("section") else []))
        cards.append(
            f'<li class="feature-card"><a href="{p["path"]}">{image}<span class="feature-text">'
            f'<span class="feature-tags">{tags}</span>'
            f'<span class="feature-meta"><time datetime="{p["date"]}">{human_date(p["date"])}</time>'
            f'<span>{p["minutes"]} min read</span></span>'
            f'<span class="feature-title">{esc(p["title"])}</span>'
            f'<span class="feature-desc">{esc(p["description"])}</span>'
            f'<span class="feature-more">Read the guide</span></span></a></li>'
        )
    prev = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M19 12H5M11 6l-6 6 6 6"/></svg>'
    nxt = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
    return ('<div class="edge post-slider" data-carousel>\n'
            '<ul class="edge-track feature-posts" role="list" tabindex="0" aria-label="Semantic SEO guides, newest first">\n'
            + "\n".join(cards) + "\n</ul>\n"
            '<div class="edge-nav js-only">'
            f'<button class="edge-btn" type="button" data-dir="-1" aria-label="Previous guide">{prev}</button>'
            f'<button class="edge-btn" type="button" data-dir="1" aria-label="Next guide">{nxt}</button>'
            '</div>\n</div>')


def byline(post: dict) -> str:
    photo = asset("/assets/img/dil-bahadur-bk.webp")
    updated = ""
    if post["updated"] != post["date"]:
        updated = f'<span>Updated <time datetime="{post["updated"]}">{human_date(post["updated"])}</time></span>'
    return f"""<div class="byline">
      <img class="byline-photo" src="{photo}" width="48" height="48" alt="">
      <p class="byline-who"><a href="/about/" rel="author">{esc(SITE["name"])}</a><span>{esc(SITE["jobTitle"])}</span></p>
      <p class="byline-meta"><span>Published <time datetime="{post["date"]}">{human_date(post["date"])}</time></span>{updated}<span class="byline-read">{icon("clock")}{post["minutes"]} min read</span></p>
    </div>"""


def author_box() -> str:
    """Written-by box under every post: who wrote it, why they know the topic, where to find them."""
    photo = asset("/assets/img/dil-bahadur-bk.webp")
    method = SITE["methodologies"][0]
    return f"""<aside class="author-box" aria-labelledby="author-name">
      <img class="author-photo" src="{photo}" width="112" height="112" alt="Portrait of {esc(SITE["name"])}" loading="lazy">
      <div>
        <p class="author-kicker">Written by</p>
        <p class="author-name" id="author-name"><a href="/about/" rel="author">{esc(SITE["name"])}</a></p>
        <p class="author-role">{esc(SITE["jobTitle"])}, {SITE["countryName"]}</p>
        <p class="author-bio">I'm {esc(SITE["name"])}, a semantic SEO consultant from Nepal. I plan websites around entities and topical maps, then strengthen them with technical, local, on-page and off-page SEO. My SEO career started in December 2023, and my method follows the {esc(method["name"])} methodology I learned from {esc(method["by"])}.</p>
        <p class="author-links"><a href="/about/">About me</a><a href="{esc(SITE["linkedin"])}" rel="me noopener" target="_blank">LinkedIn</a><a href="/profiles/">All profiles</a><a href="/editorial-policy/">How I research</a><a href="/contact/" data-open-form>Hire Me</a></p>
      </div>
    </aside>"""


def related_links() -> str:
    return """<nav class="post-related" aria-label="Keep reading">
      <p class="label">Keep reading</p>
      <ul>
        <li><a href="/how-search-works/"><span>Guide</span>How search works, from a query to an AI answer</a></li>
        <li><a href="/expertise/#semantic-seo"><span>Expertise</span>Semantic and entity SEO</a></li>
        <li><a href="/expertise/#glossary"><span>Glossary</span>SEO terms in plain words</a></li>
      </ul>
    </nav>"""


def share_html(post: dict) -> str:
    """Share row: plain share links, plus a Copy link button that only shows with JavaScript."""
    url = absolute(post["path"])
    u, t = urllib.parse.quote(url, safe=""), urllib.parse.quote(post["title"], safe="")
    links = [
        ("x", "X", f"https://x.com/intent/tweet?url={u}&text={t}"),
        ("linkedin", "LinkedIn", f"https://www.linkedin.com/sharing/share-offsite/?url={u}"),
        ("facebook", "Facebook", f"https://www.facebook.com/sharer/sharer.php?u={u}"),
        ("whatsapp", "WhatsApp", f"https://wa.me/?text={t}%20{u}"),
    ]
    items = [f'<li><a href="{esc(href)}" target="_blank" rel="noopener">{icon(name)}<span>{label}</span></a></li>'
             for name, label, href in links]
    items.append(f'<li><a href="{esc(f"mailto:?subject={t}&body={u}")}">{icon("email")}<span>Email</span></a></li>')
    items.append(f'<li class="share-copy"><button type="button" data-copy="{esc(url)}">{icon("copy")}<span aria-live="polite">Copy link</span></button></li>')
    joined = "\n      ".join(items)
    return f"""<nav class="post-share" aria-label="Share this guide">
      <p class="post-share-label">Share</p>
      <ul>
      {joined}
      </ul>
    </nav>"""


def takeaways_html(post: dict) -> str:
    """Key takeaways box at the top of the article, from the post header's `takeaways`.
    With a `summary`, it becomes a hybrid summary: the direct answer first, then the key facts."""
    if not post.get("takeaways"):
        return ""
    items = "\n".join(f'        <li>{icon("check")}<span>{mdpost.inline(t)}</span></li>' for t in post["takeaways"])
    title = "Summary" if post.get("summary") else "Key takeaways"
    lead = f'\n      <p class="post-takeaways-lead">{mdpost.inline(post["summary"])}</p>' if post.get("summary") else ""
    return f"""<aside class="post-takeaways" aria-labelledby="takeaways-title">
      <p class="post-takeaways-title" id="takeaways-title">{title}</p>{lead}
      <ul>
{items}
      </ul>
    </aside>"""


def side_toc_html(post: dict) -> str:
    """'On this page' sidebar with every h2 and its h3s. The links work without
    JavaScript; site.js marks the section in view."""
    groups: list[tuple[str, list[str]]] = []
    for level, label, hid in post.get("headings", []):
        link = f'<a href="#{hid}">{label}</a>'
        if level == 3 and groups:
            groups[-1][1].append(link)
        elif level in (2, 3):
            groups.append((link, []))
    if not groups:
        return ""
    rows = "\n".join(
        f'        <li>{link}' + (f'<ol>{"".join(f"<li>{s}</li>" for s in subs)}</ol>' if subs else "") + "</li>"
        for link, subs in groups
    )
    return f"""<nav class="post-side" aria-label="On this page">
      <div class="post-side-inner" data-post-toc>
        <p class="post-side-title">{icon("list")}On this page</p>
        <ol class="post-side-list">
{rows}
        </ol>
      </div>
    </nav>"""


def post_body(post: dict) -> str:
    source = ""
    if post.get("linkedin"):
        source = (
            f'<p class="post-source">First published on '
            f'<a href="{esc(post["linkedin"])}" rel="noopener" target="_blank">LinkedIn</a>.</p>'
        )
    kicker = ""
    if post.get("section"):
        kicker = f'\n    <p class="kicker"><span class="dot" aria-hidden="true"></span>{esc(post["section"])} guide</p>'
    cover = ""
    if post.get("image"):
        webp = asset(f'{BLOG_IMG}/{post["image"]}.webp')
        jpg = asset(f'{BLOG_IMG}/{post["image"]}.jpg')
        cover = f"""
<section class="frame post-cover-frame">
  <div class="body">
    <figure class="post-cover"><picture><source type="image/webp" srcset="{webp}"><img src="{jpg}" width="1200" height="630" alt="{esc(post.get("imageAlt", post["title"]))}" fetchpriority="high"></picture></figure>
  </div>
</section>"""
    return f"""<article class="post">
<section class="frame page-head post-head">
  <div class="body">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><a href="/blog/">Blog</a><span>/</span><span aria-current="page">{esc(post["title"])}</span></nav>{kicker}
    <h1 class="page-title">{esc(post["title"])}</h1>
    <p class="lede">{esc(post["description"])}</p>
    {byline(post)}
    {share_html(post)}
  </div>
</section>{cover}
<section class="frame post-main">
  <div class="body post-layout">
    <div class="post-content">
    {takeaways_html(post)}
    <div class="prose post-body">
{post["body_html"]}
{source}
    </div>
    {author_box()}
    {related_links()}
    </div>
    {side_toc_html(post)}
  </div>
</section>
</article>"""


def post_node(post: dict) -> dict:
    url = absolute(post["path"])
    image = absolute(post.get("og_image", OG_IMAGE))
    node = {
        "@type": "BlogPosting",
        "@id": url + "#article",
        "headline": post["title"],
        "description": post["description"],
        "datePublished": post["date"],
        "dateModified": post["updated"],
        "author": person_ref(),
        "publisher": person_ref(),
        "mainEntityOfPage": url,
        "image": {"@type": "ImageObject", "url": image, "width": 1200, "height": 630},
        "inLanguage": "en",
        "wordCount": post["words"],
        "timeRequired": f'PT{post["minutes"]}M',
    }
    if post.get("section"):
        node["articleSection"] = post["section"]
    if post.get("keywords"):
        node["keywords"] = post["keywords"]
    for key in ("about", "mentions"):
        if post.get(key):
            node[key] = [dict({"@type": "Thing"}, **thing) for thing in post[key]]
    # Sources are named in the text without links; their URLs live in the
    # post header as `citations`. Older posts fall back to their inline links.
    citations = post.get("citations") or post.get("links")
    if citations:
        node["citation"] = citations
    if post.get("linkedin"):
        node["isBasedOn"] = post["linkedin"]
    eps = re.findall(r'class="post-video" data-ep="(\d+)"', post["body_html"])
    if eps:
        node["video"] = [video_node(v, post["path"]) for ep in eps for v in VIDEOS if v["ep"] == ep]
    return node


# ---------------------------------------------------------------- build

def write(path: str, text: str) -> None:
    if path == "/":
        target = ROOT / "index.html"
    elif path == "/404":
        target = ROOT / "404.html"
    else:
        target = ROOT / path.strip("/") / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8", newline="\n")


def build() -> None:
    posts = load_posts()
    tokens = {
        "faq": faq_html(),
        "seoExpertFaq": faq_html(SEO_EXPERT_FAQ),
        "seoExpertServices": service_explorer_html(),
        "seoExpertJs": asset("/assets/js/seo-expert.js"),
        "glossary": glossary_html(),
        "profiles": profiles_html(True),
        "profileTiles": profiles_html(False),
        "posts": posts_list_html(posts),
        "featuredPosts": featured_posts_html(posts),
        "checklistCards": checklist_cards_html(),
        "toolCards": tool_cards_html(),
        "toolFeature": tool_cards_html(wide=True, limit=3),
        "checklistFeature": checklist_cards_html(wide=True),
        "caseStudyCards": case_study_cards_html(),
        "caseStudyFeature": case_study_cards_html(wide=True),
        "videoSlider": video_slider_html(),
        "homeVideos": video_slider_html(home=True),
        "videoCount": str(len(VIDEOS)),
        "gamesEngineJs": asset("/assets/js/games/engine.js"),
        "gamesDataJs": asset("/assets/js/games/data-level1.js"),
        "gameEntityOrKeywordJs": asset("/assets/js/games/entity-or-keyword.js"),
        "gameGlossaryMatchJs": asset("/assets/js/games/glossary-match.js"),
        "gameTripleBuilderJs": asset("/assets/js/games/triple-builder.js"),
        "email": SITE["email"],
        "phone": SITE["phone"],
        "phoneHref": SITE["phoneHref"],
        "linkedin": SITE["linkedin"],
        "linkedinActivity": SITE["linkedinActivity"],
        "profileCount": str(len(SITE["profiles"])),
        **resume_tokens(),
    }
    indexed = []

    for page in PAGES:
        body = fill((SRC / "pages" / page["body"]).read_text(encoding="utf-8"), tokens)
        noindex = page["kind"] == "blog" and not posts
        # Home carries the WebSite node (Google reads the site name from it); every other page carries
        # a breadcrumb, which Google only accepts with at least two items (Home plus the page).
        if page["path"] == "/":
            graph = [website_node(), webpage_node(page)]
        else:
            graph = [breadcrumb_node(page, page.get("trail", []) + [(page["crumb"], page["path"])])]
        if page.get("service"):
            graph += service_page_nodes(page, body)
        if page.get("videos"):
            graph = (graph or []) + video_nodes(page)
        current = page["trail"][0][1] if page.get("trail") else page["path"]
        write(page["path"], head(page, schema_blocks(page, body, graph), noindex) + "\n" + header(current) + "\n" + body + "\n" + footer())
        if not noindex:
            indexed.append((page["path"], max(page["updated"], LAYOUT_UPDATED)))

    for post in posts:
        page = dict(post, title=post["title_tag"])
        trail = [("Blog", "/blog/"), (post["title"], post["path"])]
        write(post["path"], head(page, schema_blocks(page, graph=[post_node(post), breadcrumb_node(page, trail)])) + "\n" + header("/blog/") + "\n" + post_body(post) + "\n" + footer())
        indexed.append((post["path"], max(post["updated"], LAYOUT_UPDATED)))

    not_found = dict(path="/404", kind="page", updated="2026-10-10",
                     title=f'Page Not Found | {SITE["name"]}',
                     description="This page does not exist. Head back to the home page of Dil Bahadur B.K.")
    body404 = (SRC / "pages" / "404.html").read_text(encoding="utf-8")
    write("/404", head(not_found, schema_blocks(not_found), noindex=True) + "\n" + header("") + "\n" + body404 + "\n" + footer())

    for old, new in REDIRECTS.items():
        write(old, redirect_html(new))

    urls = "\n".join(
        f"  <url><loc>{absolute(p)}</loc><lastmod>{d}</lastmod></url>" for p, d in indexed
    )
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}\n</urlset>\n",
        encoding="utf-8", newline="\n",
    )
    (ROOT / "robots.txt").write_text(
        "# Search engines and AI assistants are welcome to crawl and cite this site.\n"
        "User-agent: *\nAllow: /\n\n"
        f"Sitemap: {BASE}/sitemap.xml\n",
        encoding="utf-8", newline="\n",
    )
    llms = [
        f"# {SITE['name']}",
        "",
        f"> {SITE['jobTitle']} in {SITE['countryName']}. "
        "Specializes in semantic and entity-based SEO, topical authority, technical SEO, local SEO, "
        "programmatic SEO and optimization for AI search (GEO and AEO).",
        "",
        "## Pages",
        "",
    ]
    for page in PAGES:
        if page["kind"] == "blog" and not posts:
            continue
        llms.append(f"- [{page['crumb']}]({absolute(page['path'])}): {page.get('summary', page['description'])}")
    if posts:
        llms += ["", "## Blog posts", ""]
        llms += [f"- [{p['title']}]({absolute(p['path'])}): {p['description']}" for p in posts]
    llms += ["", "## Profiles", ""]
    llms += [f"- [{p['platform']}]({p['url']})" for p in SITE["profiles"]]
    (ROOT / "llms.txt").write_text("\n".join(llms) + "\n", encoding="utf-8", newline="\n")

    print(f"built {len(PAGES)} pages, {len(posts)} posts, 404, sitemap ({len(indexed)} urls), robots.txt, llms.txt")


if __name__ == "__main__":
    build()
