from citerag.retriever import stem, tokenize


def test_tokenize_drops_stopwords_and_stems():
    assert tokenize("How are the notes included?") == ["note", "includ"]
    assert stem("includes") == stem("included") == stem("include")


def test_search_ranks_the_right_document_first(engine):
    hits = engine.retriever.search("refund yearly subscription", k=3)
    assert hits[0].chunk.doc_id == "02_plans_and_billing"
    assert [h.rank for h in hits] == list(range(1, len(hits) + 1))


def test_search_returns_nothing_for_unknown_words(engine):
    assert engine.retriever.search("zebra quantum xylophone", k=3) == []


def test_rare_terms_weigh_more_than_common_ones(engine):
    r = engine.retriever
    assert r.term_idf(stem("passphrase")) > r.term_idf(stem("notes"))
