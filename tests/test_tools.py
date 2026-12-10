import pytest
from agent import tools

def test_calculator_acres_and_units():
    assert tools.fertiliser_calculator(10, 2.5, "acres")["total_kg"] == 25.0
    assert tools.fertiliser_calculator(10, 160, "perches")["acres"] == 1.0
    assert tools.fertiliser_calculator(10, 1, "hectare")["acres"] == pytest.approx(2.4711, rel=1e-3)

def test_calculator_rejects_bad_input():
    with pytest.raises(ValueError):
        tools.fertiliser_calculator(10, 0, "acres")
    with pytest.raises(ValueError):
        tools.fertiliser_calculator(10, 1, "furlongs")

def test_officer_request_needs_confirmation(tmp_path, monkeypatch):
    monkeypatch.setattr(tools.config, "DB_PATH", str(tmp_path / "t.sqlite"))
    draft = tools.prepare_officer_request("Synthetic test", "Fictional request")
    assert tools.save_officer_request(draft, confirmed=False)["saved"] is False
    assert tools.save_officer_request(draft, confirmed=True)["saved"] is True
