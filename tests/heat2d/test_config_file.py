"""Testy odczytu i walidacji pliku konfiguracyjnego (kryteria 2 i 15)."""

from pathlib import Path

import pytest

from heat2d.config_file import SimulationConfigError, load_config
from heat2d.model import LimitKind, SimulationConfig
from heat2d.settings import ScenarioKind, SourceProfile


def _write_config(tmp_path: Path, text: str) -> Path:
    """Zapisuje tekst konfiguracji do pliku w katalogu tymczasowym testu."""
    path = tmp_path / "simulation.toml"
    path.write_text(text, encoding="utf-8")
    return path


def _replace_once(text: str, old: str, new: str) -> str:
    """Podmienia fragment występujący w tekście dokładnie raz, żeby test psuł tylko zamierzone pole."""
    assert text.count(old) == 1, old
    return text.replace(old, new)


def _load_error(tmp_path: Path, text: str) -> SimulationConfigError:
    """Wczytuje zepsutą konfigurację i zwraca zgłoszony błąd."""
    with pytest.raises(SimulationConfigError) as caught:
        load_config(_write_config(tmp_path, text))
    return caught.value


def test_real_config_has_five_sourced_materials_and_four_scenarios(simulation_config: SimulationConfig) -> None:
    """Prawdziwy plik ma pięć materiałów, każdą wartość ze źródłem, i cztery scenariusze."""
    assert set(simulation_config.materials) == {"carbon_steel", "stainless_304", "aluminum", "copper", "fr4"}
    for material in simulation_config.materials.values():
        for sourced in (
            material.density,
            material.specific_heat,
            material.conductivity,
            material.conductivity_through,
            material.temperature_limit_c,
        ):
            assert sourced.source.strip()
    assert set(simulation_config.scenarios) == set(ScenarioKind)
    assert simulation_config.materials["fr4"].limit_kind == LimitKind.GLASS_TRANSITION
    assert (
        simulation_config.materials["fr4"].conductivity_through.value
        < simulation_config.materials["fr4"].conductivity.value
    )


def test_real_config_converts_units_to_si(simulation_config: SimulationConfig) -> None:
    """Centymetry i milimetry z pliku trafiają do rekordów jako metry."""
    cooling = simulation_config.scenarios[ScenarioKind.COOLING]
    assert cooling.plate is not None
    assert cooling.plate.width_m == pytest.approx(0.20)
    assert cooling.plate.height_m == pytest.approx(0.10)
    assert cooling.plate.thickness_m == pytest.approx(0.002)
    element = simulation_config.scenarios[ScenarioKind.HEATED_ELEMENT]
    assert element.source is not None
    assert element.source.size_m == pytest.approx(0.02)
    assert element.source.profile == SourceProfile.CYCLE
    assert simulation_config.scenarios[ScenarioKind.ACADEMIC].plate is None
    assert simulation_config.scenarios[ScenarioKind.HEATING_PLATE].source is None
    assert simulation_config.heater.radius_m == pytest.approx(0.01)


def test_missing_file_reports_path(tmp_path: Path) -> None:
    """Brak pliku daje błąd ze ścieżką pliku jako polem."""
    path = tmp_path / "brak.toml"
    with pytest.raises(SimulationConfigError) as caught:
        load_config(path)
    assert caught.value.field_path == str(path)
    assert caught.value.value is None


def test_syntax_error_reports_path_and_position(tmp_path: Path, config_text: str) -> None:
    """Błąd składni TOML daje błąd ze ścieżką pliku i pozycją błędu."""
    error = _load_error(tmp_path, config_text + "\nzepsute = = 1\n")
    assert error.field_path == str(tmp_path / "simulation.toml")
    assert "line" in str(error.value)


def test_missing_key_is_reported(tmp_path: Path, config_text: str) -> None:
    """Brak wymaganego klucza wskazuje pełną ścieżkę pola."""
    text = _replace_once(config_text, "plate_height_cm = 10.0\nthickness_mm = 2.0\n", "plate_height_cm = 10.0\n")
    error = _load_error(tmp_path, text)
    assert error.field_path == "scenarios.cooling.thickness_mm"
    assert error.value is None


def test_unknown_key_is_reported(tmp_path: Path, config_text: str) -> None:
    """Klucz spoza schematu jest błędem, a nie cicho ignorowanym polem."""
    error = _load_error(tmp_path, _replace_once(config_text, "[heater]\n", "[heater]\nextra_key = 1\n"))
    assert error.field_path == "heater.extra_key"
    assert error.value == 1


def test_unknown_scenario_is_reported(tmp_path: Path, config_text: str) -> None:
    """Scenariusz spoza czterech znanych jest błędem."""
    error = _load_error(tmp_path, config_text + "\n[scenarios.extra]\ngrid_nodes = 50\n")
    assert error.field_path == "scenarios.extra"


def test_wrong_type_is_reported(tmp_path: Path, config_text: str) -> None:
    """Ułamkowa liczba węzłów jest błędem typu."""
    text = _replace_once(
        config_text, "grid_nodes = 200\ntime_step_s = 0.1\n", "grid_nodes = 200.5\ntime_step_s = 0.1\n"
    )
    error = _load_error(tmp_path, text)
    assert error.field_path == "scenarios.cooling.grid_nodes"
    assert error.value == 200.5


