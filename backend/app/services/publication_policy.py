"""Centralized publication eligibility enforcement (enforces 99acres gate)."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.core import SourceDataset

PUBLIC_ELIGIBILITY_VALUES = frozenset({"public", "public_with_attribution"})


class PublicationPolicy:
    """Enforces source_datasets.publication_eligibility at the service/repository layer."""

    @staticmethod
    def is_publicly_eligible(dataset: SourceDataset) -> bool:
        return dataset.publication_eligibility in PUBLIC_ELIGIBILITY_VALUES

    @staticmethod
    def get_public_property_price_datasets(session: Session) -> list[SourceDataset]:
        """Return only property-price datasets cleared for public API exposure."""
        stmt = select(SourceDataset).where(
            SourceDataset.dataset_code.like("%price%"),
            SourceDataset.publication_eligibility.in_(PUBLIC_ELIGIBILITY_VALUES),
        )
        return list(session.execute(stmt).scalars().all())

    @staticmethod
    def get_restricted_dataset_codes(session: Session) -> set[str]:
        """Return dataset codes restricted from public observation exposure."""
        stmt = select(SourceDataset.dataset_code).where(
            SourceDataset.publication_eligibility.notin_(PUBLIC_ELIGIBILITY_VALUES)
        )
        return set(session.execute(stmt).scalars().all())
