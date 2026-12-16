from citerag.gate import check_evidence


def test_gate_passes_when_question_terms_are_covered(engine):
    q = "How much does the Plus plan cost?"
    hits = engine.retriever.search(q, 4)
    result = check_evidence(engine.retriever, q, hits, 0.6)
    assert result.sufficient
    assert result.coverage > 0.9


def test_gate_blocks_when_key_terms_are_missing(engine):
    q = "Does Lumen Notes offer a student discount?"
    hits = engine.retriever.search(q, 4)
    result = check_evidence(engine.retriever, q, hits, 0.6)
    assert not result.sufficient
    assert "student" in result.missing_terms
