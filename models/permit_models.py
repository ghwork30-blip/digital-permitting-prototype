from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    model_validator,
)


class StrictModel(BaseModel):
    """Base model that rejects unknown fields to protect data quality."""

    model_config = ConfigDict(extra="forbid")


class CheckName(str, Enum):
    geometry = "geometry"
    energy = "energy"
    fire_safety = "fire_safety"
    documents = "documents"


class BuildingUse(str, Enum):
    residential = "residential"
    office = "office"
    education = "education"
    healthcare = "healthcare"
    retail = "retail"
    industrial = "industrial"
    mixed_use = "mixed_use"
    other = "other"


class Applicant(StrictModel):
    organisation: str = Field(min_length=2, max_length=200)
    contact_name: str = Field(min_length=2, max_length=150)
    email: EmailStr


class Location(StrictModel):
    municipality: str = Field(min_length=2, max_length=120)
    address: str = Field(min_length=3, max_length=250)
    postal_code: str = Field(min_length=3, max_length=20)
    country: str = Field(default="Netherlands", min_length=2, max_length=120)
    parcel_id: Optional[str] = Field(default=None, max_length=100)
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)


class DocumentSubmission(StrictModel):
    name: str = Field(min_length=2, max_length=200)
    document_type: str = Field(min_length=2, max_length=40)
    reference: str = Field(min_length=2, max_length=500)
    version: str = Field(default="1.0", min_length=1, max_length=30)
    issued_by: Optional[str] = Field(default=None, max_length=200)


class EnvelopeInformation(StrictModel):
    wall_u_value_w_m2k: Optional[float] = Field(default=None, gt=0, le=10)
    roof_u_value_w_m2k: Optional[float] = Field(default=None, gt=0, le=10)
    window_u_value_w_m2k: Optional[float] = Field(default=None, gt=0, le=10)
    glazing_ratio_percent: Optional[float] = Field(default=None, ge=0, le=100)


class EnergySystemInformation(StrictModel):
    heating_system: Optional[str] = Field(default=None, max_length=150)
    cooling_system: Optional[str] = Field(default=None, max_length=150)
    ventilation_system: Optional[str] = Field(default=None, max_length=150)
    renewable_systems: List[str] = Field(default_factory=list)
    estimated_primary_energy_kwh_m2_year: Optional[float] = Field(
        default=None, ge=0, le=2000
    )


class FireSafetyInformation(StrictModel):
    occupancy_class: Optional[str] = Field(default=None, max_length=100)
    evacuation_routes: Optional[int] = Field(default=None, ge=0, le=100)
    fire_compartments: Optional[int] = Field(default=None, ge=0, le=1000)
    detection_system: Optional[bool] = None
    sprinkler_system: Optional[bool] = None


class BuildingInformation(StrictModel):
    use_type: BuildingUse
    gross_floor_area_m2: float = Field(gt=0, le=5_000_000)
    conditioned_floor_area_m2: float = Field(gt=0, le=5_000_000)
    footprint_area_m2: Optional[float] = Field(default=None, gt=0, le=5_000_000)
    height_m: float = Field(gt=0, le=1000)
    storeys: int = Field(gt=0, le=200)
    residential_units: int = Field(default=0, ge=0, le=100_000)
    basement_storeys: int = Field(default=0, ge=0, le=20)
    construction_year: Optional[int] = Field(default=None, ge=1000, le=2200)
    envelope: EnvelopeInformation = Field(default_factory=EnvelopeInformation)
    energy_systems: EnergySystemInformation = Field(
        default_factory=EnergySystemInformation
    )
    fire_safety: FireSafetyInformation = Field(
        default_factory=FireSafetyInformation
    )

    @model_validator(mode="after")
    def validate_building_relationships(self) -> "BuildingInformation":
        if self.conditioned_floor_area_m2 > self.gross_floor_area_m2:
            raise ValueError(
                "conditioned_floor_area_m2 cannot exceed gross_floor_area_m2"
            )
        if (
            self.footprint_area_m2 is not None
            and self.footprint_area_m2 > self.gross_floor_area_m2
        ):
            raise ValueError(
                "footprint_area_m2 cannot exceed gross_floor_area_m2"
            )
        if self.basement_storeys > self.storeys:
            raise ValueError("basement_storeys cannot exceed storeys")
        return self


class PermitSubmission(StrictModel):
    schema_version: str = Field(default="1.1", pattern=r"^\d+\.\d+$")
    project_id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9._-]{2,49}$")
    submission_title: str = Field(min_length=3, max_length=250)
    submitted_at: Optional[datetime] = None
    applicant: Applicant
    location: Location
    building: BuildingInformation
    documents: List[DocumentSubmission] = Field(default_factory=list)
    requested_checks: List[CheckName] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_submission_relationships(self) -> "PermitSubmission":
        if len(self.requested_checks) != len(set(self.requested_checks)):
            raise ValueError("requested_checks must not contain duplicates")

        references = [document.reference.lower() for document in self.documents]
        if len(references) != len(set(references)):
            raise ValueError("document references must be unique")
        return self
