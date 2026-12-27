from unittest.mock import MagicMock

import pytest

from scripts import recalculate_risk


def test_successful_risk_update(monkeypatch):
    conn = MagicMock()
    recalculate = MagicMock(return_value=5)

    monkeypatch.setattr(recalculate_risk, "get_db", lambda: conn)
    monkeypatch.setattr(
        recalculate_risk, "recalculate_food_risks", recalculate
    )

    assert recalculate_risk.run_risk_update() == 5

    conn.start_transaction.assert_called_once()
    recalculate.assert_called_once_with(conn)
    conn.commit.assert_called_once()
    conn.rollback.assert_not_called()
    conn.close.assert_called_once()


def test_failed_risk_update(monkeypatch):
    conn = MagicMock()
    recalculate = MagicMock(
        side_effect=RuntimeError("Database error")
    )

    monkeypatch.setattr(recalculate_risk, "get_db", lambda: conn)
    monkeypatch.setattr(
        recalculate_risk, "recalculate_food_risks", recalculate
    )

    with pytest.raises(RuntimeError):
        recalculate_risk.run_risk_update()

    conn.rollback.assert_called_once()
    conn.commit.assert_not_called()
    conn.close.assert_called_once()