def test_wrong_enum_value_is_reported(tmp_path: Path, config_text: str) -> None:
    """Profil źródła spoza dozwolonych wartości jest błędem z listą dozwolonych."""
    error = _load_error(tmp_path, _replace_once(config_text, 'source_profile = "cycle"', 'source_profile = "pulse"'))
    assert error.field_path == "scenarios.heated_element.source_profile"
    assert "constant" in error.expected


def test_negative_conductivity_is_reported_with_field_and_value(tmp_path: Path, config_text: str) -> None:
    """Ujemna przewodność daje komunikat z nazwą pola i wartością (kryterium 2)."""
    error = _load_error(
        tmp_path,
        _replace_once(config_text, "conductivity_w_mk = { value = 237.0", "conductivity_w_mk = { value = -237.0"),
    )
    assert error.field_path == "materials.aluminum.conductivity_w_mk.value"
    assert error.value == -237.0
    assert str(error).startswith("materials.aluminum.conductivity_w_mk.value = -237.0: ")


def test_empty_source_is_reported(tmp_path: Path, config_text: str) -> None:
    """Wartość materiałowa bez źródła jest błędem."""
    old = 'conductivity_through_w_mk = { value = 237.0, source = "Równe conductivity_w_mk, materiał izotropowy" }'
    error = _load_error(
        tmp_path, _replace_once(config_text, old, 'conductivity_through_w_mk = { value = 237.0, source = " " }')
    )
    assert error.field_path == "materials.aluminum.conductivity_through_w_mk.source"


def test_value_out_of_range_is_reported(tmp_path: Path, config_text: str) -> None:
    """Wartość startowa spoza zakresu suwaka jest błędem z zakresem w jednostkach pliku."""
    error = _load_error(
        tmp_path, _replace_once(config_text, "initial_temperature_c = 200.0", "initial_temperature_c = 900.0")
    )
    assert error.field_path == "scenarios.cooling.initial_temperature_c"
    assert error.value == 900.0
    assert "[-20, 500] C" in error.expected


def test_grid_above_default_limit_is_reported(tmp_path: Path, config_text: str) -> None:
    """Siatka powyżej domyślnego limitu 200 jest błędem."""
    error = _load_error(tmp_path, _replace_once(config_text, "grid_nodes = 100", "grid_nodes = 201"))
    assert error.field_path == "scenarios.academic.grid_nodes"


def test_heat_transfer_above_biot_limit_for_fr4_is_reported(tmp_path: Path, config_text: str) -> None:
    """Na FR4 grubości 2 mm granica Biota to 14.5 W/(m^2 K), więc 20 jest błędem, a 10 nie."""
    text = _replace_once(config_text, 'material = "carbon_steel"', 'material = "fr4"')
    load_config(_write_config(tmp_path, text))
    cooling_tail = "heat_transfer_w_m2k = 10.0\ngrid_nodes = 200\ntime_step_s = 0.1\n"
    error = _load_error(tmp_path, _replace_once(text, cooling_tail, cooling_tail.replace("10.0", "20.0")))
    assert error.field_path == "scenarios.cooling.heat_transfer_w_m2k"
    assert error.value == 20.0
    assert "14.5" in error.expected


def test_source_outside_plate_is_reported(tmp_path: Path, config_text: str) -> None:
    """Źródło wystające poza płytkę jest błędem pola, które je wypycha."""
    error = _load_error(tmp_path, _replace_once(config_text, "source_center_x_cm = 5.0", "source_center_x_cm = 9.5"))
    assert error.field_path == "scenarios.heated_element.source_center_x_cm"
    assert error.value == 9.5


def test_unknown_material_is_reported(tmp_path: Path, config_text: str) -> None:
    """Materiał spoza sekcji materials jest błędem."""
    error = _load_error(tmp_path, _replace_once(config_text, 'material = "carbon_steel"', 'material = "wood"'))
    assert error.field_path == "scenarios.cooling.material"
    assert error.value == "wood"


def test_section_that_is_not_a_table_is_reported(tmp_path: Path, config_text: str) -> None:
    """Sekcja zapisana jako zwykła wartość zamiast tabeli jest błędem."""
    old = 'density_kg_m3 = { value = 2702.0, source = "Incropera, DeWitt, Bergman, Lavine, Fundamentals of Heat and Mass Transfer, tabela A.1, 300 K, wiersz Aluminum, pure" }'
    error = _load_error(tmp_path, _replace_once(config_text, old, "density_kg_m3 = 2702.0"))
    assert error.field_path == "materials.aluminum.density_kg_m3"
    assert error.expected == "tabela TOML"


def test_non_numeric_value_is_reported(tmp_path: Path, config_text: str) -> None:
    """Napis w miejscu liczby jest błędem typu."""
    error = _load_error(tmp_path, _replace_once(config_text, "power_w = 20.0", 'power_w = "dużo"'))
    assert error.field_path == "heater.power_w"
    assert error.expected == "liczba"
