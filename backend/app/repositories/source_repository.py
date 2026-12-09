"""Repository for public-safe data source and dataset metadata."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.core import DataSource, SourceDataset


class SourceRepository:
    """Queries data_sources and source_datasets without exposing raw restricted observations."""

    @staticmethod
    def list_datasets_with_sources(session: Session) -> list[tuple[SourceDataset, DataSource]]:
        rows = session.execute(
            select(SourceDataset, DataSource)
            .join(DataSource, SourceDataset.source_id == DataSource.id)
            .order_by(SourceDataset.dataset_code.asc())
        ).all()
        return list(rows)
