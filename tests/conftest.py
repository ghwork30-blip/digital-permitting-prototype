import json
from pathlib import Path

import pytest

from models.permit_models import PermitSubmission


DATA = Path(__file__).parents[1] / "data"


def load_json(name: str) -> dict:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


@pytest.fixture
def complete_raw() -> dict:
    return load_json("sample_permit_submission.json")


@pytest.fixture
def incomplete_raw() -> dict:
    return load_json("incomplete_submission.json")


@pytest.fixture
def inconsistent_raw() -> dict:
    return load_json("inconsistent_submission.json")


@pytest.fixture
def complete_submission(complete_raw: dict) -> PermitSubmission:
    return PermitSubmission.model_validate(complete_raw)


@pytest.fixture
def incomplete_submission(incomplete_raw: dict) -> PermitSubmission:
    return PermitSubmission.model_validate(incomplete_raw)


@pytest.fixture
def inconsistent_submission(inconsistent_raw: dict) -> PermitSubmission:
    return PermitSubmission.model_validate(inconsistent_raw)
