"""Centralized publication eligibility enforcement and runtime kill-switch overrides."""

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.core import SourceDataset
from app.models.ops import PublicationOverride

PUBLIC_ELIGIBILITY_VALUES = frozenset({"public", "public_with_attribution"})


class PublicationPolicy:
    """Enforces source_datasets.publication_eligibility and runtime publication_overrides."""

    @staticmethod
    def is_publicly_eligible(dataset: SourceDataset) -> bool:
        return dataset.publication_eligibility in PUBLIC_ELIGIBILITY_VALUES

    @staticmethod
    def get_public_property_price_datasets(session: Session) -> list[SourceDataset]:
        """Return only property-price datasets cleared for public API exposure."""
        restricted_overrides = PublicationPolicy.get_restricted_dataset_codes(session)
        stmt = select(SourceDataset).where(
            SourceDataset.dataset_code.like("%price%"),
            SourceDataset.publication_eligibility.in_(PUBLIC_ELIGIBILITY_VALUES),
        )
        return [
            ds
            for ds in session.execute(stmt).scalars().all()
            if ds.dataset_code not in restricted_overrides
        ]

    @staticmethod
    def get_restricted_dataset_codes(session: Session) -> set[str]:
        """Return dataset codes restricted by base eligibility OR active runtime kill-switch."""
        base_stmt = select(SourceDataset.dataset_code).where(
            SourceDataset.publication_eligibility.notin_(PUBLIC_ELIGIBILITY_VALUES)
        )
        base_codes = set(session.execute(base_stmt).scalars().all())

        override_stmt = select(PublicationOverride.target_code).where(
            PublicationOverride.target_type == "dataset",
            PublicationOverride.is_suppressed.is_(True),
        )
        override_codes = set(session.execute(override_stmt).scalars().all())
        return base_codes | override_codes

    @staticmethod
    def get_suppressed_locality_scores(session: Session) -> dict[str, str]:
        """Return {locality_code: reason} for localities with active score kill-switches."""
        rows = session.execute(
            select(PublicationOverride).where(
                PublicationOverride.target_type == "locality_score",
                PublicationOverride.is_suppressed.is_(True),
            )
        ).scalars().all()
        return {r.target_code.strip().lower(): r.reason for r in rows}

    @staticmethod
    def get_suppressed_indicators(session: Session, locality_code: str) -> dict[str, str]:
        """Return {indicator_id: reason} for indicators suppressed globally or for a locality."""
        code = locality_code.strip().lower()
        rows = session.execute(
            select(PublicationOverride).where(
                PublicationOverride.target_type == "indicator",
                PublicationOverride.is_suppressed.is_(True),
                or_(
                    PublicationOverride.locality_code.is_(None),
                    PublicationOverride.locality_code == code,
                ),
            )
        ).scalars().all()
        return {r.target_code: r.reason for r in rows}
