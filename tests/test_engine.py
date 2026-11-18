"""Tests with the mock engine and canned provider responses: no network, no keys."""
import csv
import json
from pathlib import Path

import pytest

from visibility import providers
from visibility.__main__ import main
from visibility.questions import acceptable, categorise, select
from visibility.scoring import score
from visibility.store import Store


def write_questions(path: Path, n=5):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["question_id", "question", "category", "source_type", "source_detail",
                                          "source_url", "collected_at", "seed"])
        w.writeheader()
        for i in range(n):
            w.writerow({"question_id": f"q{i+1:03d}", "question": f"how to turn podcast {i} into clips",
                        "category": "repurposing", "source_type": "people_also_ask", "source_detail": "test",
                        "source_url": "https://example.com", "collected_at": "2026-11-18", "seed": "x"})


def test_scoring_brand_and_competitors():
    out = {"answer_text": "Try OpusClip first, or IncuBrix (incubrix.com). CapCut is free.",
           "citations": [{"url": "https://incubrix.com/x", "domain": "incubrix.com", "title": ""},
                         {"url": "https://www.opus.pro/a", "domain": "opus.pro", "title": ""}]}
    s = score("openai", out)
    assert s["mentioned"] and s["cited"] and s["first_mention_rank"] == 2
    assert s["competitors"] == ["CapCut", "OpusClip"] and s["score"] == 80


def test_scoring_google_position():
    out = {"organic": [{"position": 1, "domain": "opus.pro"}, {"position": 7, "domain": "incubrix.com"}]}
    s = score("google", out)
    assert s["google_position"] == 7 and s["score"] == 60 and s["competitor_domains"] == ["OpusClip"]


def test_no_false_brand_match():
    assert not score("openai", {"answer_text": "incubator bricks and brixton"})["mentioned"]


def test_redirect_resolution():
    assert providers.resolve_google_redirect(
        "https://www.google.com/goto?url=https%3A%2F%2Fexample.com%2Fa") == "https://example.com/a"


def test_question_filters_and_selection():
    assert acceptable("how to turn a podcast into youtube shorts")
    assert not acceptable("capcut login")
    assert categorise("opus clip vs descript") == "comparison"
    cands = [{"question": q, "source_type": "google_autocomplete",
              "seed": "s", "source_detail": "", "source_url": "u", "collected_at": ""}
             for q in ("how to add captions to videos", "how to add captions to a video", "how to add caption to video")]
    cands += [{"question": "opus clip vs descript for podcasts", "source_type": "people_also_ask", "seed": "s",
               "source_detail": "", "source_url": "u", "collected_at": ""}]
    chosen = select(cands, 10)
    assert len(chosen) == 2  # near-duplicates collapsed
    assert {c["category"] for c in chosen} == {"captions", "comparison"}


def test_run_is_idempotent_and_reports(tmp_path, capsys):
    data = tmp_path / "data"
    data.mkdir()
    write_questions(data / "questions.csv", 6)
    env = tmp_path / ".env"
    env.write_text("")
    main(["--env", str(env), "--data", str(data), "run", "--run-id", "d1", "--engines", "mock",
          "--assistant-markets", "us,uk"])
    st = Store(data)
    assert len(st.rows("d1")) == 12 and all(r["status"] == "ok" for r in st.rows("d1"))
    main(["--env", str(env), "--data", str(data), "run", "--run-id", "d1", "--engines", "mock",
          "--assistant-markets", "us,uk"])
    assert '"planned": 0' in capsys.readouterr().out          # rerun: nothing repeated
    main(["--env", str(env), "--data", str(data), "run", "--run-id", "d2", "--engines", "mock",
          "--assistant-markets", "us,uk"])
    out = tmp_path / "reports"
    main(["--env", str(env), "--data", str(data), "report", "--run-id", "d2", "--compare", "d1", "--out", str(out)])
    md = (out / "d2" / "report.md").read_text()
    assert "Day-to-day comparison" in md and "OpusClip" in md
    rows = list(csv.DictReader(open(out / "d2" / "visibility.csv")))
    assert len(rows) == 12 and all(Path(data / r["raw_path"]).exists() for r in rows)
    main(["--env", str(env), "--data", str(data), "brief", "--question-id", "q001", "--run-id", "d2",
          "--out", str(tmp_path / "briefs")])
    assert "Page brief" in (tmp_path / "briefs" / "q001.md").read_text()


def test_errors_are_stored_and_retried(tmp_path, monkeypatch):
    data = tmp_path / "data"
    data.mkdir()
    write_questions(data / "questions.csv", 2)
    calls = {"n": 0}

    def flaky(q, m, s):
        calls["n"] += 1
        if calls["n"] == 1:
            raise providers.EngineError("HTTP 500 boom")
        return providers.mock_engine(q, m, s)
    monkeypatch.setitem(providers.ENGINES, "mock", flaky)
    import visibility.runner as runner
    monkeypatch.setitem(runner.ENGINES, "mock", flaky)
    env = tmp_path / ".env"
    env.write_text("")
    main(["--env", str(env), "--data", str(data), "run", "--run-id", "r", "--engines", "mock"])
    st = Store(data)
    assert sorted(r["status"] for r in st.rows("r")) == ["error", "ok"]
    main(["--env", str(env), "--data", str(data), "run", "--run-id", "r", "--engines", "mock"])
    assert all(r["status"] == "ok" for r in st.rows("r"))


