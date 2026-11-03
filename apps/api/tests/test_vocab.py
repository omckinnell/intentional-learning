"""The database vocabularies and the paper-graph validator must agree."""

import importlib.util

from api.config import REPO_ROOT
from api.db import vocab


def load_validator():
    spec = importlib.util.spec_from_file_location(
        "paper_graph_validator", REPO_ROOT / "scripts" / "paper_graph.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_vocabularies_match_validator():
    validator = load_validator()

    assert set(vocab.STARTING_POINTS) == set(validator.STARTING_POINTS)
    assert set(vocab.NODE_TYPES) == validator.NODE_TYPES
    assert set(vocab.EDGE_TYPES) == set(validator.EDGE_TYPES)
    assert set(vocab.CONFIDENCE) == validator.CONFIDENCE
    assert set(vocab.VERDICTS) == validator.VERDICTS - {""}
    assert set(vocab.REJECT_REASONS) == validator.REJECT_REASONS - {""}
