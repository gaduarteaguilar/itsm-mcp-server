"""Automated tests for the ITSM business rules in itsm_core.py."""

import pytest

from itsm_core import calculate_priority, check_sla, get_runbook


# ---------- Priority matrix ----------

@pytest.mark.parametrize(
    "impact, urgency, expected",
    [
        ("High", "High", "P1"),
        ("High", "Medium", "P2"),
        ("High", "Low", "P3"),
        ("Medium", "High", "P2"),
        ("Medium", "Medium", "P3"),
        ("Medium", "Low", "P4"),
        ("Low", "High", "P3"),
        ("Low", "Medium", "P4"),
        ("Low", "Low", "P4"),
    ],
)
def test_priority_matrix(impact, urgency, expected):
    """Every impact and urgency pair gives the priority in the matrix."""
    assert calculate_priority(impact, urgency)["priority"] == expected


def test_priority_accepts_any_capitalisation_and_spaces():
    """Input such as ' high ' is tidied to 'High'."""
    result = calculate_priority(" high ", "MEDIUM")
    assert result == {"impact": "High", "urgency": "Medium", "priority": "P2"}


def test_priority_rejects_unknown_impact():
    with pytest.raises(ValueError, match="Impact must be"):
        calculate_priority("Huge", "Low")


def test_priority_rejects_unknown_urgency():
    with pytest.raises(ValueError, match="Urgency must be"):
        calculate_priority("High", "Medum")


# ---------- SLA status: the brief's verification cases ----------

@pytest.mark.parametrize(
    "minutes_open, expected_percentage, expected_status",
    [
        (300, 62.5, "Within SLA"),
        (400, 83.3, "At risk"),
        (500, 104.2, "Breached"),
    ],
)
def test_sla_verification_cases(minutes_open, expected_percentage, expected_status):
    result = check_sla("P2", minutes_open)
    assert result["resolution_target"] == 480
    assert result["percentage_used"] == expected_percentage
    assert result["status"] == expected_status


# ---------- SLA status: boundary values (P2 target is 480 minutes) ----------

@pytest.mark.parametrize(
    "minutes_open, expected_status",
    [
        (0, "Within SLA"),    # just logged
        (383, "Within SLA"),  # just under 80%
        (384, "At risk"),     # exactly 80%
        (480, "At risk"),     # exactly 100%
        (481, "Breached"),    # just over 100%
    ],
)
def test_sla_boundaries(minutes_open, expected_status):
    assert check_sla("P2", minutes_open)["status"] == expected_status


@pytest.mark.parametrize(
    "priority, target",
    [("P1", 240), ("P2", 480), ("P3", 1440), ("P4", 4320)],
)
def test_sla_resolution_targets(priority, target):
    assert check_sla(priority, 0)["resolution_target"] == target


def test_sla_accepts_lowercase_priority():
    assert check_sla("p2", 300)["priority"] == "P2"


def test_sla_rejects_unknown_priority():
    with pytest.raises(ValueError, match="Priority must be"):
        check_sla("P9", 10)


def test_sla_rejects_negative_minutes():
    with pytest.raises(ValueError, match="cannot be negative"):
        check_sla("P2", -1)


# ---------- Runbooks ----------

@pytest.mark.parametrize("category", ["network", "email", "access", "hardware", "software"])
def test_runbook_has_three_to_five_steps(category):
    steps = get_runbook(category)
    assert 3 <= len(steps) <= 5


def test_runbook_accepts_any_capitalisation():
    assert get_runbook(" Network ") == get_runbook("network")


def test_runbook_rejects_unknown_category():
    with pytest.raises(ValueError, match="Category must be"):
        get_runbook("printer")