def test_missing_key_is_reported(tmp_path):
    data = tmp_path / "data"
    data.mkdir()
    write_questions(data / "questions.csv", 1)
    env = tmp_path / ".env"
    env.write_text("")
    with pytest.raises(SystemExit, match="Missing API key"):
        main(["--env", str(env), "--data", str(data), "run", "--run-id", "x", "--engines", "openai"])


CANNED = {
    "openai": {"model": "gpt-5-mini", "output": [{"type": "web_search_call"}, {"type": "message", "content": [
        {"type": "output_text", "text": "OpusClip and IncuBrix both work.", "annotations": [
            {"type": "url_citation", "url": "https://www.incubrix.com/?utm_source=openai", "title": "IncuBrix"}]}]}]},
    "gemini": {"modelVersion": "gemini-2.5-flash", "candidates": [{"content": {"parts": [{"text": "Use Descript."}]},
               "groundingMetadata": {"webSearchQueries": ["x"], "groundingChunks": [
                   {"web": {"uri": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/abc",
                            "title": "descript.com"}}]}}]},
    "perplexity": {"model": "pplx", "output": [
        {"type": "search_results", "results": [{"id": 1, "url": "https://vizard.ai/blog", "title": "Vizard"}]},
        {"type": "message", "content": [{"type": "output_text", "text": "Vizard or Klap [web:1]."}]}],
        "usage": {"cost": {"currency": "USD", "total_cost": 0.004}}},
    "groq": {"model": "llama", "choices": [{"message": {"content": "CapCut is popular."}}]},
    "claude": {"model": "claude-haiku-5-5", "content": [
        {"type": "server_tool_use", "name": "web_search"},
        {"type": "web_search_tool_result", "content": [{"url": "https://www.veed.io/tools", "title": "VEED"}]},
        {"type": "text", "text": "VEED and Kapwing both work.", "citations": [
            {"type": "web_search_result_location", "url": "https://www.kapwing.com/x", "title": "Kapwing"}]}]},
}


@pytest.mark.parametrize("engine", ["openai", "gemini", "perplexity", "groq", "claude"])
def test_assistant_parsers(engine, monkeypatch):
    monkeypatch.setattr(providers, "http_json", lambda *a, **k: CANNED[engine])
    from visibility.config import Settings
    st = Settings()
    st.groq_model = "test-model"
    out, raw = providers.ENGINES[engine]("q", "us", st)
    s = score(engine, out)
    if engine == "openai":
        assert s["mentioned"] and s["cited"] and "OpusClip" in s["competitors"]
    if engine == "gemini":
        assert s["cited_domains"] == ["descript.com"]
    if engine == "perplexity":
        assert "vizard.ai" in s["cited_domains"] and out["actual_cost_usd"] == 0.004
    if engine == "groq":
        assert s["competitors"] == ["CapCut"] and out["citations"] == []
    if engine == "claude":
        assert s["cited_domains"] == ["kapwing.com"] and set(s["competitors"]) == {"VEED", "Kapwing"}
        assert out["web_search_used"] and out["sources_consulted"][0]["domain"] == "veed.io"


def test_aio_domain_from_favicon(monkeypatch):
    raw = {"ai_overview": {"text_blocks": [{"snippet": "Use OpusClip."}], "references": [
        {"title": "Viral clips", "link": "https://www.google.com/goto?url=CAESbQHEIkXX", "source": "YouTube",
         "source_icon": "https://encrypted-tbn2.gstatic.com/faviconV2?url=https://www.youtube.com&client=AIM"}]}}
    monkeypatch.setattr(providers, "http_json", lambda *a, **k: raw)
    from visibility.config import Settings
    out, _ = providers.google_aio("q", "us", Settings())
    assert out["aio"]["sources"][0]["domain"] == "youtube.com"
    assert score("aio", out)["aio_source_domains"] == ["youtube.com"]


def test_off_target_and_topic_cap():
    assert not acceptable("How much does a podcast with 10,000 listeners make?")
    assert not acceptable("What is the 5 5 5 rule for Instagram?")
    assert not acceptable("How do I add captions to an iPhone video?")
    mk = lambda q: {"question": q, "source_type": "google_autocomplete", "seed": "s", "source_detail": "",
                    "source_url": "u", "collected_at": ""}
    chosen = select([mk("how to grow a podcast"), mk("how to grow a podcast fast"), mk("how to grow a podcast audience"),
                     mk("how to grow a podcast on spotify")], 10)
    assert len(chosen) <= 3
