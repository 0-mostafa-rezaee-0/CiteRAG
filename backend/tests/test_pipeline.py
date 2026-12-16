from citerag.generator import Generation, Source
from citerag.pipeline import REFUSAL_TEXT, CiteRAG, verify_citations


def test_answer_has_valid_citations(engine):
    answer = engine.ask("How quickly do changes sync to other devices?")
    assert answer.status == "answered"
    assert "10 seconds" in answer.answer
    assert answer.citations and all(c.doc_id == "03_sync_and_offline" for c in answer.citations)


def test_unanswerable_question_is_refused(engine):
    answer = engine.ask("What is the phone number for customer support?")
    assert answer.status == "refused"
    assert answer.answer == REFUSAL_TEXT
    assert answer.citations == []


def test_verify_citations_drops_numbers_that_point_nowhere():
    sources = [Source(1, "d#0", "T", "S", "text")]
    text, used = verify_citations("Claim one [1]. Claim two [7].", sources)
    assert used == [1]
    assert "[7]" not in text


class UncitedGenerator:
    name = "fake"

    def generate(self, question, sources):
        return Generation("answered", "A confident answer with no citations at all.")


def test_uncited_model_answer_becomes_a_refusal(settings):
    engine = CiteRAG(settings, UncitedGenerator())
    answer = engine.ask("How much does the Plus plan cost?")
    assert answer.status == "refused"
    assert answer.refusal_reason == "answer had no valid citation"


class FalsePremiseGenerator:
    name = "fake"

    def generate(self, question, sources):
        return Generation("false_premise", "There is no native Linux app [1].")


def test_false_premise_is_reported_with_citation(settings):
    engine = CiteRAG(settings, FalsePremiseGenerator())
    answer = engine.ask("How do I install the native Linux app?")
    assert answer.status == "false_premise"
    assert answer.citations[0].number == 1
