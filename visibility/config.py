"""Settings (from environment variables or a .env file) and the brand/competitor/market definitions."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


def load_dotenv(path: str | os.PathLike = ".env") -> None:
    """Minimal .env loader (KEY=VALUE lines; # comments). Existing environment variables win."""
    p = Path(path)
    if not p.exists():
        return
    for line in p.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


# Markets: Serper/SerpApi location parameters. Every check records which one was used.
MARKETS = {
    "us": {"gl": "us", "hl": "en", "location": "United States", "country": "US"},
    "uk": {"gl": "uk", "hl": "en", "location": "United Kingdom", "country": "GB"},
    "in": {"gl": "in", "hl": "en", "location": "India", "country": "IN"},
}

BRAND = {
    "name": "IncuBrix",
    "patterns": [r"\bincu\s?brix\b", r"incubrix\.com"],
    "domains": ["incubrix.com"],
}

# Competitors to detect in answers (name -> regex alternatives). Domains are matched in citations/results.
COMPETITORS = {
    "OpusClip": ([r"\bopus\s?clip\b", r"\bopus\.pro\b"], ["opus.pro"]),
    "Descript": ([r"\bdescript\b"], ["descript.com"]),
    "Vizard": ([r"\bvizard(\.ai)?\b"], ["vizard.ai"]),
    "Klap": ([r"\bklap(\.app)?\b"], ["klap.app"]),
    "CapCut": ([r"\bcap\s?cut\b"], ["capcut.com"]),
    "VEED": ([r"\bveed(\.io)?\b"], ["veed.io"]),
    "Riverside": ([r"\briverside(\.fm)?\b"], ["riverside.fm", "riverside.com"]),
    "Munch": ([r"\bmunch\b(?! on)", r"getmunch"], ["getmunch.com"]),
    "Flowjin": ([r"\bflowjin\b"], ["flowjin.com"]),
    "Exemplary AI": ([r"\bexemplary(\.ai| ai)\b"], ["exemplary.ai"]),
    "Submagic": ([r"\bsubmagic\b"], ["submagic.co"]),
    "Captions": ([r"\bcaptions(\.ai| app| ai)\b"], ["captions.ai"]),
    "Kapwing": ([r"\bkapwing\b"], ["kapwing.com"]),
    "InVideo": ([r"\binvideo\b"], ["invideo.io"]),
    "Pictory": ([r"\bpictory\b"], ["pictory.ai"]),
    "HeyGen": ([r"\bheygen\b"], ["heygen.com"]),
    "Synthesia": ([r"\bsynthesia\b"], ["synthesia.io"]),
    "ElevenLabs": ([r"\beleven\s?labs\b"], ["elevenlabs.io"]),
    "Repurpose.io": ([r"\brepurpose\.io\b"], ["repurpose.io"]),
    "Canva": ([r"\bcanva\b"], ["canva.com"]),
    "Adobe Premiere": ([r"\bpremiere( pro)?\b"], ["adobe.com"]),
    "Adobe Express": ([r"\badobe express\b"], []),
    "DaVinci Resolve": ([r"\bdavinci( resolve)?\b"], ["blackmagicdesign.com"]),
    "Podcastle": ([r"\bpodcastle\b"], ["podcastle.ai"]),
    "Headliner": ([r"\bheadliner\b"], ["headliner.app"]),
    "Wisecut": ([r"\bwisecut\b"], ["wisecut.video"]),
    "Gling": ([r"\bgling\b"], ["gling.ai"]),
    "Choppity": ([r"\bchoppity\b"], ["choppity.com"]),
    "Buffer": ([r"\bbuffer\b"], ["buffer.com"]),
    "Hootsuite": ([r"\bhootsuite\b"], ["hootsuite.com"]),
    "Later": ([r"\blater\.com\b"], ["later.com"]),
    "Metricool": ([r"\bmetricool\b"], ["metricool.com"]),
    "Restream": ([r"\brestream\b"], ["restream.io"]),
    "StreamYard": ([r"\bstreamyard\b"], ["streamyard.com"]),
    "Castmagic": ([r"\bcastmagic\b"], ["castmagic.io"]),
    "Swell AI": ([r"\bswell ?ai\b"], ["swellai.com"]),
    "Jasper": ([r"\bjasper\b"], ["jasper.ai"]),
}


@dataclass
class Settings:
    data_dir: Path = field(default_factory=lambda: Path(os.environ.get("VIS_DATA_DIR", "data")))
    serper_key: str = field(default_factory=lambda: os.environ.get("SERPER_API_KEY", ""))
    serpapi_key: str = field(default_factory=lambda: os.environ.get("SERPAPI_KEY", ""))
    openai_key: str = field(default_factory=lambda: os.environ.get("OPENAI_API_KEY", ""))
    gemini_key: str = field(default_factory=lambda: os.environ.get("GEMINI_API_KEY", ""))
    perplexity_key: str = field(default_factory=lambda: os.environ.get("PERPLEXITY_API_KEY", ""))
    groq_key: str = field(default_factory=lambda: os.environ.get("GROQ_API_KEY", ""))
    anthropic_key: str = field(default_factory=lambda: os.environ.get("ANTHROPIC_API_KEY", ""))

    openai_model: str = field(default_factory=lambda: os.environ.get("OPENAI_MODEL", "gpt-5-mini"))
    openai_search_tool: str = field(default_factory=lambda: os.environ.get("OPENAI_SEARCH_TOOL", "web_search"))
    gemini_model: str = field(default_factory=lambda: os.environ.get("GEMINI_MODEL", "gemini-flash-latest"))
    perplexity_model: str = field(default_factory=lambda: os.environ.get("PERPLEXITY_MODEL", ""))   # "" = Perplexity default
    perplexity_effort: str = field(default_factory=lambda: os.environ.get("PERPLEXITY_EFFORT", "low"))
    perplexity_url: str = field(default_factory=lambda: os.environ.get(
        "PERPLEXITY_URL", "https://api.perplexity.ai/v1/agent"))
    openai_force_search: bool = field(default_factory=lambda: os.environ.get("OPENAI_FORCE_SEARCH", "true").lower()
                                      in ("1", "true", "yes"))
    groq_model: str = field(default_factory=lambda: os.environ.get("GROQ_MODEL", ""))
    groq_max_tokens: int = field(default_factory=lambda: int(os.environ.get("GROQ_MAX_TOKENS", "800")))
    anthropic_model: str = field(default_factory=lambda: os.environ.get("ANTHROPIC_MODEL", "claude-haiku-5-5"))
    anthropic_search_tool: str = field(default_factory=lambda: os.environ.get("ANTHROPIC_SEARCH_TOOL",
                                                                              "web_search_20250305"))
    anthropic_force_search: bool = field(default_factory=lambda: os.environ.get("ANTHROPIC_FORCE_SEARCH", "true")
                                         .lower() in ("1", "true", "yes"))
    # Credits you hold per service, for the usage monitor (USD for paid APIs, calls for search APIs)
    credits: dict = field(default_factory=lambda: {
        "openai": float(os.environ.get("CREDIT_OPENAI_USD", "5")),
        "claude": float(os.environ.get("CREDIT_CLAUDE_USD", "15")),
        "google": float(os.environ.get("CREDIT_SERPER_CALLS", "2500")),
        "aio": float(os.environ.get("CREDIT_SERPAPI_CALLS", "250")),
    })
    gemini_grounding: bool = field(default_factory=lambda: os.environ.get("GEMINI_GROUNDING", "true").lower()
                                   in ("1", "true", "yes"))

    timeout_s: float = field(default_factory=lambda: float(os.environ.get("VIS_TIMEOUT_S", "90")))
    max_retries: int = field(default_factory=lambda: int(os.environ.get("VIS_MAX_RETRIES", "3")))
    workers: int = field(default_factory=lambda: int(os.environ.get("VIS_WORKERS", "4")))

    # Budgets: the run stops calling an engine once its call budget for this process is used.
    budget_calls: dict = field(default_factory=lambda: {
        "google": int(os.environ.get("BUDGET_GOOGLE_CALLS", "700")),
        "aio": int(os.environ.get("BUDGET_AIO_CALLS", "120")),
        "openai": int(os.environ.get("BUDGET_OPENAI_CALLS", "220")),
        "gemini": int(os.environ.get("BUDGET_GEMINI_CALLS", "450")),
        "perplexity": int(os.environ.get("BUDGET_PERPLEXITY_CALLS", "220")),
        "groq": int(os.environ.get("BUDGET_GROQ_CALLS", "900")),
        "claude": int(os.environ.get("BUDGET_CLAUDE_CALLS", "220")),
    })
    # Unit costs (USD) used for the cost report; set from each provider's price page.
    unit_cost: dict = field(default_factory=lambda: {
        "google": float(os.environ.get("COST_SERPER_PER_CALL", "0")),        # free credits
        "aio": float(os.environ.get("COST_SERPAPI_PER_CALL", "0")),          # free plan
        "openai": float(os.environ.get("COST_OPENAI_PER_CALL", "0.012")),    # ~$10/1k searches + tokens
        "gemini": float(os.environ.get("COST_GEMINI_PER_CALL", "0")),        # free tier
        "perplexity": float(os.environ.get("COST_PERPLEXITY_PER_CALL", "0.006")),
        "groq": float(os.environ.get("COST_GROQ_PER_CALL", "0")),            # free tier
        "claude": float(os.environ.get("COST_CLAUDE_PER_CALL", "0.02")),
    })

    def key_for(self, engine: str) -> str:
        return {"google": self.serper_key, "aio": self.serpapi_key, "openai": self.openai_key,
                "gemini": self.gemini_key, "perplexity": self.perplexity_key, "groq": self.groq_key,
                "claude": self.anthropic_key}.get(engine, "")
