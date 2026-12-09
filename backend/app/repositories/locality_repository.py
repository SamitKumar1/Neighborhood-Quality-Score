"""Repository for canonical localities and coverage summaries."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.core import Locality
from app.models.indicators import (
    GreenCoverObservation,
    LocalityAccessibility,
)


class LocalityRepository:
    """Parameterized database queries for canonical localities."""

    @staticmethod
    def list_all(session: Session) -> list[Locality]:
        return list(session.execute(select(Locality).order_by(Locality.name)).scalars().all())

    @staticmethod
    def get_by_code(session: Session, locality_code: str) -> Locality | None:
        return session.execute(
            select(Locality).where(Locality.locality_code == locality_code)
        ).scalar_one_or_none()

    @staticmethod
    def get_by_codes(session: Session, codes: list[str]) -> list[Locality]:
        return list(
            session.execute(
                select(Locality).where(Locality.locality_code.in_(codes)).order_by(Locality.name)
            ).scalars().all()
        )

    @staticmethod
    def get_accessibility_counts(session: Session, locality_id) -> dict[str, int]:
        rows = session.execute(
            select(LocalityAccessibility.target_entity_type, func.count())
            .where(LocalityAccessibility.locality_id == locality_id)
            .group_by(LocalityAccessibility.target_entity_type)
        ).all()
        counts = {t: int(c) for t, c in rows}
        ndvi_cnt = session.execute(
            select(func.count())
            .select_from(GreenCoverObservation)
            .where(GreenCoverObservation.locality_id == locality_id)
        ).scalar_one()
        counts["green_cover_ndvi"] = int(ndvi_cnt)
        return counts
