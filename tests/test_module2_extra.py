"""Extra tests for Module 2 that the locked test file does not cover."""
import uuid
from pathlib import Path

import chromadb
import pytest

import build_index
import handbook_search

HANDBOOK = Path(__file__).parent.parent / "handbook" / "finance-policy.md"


def test_last_rule_includes_text_to_end_of_handbook():
    """The last rule's text should include everything to the end of the handbook."""
    handbook_text = HANDBOOK.read_text(encoding="utf-8")
    cleaned = build_index.clean_markdown(handbook_text)
    rules = build_index.split_into_rules(cleaned)
    
    # Find AUTO-001 (the last rule in the handbook)
    auto = next(r for r in rules if r["rule_id"] == "AUTO-001")
    
    # The last line of the handbook should be in AUTO-001's text
    assert "Track the claim with its reference number" in auto["text"], (
        "The last rule's text should include the last line of the handbook"
    )
    
    # Also check it has content after its heading
    assert len(auto["text"]) > 100, "AUTO-001 should have substantial text"


def test_search_returns_top_k_passages():
    """Search should return exactly TOP_K passages (or fewer if the index is smaller)."""
    # Create a fake collection with 10 rules
    collection = chromadb.EphemeralClient(
        settings=chromadb.Settings(anonymized_telemetry=False)
    ).create_collection(
        name=f"test-{uuid.uuid4().hex[:8]}",
        metadata={"hnsw:space": "cosine"}
    )
    
    # Add 10 rules with different vectors
    rule_ids = [f"FIN-{i:03d}" for i in range(1, 11)]
    vectors = [[float(i == j) for j in range(10)] for i in range(10)]
    metadatas = [
        {"rule_id": rid, "title": rid, "text": f"Text of {rid}", "source": "FinWorks Finance Policy"}
        for rid in rule_ids
    ]
    
    collection.add(
        ids=rule_ids,
        embeddings=vectors,
        metadatas=metadatas
    )
    
    # Monkeypatch to use this fake collection and a fake embedder
    def fake_open_collection():
        return collection
    
    def fake_embed_question(question):
        # Return a vector that's closest to FIN-001
        return [1.0] + [0.0] * 9
    
    original_open = handbook_search.open_collection
    original_embed = handbook_search.embed_question
    
    try:
        handbook_search.open_collection = fake_open_collection
        handbook_search.embed_question = fake_embed_question
        
        passages = handbook_search.search("test question")
        
        # Should return exactly TOP_K passages
        assert len(passages) == handbook_search.TOP_K, (
            f"Expected {handbook_search.TOP_K} passages, got {len(passages)}"
        )
        
        # First passage should be FIN-001 (closest to the query vector)
        assert passages[0]["rule_id"] == "FIN-001"
        assert passages[0]["score"] > 0.99
        
    finally:
        handbook_search.open_collection = original_open
        handbook_search.embed_question = original_embed


def test_found_rule_ids_deduplicates_and_preserves_order():
    """found_rule_ids should deduplicate and preserve first-mention order."""
    # Reply mentions FIN-003 first, then FIN-001, then FIN-003 again
    reply = "Per FIN-003, meals (FIN-001) and local travel. See FIN-003 again."
    
    passages = [
        {"rule_id": "FIN-001"},
        {"rule_id": "FIN-003"}
    ]
    
    result = handbook_search.found_rule_ids(reply, passages)
    
    # Should return FIN-003 first (first mention), then FIN-001, deduplicated
    assert result == ["FIN-003", "FIN-001"], (
        f"Expected ['FIN-003', 'FIN-001'] (first-mention order, deduplicated), got {result}"
    )


def test_found_rule_ids_with_no_matches():
    """found_rule_ids should return empty list when no mentioned IDs are in passages."""
    # Reply mentions only made-up IDs
    reply = "See FIN-099 and FIN-100 for more details."
    
    passages = [
        {"rule_id": "FIN-001"}
    ]
    
    result = handbook_search.found_rule_ids(reply, passages)
    
    # Should return empty list (neither FIN-099 nor FIN-100 were found by search)
    assert result == [], (
        f"Expected empty list when no IDs match, got {result}"
    )
