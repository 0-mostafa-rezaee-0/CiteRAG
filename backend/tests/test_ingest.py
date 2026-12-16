from citerag.ingest import chunk_document, load_corpus


def test_chunk_document_tracks_title_and_section():
    raw = "# Guide\n\n> note line is skipped\n\n## Setup\nInstall it.\n\n## Use\nRun it."
    chunks = chunk_document("guide", raw, max_words=50)
    assert [c.section for c in chunks] == ["Setup", "Use"]
    assert all(c.title == "Guide" for c in chunks)
    assert chunks[0].chunk_id == "guide#0"
    assert "skipped" not in " ".join(c.text for c in chunks)


def test_long_paragraph_is_split_by_word_count():
    raw = "# T\n\n## S\n" + " ".join(f"w{i}" for i in range(25))
    chunks = chunk_document("t", raw, max_words=10)
    assert len(chunks) == 3
    assert all(len(c.text.split()) <= 10 for c in chunks)


def test_load_corpus_reads_all_docs_and_skips_readme(settings):
    chunks = load_corpus(settings.corpus_dir, settings.chunk_words)
    doc_ids = {c.doc_id for c in chunks}
    assert len(doc_ids) == 6
    assert not any(d.lower() == "readme" for d in doc_ids)
