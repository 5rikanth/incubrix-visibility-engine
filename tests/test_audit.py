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
