import sys
from dataclasses import replace
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))

from citerag.config import get_settings  # noqa: E402
from citerag.generator import ExtractiveGenerator  # noqa: E402
from citerag.pipeline import CiteRAG  # noqa: E402


@pytest.fixture(scope="session")
def settings():
    return replace(get_settings(), provider="extractive")


@pytest.fixture(scope="session")
def engine(settings):
    return CiteRAG(settings, ExtractiveGenerator())
