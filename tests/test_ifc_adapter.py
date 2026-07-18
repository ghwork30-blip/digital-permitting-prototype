from pathlib import Path

from interoperability.ifc_adapter import (
    suggest_submission_patch,
    summarise_ifc_text,
)


DATA = Path(__file__).parents[1] / "data"


def sample_text():
    return (DATA / "sample_building.ifc").read_text(encoding="utf-8")


def test_ifc_summary_counts_storeys():
    summary = summarise_ifc_text(sample_text())
    assert summary["storey_count"] == 4


def test_ifc_summary_counts_spaces():
    summary = summarise_ifc_text(sample_text())
    assert summary["space_count"] == 2


def test_ifc_summary_extracts_project_name():
    summary = summarise_ifc_text(sample_text())
    assert "OIVA Demonstration Project" in summary["project_names"]


def test_ifc_patch_suggests_storeys():
    summary = summarise_ifc_text(sample_text())
    patch = suggest_submission_patch(summary)
    assert patch["building"]["storeys"] == 4


def test_ifc_adapter_is_explicitly_lightweight():
    summary = summarise_ifc_text(sample_text())
    assert summary["full_ifc_parser"] is False
    assert summary["warnings"]


def test_empty_ifc_produces_zero_counts():
    summary = summarise_ifc_text("")
    assert summary["entity_count"] == 0
    assert summary["storey_count"] == 0
