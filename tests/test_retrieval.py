"""Retrieval, cross-source checking and citation numbering. No network, no API keys."""
import json
from types import SimpleNamespace

import pytest

from src.config import Settings, settings
from src.tools.vector_store import VectorStoreManager
from src.utils.llm_manager import LLMManager

WORDS = ["solar", "battery", "wind", "cheese"]
SOLAR = "https://example.com/solar"
BATTERY = "https://example.com/battery"
CHEESE = "https://example.com/cheese"
PAGES = {
    SOLAR: "Solar panel output rose again. " * 80 + "Solar farms often add a battery.",
    BATTERY: "Battery storage now backs solar farms. " * 40,
    CHEESE: "Cheese ripens slowly in caves. " * 40,
}


class WordCountEmbedding:
    """Tiny stand-in for the embedding model: counts a few known words."""

    def __call__(self, input):
        return [[float(text.lower().count(w)) + 0.01 for w in WORDS] for text in input]


@pytest.fixture(autouse=True)
def isolated_store(tmp_path, monkeypatch):
    monkeypatch.setattr(VectorStoreManager, "embedding_function", WordCountEmbedding())
    monkeypatch.setattr(settings, "chroma_persist_directory", str(tmp_path / "chroma"))


def documents(urls):
    return [{"url": u, "title": u.rsplit("/", 1)[-1], "content": PAGES[u]} for u in urls]


def make_store(urls, run_id="run-1"):
    store = VectorStoreManager(settings.chroma_persist_directory)
    store.initialize_collection()
    assert store.add_documents(documents(urls), run_id)
    return store


def test_search_ranks_by_query_and_stays_inside_one_run():
    store = make_store([SOLAR, CHEESE], "run-1")
    store.add_documents(documents([BATTERY]), "run-2")

    hits = store.search("cheese", "run-1", n_results=1)
    assert hits[0]["url"] == CHEESE
    assert {h["url"] for h in store.search("battery", "run-1", n_results=20)} <= {SOLAR, CHEESE}


def test_search_can_leave_out_the_claim_source():
    store = make_store([SOLAR, BATTERY])
    hits = store.search("solar", "run-1", n_results=20, exclude_url=SOLAR)
    assert hits and all(h["url"] == BATTERY for h in hits)


def test_claim_is_checked_only_against_other_sources(monkeypatch):
    from src.agents.fact_checker_agent import FactCheckerAgent

    prompts = []

    def fake_invoke(self, messages, retry_count=0):
        prompts.append(messages[0].content)
        return SimpleNamespace(content=json.dumps({"verified": True, "confidence": 0.9, "notes": "ok"}))

    monkeypatch.setattr(LLMManager, "invoke_with_fallback", fake_invoke)
    checker = FactCheckerAgent(make_store([SOLAR, BATTERY]))

    result = checker.verify_claim(
        {"claim": "Solar farms use battery storage", "source_url": SOLAR}, documents([SOLAR, BATTERY]), "run-1")
    assert result["evidence"] == [BATTERY]
    assert f"URL: {SOLAR}" not in prompts[0]


def test_claim_with_no_second_source_is_not_verified():
    from src.agents.fact_checker_agent import FactCheckerAgent

    checker = FactCheckerAgent(make_store([SOLAR]))
    result = checker.verify_claim({"claim": "Solar rose", "source_url": SOLAR}, documents([SOLAR]), "run-1")
    assert result["verified"] is False and result["evidence"] == []


def test_unknown_citation_numbers_are_dropped():
    from src.agents.report_writer_agent import ReportWriterAgent

    text = "Output rose [2]. Prices fell [7]. Both matter [1, 9]."
    assert ReportWriterAgent.keep_known_citations(text, {1, 2}) == "Output rose [2]. Prices fell. Both matter [1]."


def test_workflow_retrieves_and_numbers_citations(monkeypatch):
    from src.graph.workflow import create_workflow
    from src.tools.web_tools import ContentExtractor, WebSearchTool

    section_prompts = []

    def fake_invoke(self, messages, retry_count=0):
        prompt = messages[0].content
        if "search queries" in prompt:
            reply = json.dumps(["solar battery"])
        elif "Extract 5-10" in prompt:
            reply = json.dumps([{"claim": "Solar farms use battery storage", "source_url": SOLAR}])
        elif "Verify the following claim" in prompt:
            reply = json.dumps({"verified": True, "confidence": 0.9, "notes": "ok"})
        elif "SECTION TO WRITE" in prompt:
            section_prompts.append(prompt)
            reply = "Storage backs solar [2]. Invented [42]."
        elif "executive summary" in prompt:
            reply = "Summary."
        else:
            reply = json.dumps([{"title": "Solar and battery", "key_points": ["storage"]}])
        return SimpleNamespace(content=reply)

    monkeypatch.setattr(LLMManager, "invoke_with_fallback", fake_invoke)
    monkeypatch.setattr(WebSearchTool, "search", lambda self, query, max_results=5: [
        {"url": u, "title": u.rsplit("/", 1)[-1], "snippet": ""} for u in (SOLAR, BATTERY)])
    monkeypatch.setattr(ContentExtractor, "extract_content", lambda self, url: {
        "success": True, "content": PAGES[url]})

    state = create_workflow().run("solar storage", "basic")

    assert [f["evidence"] for f in state["verified_facts"]] == [[BATTERY]]
    assert f"[2] battery" in section_prompts[0]
    assert "Storage backs solar [2]. Invented." in state["final_report"]
    assert f"[2] battery. Retrieved" in state["final_report"]


@pytest.mark.parametrize("provider,model", [
    ("gemini", "gemini-3.8-flash"), ("groq", "openai/gpt-oss-120b"), ("mistral", "mistral-large-latest")])
def test_each_provider_gets_its_own_default_model(provider, model, monkeypatch):
    monkeypatch.delenv("PRIMARY_MODEL", raising=False)
    assert Settings(_env_file=None, primary_llm_provider=provider).primary_model == model
