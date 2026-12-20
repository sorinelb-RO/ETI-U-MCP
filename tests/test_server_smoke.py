from server import DOCUMENTS, eti_search_knowledge, eti_validate_epistemic_claim, eti_build_communication_protocol

def test_knowledge_library_loaded():
    assert len(DOCUMENTS) >= 5

def test_search_returns_source():
    result = eti_search_knowledge("epistemic validation")
    assert "results" in result
    assert result["documents_indexed"] >= 5

def test_epistemic_validator_is_provisional():
    result = eti_validate_epistemic_claim("This is a speculative hypothesis.")
    assert result["preliminary_classification"] == "E3"
    assert result["limitations"]

def test_protocol_builder_does_not_claim_transmission():
    result = eti_build_communication_protocol("Explore symbols", "A sequence of prime numbers")
    assert result["status"] == "draft_only"
    assert "does not transmit" in result["notice"]
