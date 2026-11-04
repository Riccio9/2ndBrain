from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)

from sqlalchemy.orm import Session

from app.database import get_db
from app.models.journal import JournalEntry
from app.schemas.journal import (
    JournalEntryCreate,
    JournalEntryResponse,
)

from app.services.journal_service import (
    create_journal_entry as create_entry,
    delete_journal_entry as delete_entry,
    get_journal_entry as get_entry,
    list_journal_entries as list_entries,
    update_journal_entry as update_entry,
)


router = APIRouter(
    prefix="/journal",
    tags=["journal"],
)


# =========================
# CREATE
# =========================

@router.post(
    "",
    response_model=JournalEntryResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_journal_entry(
    data: JournalEntryCreate,
    database: Session = Depends(get_db),
) -> JournalEntry:
    return create_entry(
        database=database,
        data=data,
    )


# =========================
# LIST
# =========================

@router.get(
    "",
    response_model=list[JournalEntryResponse],
)
def list_journal_entries(
    database: Session = Depends(get_db),
) -> list[JournalEntry]:
    return list_entries(
        database=database,
    )


# =========================
# GET SINGLE ENTRY
# =========================

@router.get(
    "/{entry_id}",
    response_model=JournalEntryResponse,
)
def get_journal_entry(
    entry_id: int,
    database: Session = Depends(get_db),
) -> JournalEntry:
    entry = get_entry(
        database=database,
        entry_id=entry_id,
    )

    if entry is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Journal entry not found",
        )

    return entry


# =========================
# UPDATE
# =========================

@router.put(
    "/{entry_id}",
    response_model=JournalEntryResponse,
)
def update_journal_entry(
    entry_id: int,
    data: JournalEntryCreate,
    database: Session = Depends(get_db),
) -> JournalEntry:
    entry = get_entry(
        database=database,
        entry_id=entry_id,
    )

    if entry is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Journal entry not found",
        )

    return update_entry(
        database=database,
        entry=entry,
        data=data,
    )


# =========================
# DELETE
# =========================

@router.delete(
    "/{entry_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_journal_entry(
    entry_id: int,
    database: Session = Depends(get_db),
) -> None:
    entry = get_entry(
        database=database,
        entry_id=entry_id,
    )

    if entry is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Journal entry not found",
        )

    delete_entry(
        database=database,
        entry=entry,
    )