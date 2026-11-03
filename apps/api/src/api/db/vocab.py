"""Controlled vocabularies, enforced in the database with CHECK constraints.

The paper-graph validator (scripts/paper_graph.py) keeps its own copies of the graph
vocabularies; tests/test_vocab.py fails if the two drift apart.
"""

STARTING_POINTS = ("philosophy", "politics", "war", "money", "revolutions")
NODE_TYPES = (
    "Concept",
    "Person",
    "Work",
    "Passage",
    "Event",
    "Era",
    "School",
    "Institution",
    "Debate",
    "StandingQuestion",
)
EDGE_TYPES = (
    "influenced",
    "responds_to",
    "critiques",
    "extends",
    "shares_premise_with",
    "contrasts_with",
    "contributed_to",
    "applies_to",
    "instance_of",
    "authored",
    "part_of",
)
CONFIDENCE = ("high", "medium", "low")
VERDICTS = ("include", "reject", "skip")
REJECT_REASONS = ("keyword-only", "wrong type", "factually wrong", "too obvious", "other")
# proposed: awaiting review · published: shown to readers · rejected: kept as a record (D-022)
EDGE_STATUSES = ("proposed", "published", "rejected")
PROVENANCE = ("editor", "ai", "user")
RIGHTS = ("public_domain", "open_access", "link_only")
SOURCE_CATEGORIES = ("primary", "secondary", "research", "journalism", "commentary")
LEVELS = ("beginner", "intermediate", "advanced")
COMMONPLACE_KINDS = ("passage", "idea", "question", "note")


def sql_in(column: str, values: tuple[str, ...]) -> str:
    """SQL for a CHECK constraint limiting ``column`` to ``values``."""
    return f"{column} IN ({', '.join(repr(v) for v in values)})"
