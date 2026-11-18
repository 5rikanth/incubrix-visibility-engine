import httpx

from visibility import audit


HTML = """<!doctype html><html lang="en"><head><title>IncuBrix - AI studio for creators</title>
<meta name="description" content="Turn one long video into clips, captions and posts for every platform in minutes.">
<link rel="canonical" href="https://example.com/"><meta name="viewport" content="width=device-width">
<meta property="og:title" content="IncuBrix"><script type="application/ld+json">{"@context":"https://schema.org",
"@type":"Organization","name":"IncuBrix","url":"https://example.com"}</script>
<script>var big = 1;</script></head><body><h1>Make more videos</h1><img src="a.png"><a href="/pricing">Pricing</a>
<a href="https://other.com/x">x</a></body></html>"""


def test_page_parser_extracts_seo_fields():
    p = audit.PageParser()
    p.feed(HTML)
    assert p.title == "IncuBrix - AI studio for creators"
    assert p.lang == "en" and p.meta["description"][0].startswith("Turn one")
    items, errs = audit.parse_jsonld(p.jsonld)
    assert not errs and items[0]["@type"] == "Organization"
    assert [t for h, t in p.headings if h == "h1"] == ["Make more videos"]
    assert p.images and "alt" not in p.images[0]


def test_audit_end_to_end_with_mock_site(tmp_path, monkeypatch):
    pages = {"/": HTML, "/pricing": HTML.replace("Make more videos", "Pricing"),
             "/robots.txt": "User-agent: *\nAllow: /\nSitemap: https://example.com/sitemap.xml\n",
             "/sitemap.xml": '<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                             '<url><loc>https://example.com/</loc></url></urlset>'}

    def handler(req: httpx.Request):
        if req.url.scheme == "http" or req.url.host.startswith("www."):
            return httpx.Response(301, headers={"location": "https://example.com" + req.url.path})
        body = pages.get(req.url.path)
        if body is None:
            return httpx.Response(404, text="not found")
        ctype = "text/html" if body.startswith("<") and "urlset" not in body else "text/plain"
        return httpx.Response(200, text=body, headers={"content-type": ctype})

    real = httpx.Client
    monkeypatch.setattr(audit.httpx, "Client", lambda **kw: real(transport=httpx.MockTransport(handler), **kw))
    monkeypatch.setattr(audit.Fetcher, "__init__", _fast_init(audit.Fetcher.__init__))
    rd = audit.run_audit("https://example.com", tmp_path / "data", tmp_path / "reports", psi=False)
    text = (rd / "audit.md").read_text()
    assert "llms.txt present | **fail**" in text                  # missing llms.txt is reported
    assert "one canonical host" in text and "unknown URLs return 404" in text
    assert (rd / "findings.csv").exists()


def _fast_init(orig):
    def init(self, out, delay=1.0):
        orig(self, out, delay=0)
    return init


def test_targets_clean_and_classify():
    from visibility import targets as t
    assert t.clean("https://www.Example.com/blog/x/?utm_source=openai&id=3") == "https://example.com/blog/x?id=3"
    assert t.page_type("https://www.reddit.com/r/podcasting/comments/1", "") == "community thread"
    assert t.page_type("https://site.com/blog/best-ai-clip-tools", "12 Best AI Clip Tools") == "list / comparison article"
    assert t.owner("https://opus.pro/tools/x") == "competitor"
    assert t.owner("https://support.google.com/youtube/answer/1") == "platform / reference"
    raw = {"normalised": {"citations": [{"url": "https://a.com/x?utm_source=openai", "title": "A"},
                                         {"url": "https://www.google.com/goto?url=abc", "title": "B"}]}}
    assert t.cited_urls(raw, "openai") == [("https://a.com/x?utm_source=openai", "A")]


def test_find_competitors():
    from visibility.scoring import find_competitors
    assert find_competitors("Try Descript or OpusClip, not IncuBrix") == ["Descript", "OpusClip"]


def test_pages_build_and_checks(tmp_path):
    from visibility import pages
    md = """---
id: P01
title: "How to Turn a Podcast Into Short Video Clips"
seo_title: "How to Turn a Podcast Into Video Clips"
slug: guides/a
meta_description: "Turn a podcast episode into vertical video clips in 6 steps: pick moments, keep them short, add captions."
primary_query: "how to turn a podcast into video clips"
date_published: "2026-11-23"
claims_to_verify:
  - "feature X"
---

# How to Turn a Podcast Into Short Video Clips

To turn a podcast into video clips, pick moments and cut them. Then post them.

## FAQ

**How long should a clip be?**
Under 3 minutes.

## Sources

- [A](https://a.com) [B](https://b.com) [C](https://c.com)

[x](b) [y](c) [z](d)
"""
    (tmp_path / "P01-a.md").write_text(md)
    for n in "bcd":
        (tmp_path / f"P0{ord(n) - 96}-{n}.md").write_text(md.replace("P01", f"P0{ord(n) - 96}").replace("guides/a", f"guides/{n}").replace("(b)", "(a)").replace(f"({n})", "(a)"))
    out = pages.build(tmp_path)
    assert out.exists()
    items = pages.jsonld(*pages.parse_front_matter(md), "https://incubrix.com")
    assert [i["@type"] for i in items] == ["Article", "FAQPage", "BreadcrumbList"]
    assert not pages.validate_jsonld(items)
    assert items[1]["mainEntity"][0]["acceptedAnswer"]["text"] == "Under 3 minutes."
    assert "- [ ] feature X" in (tmp_path / "claims_to_verify.md").read_text()


def test_fix_validators():
    from visibility import fixes as fx
    assert not fx.validate_llms("# X\n\n> summary\n\n## Docs\n\n- [A](https://a.com/x): about A\n")
    assert fx.validate_llms("no title\n- [A](http://a.com)")
    sm = ('<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
          '<url><loc>https://a.com/</loc><lastmod>2026-11-23</lastmod></url></urlset>')
    assert not fx.validate_sitemap(sm)
    assert fx.validate_sitemap(sm.replace("<lastmod>2026-11-23</lastmod>", ""))
    snip = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"FAQPage","mainEntity":'
            '[{"@type":"Question","name":"Is it free?","acceptedAnswer":{"@type":"Answer","text":"Yes, there is a free plan."}}]}</script>')
    items = fx.extract_jsonld(snip)
    assert not fx.validate_jsonld(items, "<p>Is it free?</p><p>Yes, there is a free plan.</p>")
    assert fx.validate_jsonld(items, "<p>Is it free?</p><p>No.</p>")        # answer must match the live page
