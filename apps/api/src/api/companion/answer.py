"""The shape of a companion answer (D-031).

An answer is a list of blocks the reader sees as distinct things, as in the wireframe's guide
sheet: words from the source, the guide's interpretation, where readers disagree, and
background from outside the text. Source
and interpretation never share a block, so they can never blur (PRD principle 6).
"""

from typing import Literal

from pydantic import BaseModel, Field


class QuoteBlock(BaseModel):
    """Words from the text, verbatim. ``...`` marks an omission within the passage."""

    kind: Literal["quote"] = "quote"
    ref: str
    text: str


class InterpretationBlock(BaseModel):
    """The guide's own words, with the passages they rest on."""

    kind: Literal["interpretation"] = "interpretation"
    text: str
    refs: list[str] = Field(default_factory=list)


class DisagreementBlock(BaseModel):
    """Where scholars or readers differ; carries no citations of its own."""

    kind: Literal["disagreement"] = "disagreement"
    text: str


class BackgroundBlock(BaseModel):
    """Facts from outside the text that a new reader needs, such as who is speaking or that
    Lacedaemon is Sparta. Shown labelled as not from the text; carries no citations (D-037)."""

    kind: Literal["background"] = "background"
    text: str


Block = QuoteBlock | InterpretationBlock | DisagreementBlock | BackgroundBlock


class CompanionAnswer(BaseModel):
    # False when the text doesn't address the question; the answer then says so and quotes nothing.
    answerable: bool
    blocks: list[Block] = Field(default_factory=list)

    def cited_refs(self) -> set[str]:
        refs: set[str] = set()
        for block in self.blocks:
            if isinstance(block, QuoteBlock):
                refs.add(block.ref)
            elif isinstance(block, InterpretationBlock):
                refs.update(block.refs)
        return refs

    def plain_text(self) -> str:
        return "\n".join(block.text for block in self.blocks)
