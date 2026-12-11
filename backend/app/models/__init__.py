"""ORM model exports for Alembic metadata discovery."""

from app.models.core import (
    DataIngestionRun,
    DataQualityCheck,
    DataSource,
    Locality,
    SourceDataset,
)
from app.models.indicators import (
    AqiObservation,
    AqiStation,
    CrimeObservation,
    EducationFacility,
    GreenCoverObservation,
    GreenSpace,
    HealthcareFacility,
    LocalityAccessibility,
    MarketBenchmark,
    PropertyPriceObservation,
    TransitInfrastructure,
)
from app.models.infrastructure import InfrastructureProject, ProjectLocalityImpact
from app.models.ops import DataChangelogEntry, DataIssueReport, PublicationOverride
from app.models.scoring import ScoreComponent, ScoreSnapshot

__all__ = [
    "AqiObservation",
    "AqiStation",
    "CrimeObservation",
    "DataChangelogEntry",
    "DataIngestionRun",
    "DataIssueReport",
    "DataQualityCheck",
    "DataSource",
    "EducationFacility",
    "GreenCoverObservation",
    "GreenSpace",
    "HealthcareFacility",
    "InfrastructureProject",
    "Locality",
    "LocalityAccessibility",
    "MarketBenchmark",
    "ProjectLocalityImpact",
    "PropertyPriceObservation",
    "PublicationOverride",
    "ScoreComponent",
    "ScoreSnapshot",
    "SourceDataset",
    "TransitInfrastructure",
]
