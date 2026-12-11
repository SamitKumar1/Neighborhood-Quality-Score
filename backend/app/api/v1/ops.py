"""Public Data Changelog / Errata and anonymous Report-a-Data-Issue endpoints."""

import uuid

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.ops import DataChangelogEntry, DataIssueReport

router = APIRouter(tags=["operations"])


class IssueReportCreate(BaseModel):
    affected_target: str = Field(..., min_length=2, max_length=120)
    issue_category: str = Field(..., min_length=2, max_length=64)
    description: str = Field(..., min_length=10, max_length=2000)
    optional_contact: str | None = Field(default=None, max_length=160)


@router.get("/changelog", summary="Get versioned data & methodology changelog")
def get_changelog(db: Session = Depends(get_db)) -> dict:
    """Return chronological methodology and published-data errata entries."""
    rows = db.execute(
        select(DataChangelogEntry).order_by(
            DataChangelogEntry.published_date.desc(),
            DataChangelogEntry.created_at.desc(),
        )
    ).scalars().all()
    return {
        "count": len(rows),
        "entries": [
            {
                "version_id": r.version_id,
                "published_date": r.published_date.isoformat(),
                "change_description": r.change_description,
                "affected_scope": r.affected_scope,
                "source_or_methodology_change": r.source_or_methodology_change,
                "reason": r.reason,
            }
            for r in rows
        ],
    }


@router.get("/issues", summary="List public data-issue reports (contact info withheld)")
def list_public_issues(db: Session = Depends(get_db)) -> dict:
    """Return trackable data-issue statuses without exposing optional contact fields."""
    rows = db.execute(
        select(DataIssueReport).order_by(DataIssueReport.reported_at.desc()).limit(100)
    ).scalars().all()
    return {
        "count": len(rows),
        "issues": [
            {
                "issue_code": r.issue_code,
                "reported_at": r.reported_at.isoformat(),
                "affected_target": r.affected_target,
                "issue_category": r.issue_category,
                "description": r.description,
                "status": r.status,
                "resolution_note": r.resolution_note,
            }
            for r in rows
        ],
    }


@router.post("/issues", status_code=201, summary="Submit an anonymous data-issue report")
def create_issue_report(payload: IssueReportCreate, db: Session = Depends(get_db)) -> dict:
    """Create a trackable data-issue record without requiring personal information."""
    issue_code = f"NQS-ISS-{uuid.uuid4().hex[:6].upper()}"
    row = DataIssueReport(
        issue_code=issue_code,
        affected_target=payload.affected_target.strip(),
        issue_category=payload.issue_category.strip(),
        description=payload.description.strip(),
        optional_contact=payload.optional_contact.strip() if payload.optional_contact else None,
        status="open",
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return {
        "issue_code": row.issue_code,
        "reported_at": row.reported_at.isoformat(),
        "affected_target": row.affected_target,
        "issue_category": row.issue_category,
        "status": row.status,
        "privacy_note": "Submitted anonymously; optional contact (if provided) is never shown publicly.",
    }
