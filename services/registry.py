from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict

from models.permit_models import CheckName, PermitSubmission
from rules.rule_engine import DEFAULT_RULE_PACK_ID
from services.common import ServiceResult
from services.document_service import check_documents
from services.energy_service import check_energy_information
from services.fire_safety_service import check_fire_safety_information
from services.geometry_service import check_geometry


@dataclass(frozen=True)
class ServiceDefinition:
    name: CheckName
    title: str
    version: str
    description: str
    handler: Callable[[PermitSubmission, str], ServiceResult]


SERVICE_REGISTRY: Dict[CheckName, ServiceDefinition] = {
    CheckName.geometry: ServiceDefinition(
        CheckName.geometry,
        "Geometry and spatial consistency",
        "2.0",
        "Configuration-driven geometry and spatial information checks.",
        check_geometry,
    ),
    CheckName.energy: ServiceDefinition(
        CheckName.energy,
        "Energy information completeness",
        "2.0",
        "Configuration-driven envelope and energy-system checks.",
        check_energy_information,
    ),
    CheckName.fire_safety: ServiceDefinition(
        CheckName.fire_safety,
        "Fire-safety information completeness",
        "2.0",
        "Configuration-driven fire-safety information checks.",
        check_fire_safety_information,
    ),
    CheckName.documents: ServiceDefinition(
        CheckName.documents,
        "Document package and exchange metadata",
        "2.0",
        "Configuration-driven format, provenance, and package checks.",
        check_documents,
    ),
}


def public_service_catalog() -> list[dict]:
    return [
        {
            "name": definition.name.value,
            "title": definition.title,
            "version": definition.version,
            "description": definition.description,
            "default_rule_pack": DEFAULT_RULE_PACK_ID,
        }
        for definition in SERVICE_REGISTRY.values()
    ]
