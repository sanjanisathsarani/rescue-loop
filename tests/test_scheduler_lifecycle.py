"""Unit tests for automatic rescue scheduler lifecycle."""

from unittest.mock import MagicMock

import pytest

from logic import scheduler

@pytest.fixture
def mock_scheduler(monkeypatch):
    """Replace the real background scheduler with a mock."""

    instance = MagicMock()
    instance.running = False

    monkeypatch.setattr(
        scheduler,
        "scheduler",
        instance
    )

    return instance

def test_scheduler_starts_successfully(mock_scheduler):

    scheduler.start_scheduler()

    mock_scheduler.add_job.assert_called_once()
    mock_scheduler.start.assert_called_once()

def test_scheduler_job_configuration(mock_scheduler):

    scheduler.start_scheduler()

    mock_scheduler.add_job.assert_called_once_with(
        scheduler.run_rescue_cycle,
        trigger="interval",
        minutes=5,
        id="auto_rescue_job",
        replace_existing=True,
        max_instances=1,
        coalesce=True
    )

def test_scheduler_registers_job_before_start(mock_scheduler):

    scheduler.start_scheduler()

    method_names = [
        call[0] for call in mock_scheduler.method_calls
    ]

    assert method_names == ["add_job", "start"]

def test_scheduler_prevents_duplicate_start(mock_scheduler):

    mock_scheduler.running = True

    scheduler.start_scheduler()

    mock_scheduler.add_job.assert_not_called()
    mock_scheduler.start.assert_not_called()

def test_running_scheduler_shuts_down(mock_scheduler):

    mock_scheduler.running = True

    scheduler.stop_scheduler()

    mock_scheduler.shutdown.assert_called_once_with(
        wait=False
    )

def test_stopped_scheduler_does_not_shutdown(mock_scheduler):

    mock_scheduler.running = False

    scheduler.stop_scheduler()

    mock_scheduler.shutdown.assert_not_called()


def test_cycle_defaults_to_detection_only(monkeypatch):
    monkeypatch.delenv("RESCUE_REFRESH_RISK", raising=False)
    refresh = MagicMock()
    monkeypatch.setattr(scheduler, "run_risk_update", refresh)
    monkeypatch.setattr(scheduler, "process_auto_rescue", lambda: [1])
    assert scheduler.run_rescue_cycle() == [1]
    refresh.assert_not_called()


def test_cycle_refreshes_before_detection(monkeypatch):
    monkeypatch.setenv("RESCUE_REFRESH_RISK", "1")
    steps = []
    monkeypatch.setattr(scheduler, "run_risk_update", lambda: steps.append("refresh"))
    monkeypatch.setattr(scheduler, "process_auto_rescue", lambda: steps.append("scan"))
    scheduler.run_rescue_cycle()
    assert steps == ["refresh", "scan"]


def test_cycle_skips_scan_after_refresh_failure(monkeypatch):
    monkeypatch.setenv("RESCUE_REFRESH_RISK", "1")
    refresh = MagicMock(side_effect=RuntimeError("Refresh failed"))
    scan = MagicMock()
    monkeypatch.setattr(scheduler, "run_risk_update", refresh)
    monkeypatch.setattr(scheduler, "process_auto_rescue", scan)
    with pytest.raises(RuntimeError, match="Refresh failed"):
        scheduler.run_rescue_cycle()
    scan.assert_not_called()
