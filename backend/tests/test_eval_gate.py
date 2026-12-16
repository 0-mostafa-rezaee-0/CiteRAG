"""Quality gate: the offline evaluation must not regress. CI fails if it does."""

import importlib.util
from pathlib import Path

EVAL_SCRIPT = Path(__file__).resolve().parents[2] / "eval" / "run_eval.py"


def test_offline_eval_meets_quality_bar(tmp_path):
    spec = importlib.util.spec_from_file_location("run_eval", EVAL_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    summary = module.run(out_dir=tmp_path)["summary"]
    assert summary["refusal_accuracy"] == 1.0  # never answer what the docs don't say
    assert summary["false_premise_accuracy"] == 1.0
    assert summary["answer_accuracy"] >= 0.9
    assert summary["retrieval_hit_at_k"] >= 0.95
