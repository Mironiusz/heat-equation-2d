"""Testy zakresów suwaków zależnych od scenariusza i limitu siatki."""

from heat2d.settings import GRID_NODES_FULL_LIMIT, Range, ScenarioKind, SettingKey, slider_range


def test_academic_scenario_has_its_own_ranges() -> None:
    """Czas jest w akademickim bezwymiarowy, a siatka zaczyna się od 10 węzłów."""
    assert slider_range(SettingKey.TIME_STEP, ScenarioKind.ACADEMIC) == Range(1e-6, 1e-2)
    assert slider_range(SettingKey.TEMPO, ScenarioKind.ACADEMIC) == Range(1e-6, 1e-2)
    assert slider_range(SettingKey.GRID_NODES, ScenarioKind.ACADEMIC) == Range(10, 200)
    assert slider_range(SettingKey.TIME_STEP, ScenarioKind.COOLING) == Range(1e-3, 10.0)
    assert slider_range(SettingKey.HEATER_POWER, ScenarioKind.ACADEMIC) == Range(1.0, 200.0)


def test_full_grid_limit_raises_only_grid_range() -> None:
    """Pełny limit zmienia górę siatki i nic więcej."""
    for scenario, low in ((ScenarioKind.ACADEMIC, 10), (ScenarioKind.HEATING_PLATE, 20)):
        assert slider_range(SettingKey.GRID_NODES, scenario, full_grid=True) == Range(low, GRID_NODES_FULL_LIMIT)
    assert slider_range(SettingKey.TEMPO, ScenarioKind.COOLING, full_grid=True) == Range(1e-3, 100.0)
