"""Integration test for real background scheduler execution."""

from datetime import datetime, timezone
from threading import Event
from unittest.mock import MagicMock

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.events import EVENT_JOB_EXECUTED, EVENT_JOB_ERROR

from logic import scheduler


def test_real_scheduler_execution(monkeypatch):
    instance = BackgroundScheduler()
    completed = Event()
    results = []

    refresh = MagicMock()
    scan = MagicMock(return_value=[])

    monkeypatch.setattr(scheduler, "scheduler", instance)
    monkeypatch.setattr(scheduler, "run_risk_update", refresh)
    monkeypatch.setattr(scheduler, "process_auto_rescue", scan)
    monkeypatch.delenv("RESCUE_REFRESH_RISK", raising=False)

    def listener(event):
        results.append(event)
        completed.set()

    instance.add_listener(
        listener,
        EVENT_JOB_EXECUTED | EVENT_JOB_ERROR
    )

    try:
        scheduler.start_scheduler()

        assert instance.running

        job = instance.get_job("auto_rescue_job")
        assert job is not None

        instance.modify_job(
            "auto_rescue_job",
            next_run_time=datetime.now(timezone.utc)
        )

        assert completed.wait(timeout=10)
        assert results[0].exception is None
        assert results[0].retval == []

        scan.assert_called_once()
        refresh.assert_not_called()

    finally:
        scheduler.stop_scheduler()

    assert not instance.running