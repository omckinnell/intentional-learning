"""Load the orientations readers may see from content/summaries into the database (D-038).

Safe to run repeatedly: each work's rows are replaced, so a work whose review turns to a "no"
disappears from the reader on the next load.
"""

from datetime import date
from pathlib import Path

from sqlalchemy import delete
from sqlalchemy.orm import Session

from api.db.models import LevelledSummary
from api.summaries.store import load_all


def load_summaries(session: Session, summaries_dir: Path) -> dict[str, int]:
    """Work id -> orientations loaded. The caller commits."""
    loaded = {}
    for work in load_all(summaries_dir):
        session.execute(delete(LevelledSummary).where(LevelledSummary.work_id == work.work_id))
        shown = work.shown()
        session.add_all(
            LevelledSummary(
                work_id=work.work_id,
                part_key=o.part_key,
                level=o.level,
                blocks=[b.model_dump() for b in o.answer.blocks],
                model=work.model,
                generated_on=date.fromisoformat(work.generated_on),
            )
            for o in shown
        )
        loaded[work.work_id] = len(shown)
    return loaded
