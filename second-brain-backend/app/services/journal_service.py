from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.journal import JournalEntry
from app.schemas.journal import JournalEntryCreate


# =========================
# LIST
# =========================

def list_journal_entries(
    database: Session,
) -> list[JournalEntry]:
    statement = (
        select(JournalEntry)
        .order_by(JournalEntry.created_at.desc())
    )

    return list(
        database.scalars(statement).all()
    )


# =========================
# GET
# =========================

def get_journal_entry(
    database: Session,
    entry_id: int,
) -> JournalEntry | None:
    return database.get(
        JournalEntry,
        entry_id,
    )


# =========================
# CREATE
# =========================

def create_journal_entry(
    database: Session,
    data: JournalEntryCreate,
) -> JournalEntry:
    entry = JournalEntry(
        title=data.title,
        content=data.content,
        mood=data.mood,
        energy=data.energy,
        stress=data.stress,
    )

    database.add(entry)
    database.commit()
    database.refresh(entry)

    return entry


# =========================
# UPDATE
# =========================

def update_journal_entry(
    database: Session,
    entry: JournalEntry,
    data: JournalEntryCreate,
) -> JournalEntry:
    entry.title = data.title
    entry.content = data.content
    entry.mood = data.mood
    entry.energy = data.energy
    entry.stress = data.stress

    database.commit()
    database.refresh(entry)

    return entry


# =========================
# DELETE
# =========================

def delete_journal_entry(
    database: Session,
    entry: JournalEntry,
) -> None:
    database.delete(entry)
    database.commit()


# =========================
# FIND BY TITLE
# =========================

def find_journal_entries_by_title(
    database: Session,
    title: str,
) -> list[JournalEntry]:
    cleaned_title = title.strip()

    if not cleaned_title:
        return []

    statement = (
        select(JournalEntry)
        .where(
            JournalEntry.title.ilike(
                f"%{cleaned_title}%"
            )
        )
        .order_by(
            JournalEntry.created_at.desc()
        )
    )

    return list(
        database.scalars(statement).all()
    )