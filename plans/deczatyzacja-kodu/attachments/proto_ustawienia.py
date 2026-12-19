"""Prototyp tabeli ustawień z etapu 2: czy 17 wierszy oddaje dzisiejsze suwaki, zakresy i plik TOML bez wyjątków.

Importuje nazwy sprzed etapu 1, więc działa tylko na kodzie z commita 3091b8d.
"""

import math
import os
import tomllib
from dataclasses import dataclass

os.environ["QT_QPA_PLATFORM"] = "offscreen"

import wzorzec
from PySide6.QtWidgets import QApplication, QFormLayout

from heat2d import heat2d_config as old
from heat2d.heat2d_gui.heat2d_gui_controls import ControlPanel, LinearSlider, LogSlider
from heat2d.heat2d_helpers import heat2d_helpers_config_file as old_file
from heat2d.heat2d_helpers.heat2d_helpers_domain import resolve_heat_transfer_max, resolve_source_in_plate
from heat2d.heat2d_logic import _HEATER_FIELDS, _PLATE_FIELDS, _SCENARIO_FIELDS, _SOURCE_FIELDS
from heat2d.heat2d_records import (
    ChangeEffect,
    HeaterSettings,
    PlateSettings,
    ScenarioKind,
    SettingKey,
    SourceProfile,
    SourceSettings,
)


@dataclass(frozen=True)
class Unit:
    name: str
    to_si: float = 1.0
    per_si: float = 1.0


CM = Unit("cm", 0.01, 100.0)
MM = Unit("mm", 0.001, 1000.0)
SECOND, WATT, CELSIUS = Unit("s"), Unit("W"), Unit("C")


@dataclass(frozen=True)
class Slider:
    section: str
    field: str
    label: str
    low: float
    high: float
    toml_key: str
    unit: Unit
    decimals: int | None  # None: skala logarytmiczna i trzy cyfry znaczące
    restarts: bool = False


K = SettingKey
SLIDERS = {
    K.TEMPO: Slider("scenario", "tempo", "Tempo (czas na klatkę)", 1e-3, 100.0, "tempo_s", SECOND, None),
    K.GRID_NODES: Slider("scenario", "grid_nodes", "Siatka (węzły na dłuższym boku)", 20, 200, "grid_nodes", Unit(""), 0, restarts=True),
    K.TIME_STEP: Slider("scenario", "time_step", "Krok czasu dt", 1e-3, 10.0, "time_step_s", SECOND, None),
    K.PLATE_WIDTH: Slider("plate", "width_m", "Szerokość", 0.02, 0.50, "plate_width_cm", CM, 1, restarts=True),
    K.PLATE_HEIGHT: Slider("plate", "height_m", "Wysokość", 0.02, 0.50, "plate_height_cm", CM, 1, restarts=True),
    K.THICKNESS: Slider("plate", "thickness_m", "Grubość d", 0.0002, 0.005, "thickness_mm", MM, 2),
    K.INITIAL_TEMPERATURE: Slider("plate", "initial_temperature_c", "Temp. początkowa", -20.0, 500.0, "initial_temperature_c", CELSIUS, 0),
    K.AMBIENT_TEMPERATURE: Slider("plate", "ambient_temperature_c", "Temp. otoczenia", -20.0, 50.0, "ambient_temperature_c", CELSIUS, 1),
    K.HEAT_TRANSFER: Slider(
        "plate",
        "heat_transfer_w_m2k",
        "Przejmowanie ciepła h",
        2.0,
        100.0,
        "heat_transfer_w_m2k",
        Unit("W/(m^2 K)"),
        1,
    ),
    K.SOURCE_POWER: Slider("source", "power_w", "Moc P", 0.1, 50.0, "source_power_w", WATT, None),
    K.SOURCE_SIZE: Slider("source", "size_m", "Bok źródła", 0.005, 0.10, "source_size_cm", CM, 1, restarts=True),
    K.SOURCE_CENTER_X: Slider("source", "center_x_m", "Środek x", 0.0, 0.50, "source_center_x_cm", CM, 1, restarts=True),
    K.SOURCE_CENTER_Y: Slider("source", "center_y_m", "Środek y", 0.0, 0.50, "source_center_y_cm", CM, 1, restarts=True),
    K.CYCLE_ON: Slider("source", "cycle_on_s", "Czas włączenia", 1.0, 600.0, "cycle_on_s", SECOND, 0),
    K.CYCLE_OFF: Slider("source", "cycle_off_s", "Czas wyłączenia", 1.0, 600.0, "cycle_off_s", SECOND, 0),
    K.HEATER_POWER: Slider("heater", "power_w", "Moc nagrzewnicy", 1.0, 200.0, "power_w", WATT, None),
    K.HEATER_RADIUS: Slider("heater", "radius_m", "Promień", 0.002, 0.030, "radius_mm", MM, 1),
}

SI = ScenarioKind.COOLING
OLD_RANGES = {
    K.TEMPO: old.TEMPO_RANGES[SI],
    K.TIME_STEP: old.TIME_STEP_RANGES[SI],
    K.PLATE_WIDTH: old.PLATE_SIZE_RANGE,
    K.PLATE_HEIGHT: old.PLATE_SIZE_RANGE,
    K.THICKNESS: old.THICKNESS_RANGE,
    K.INITIAL_TEMPERATURE: old.INITIAL_TEMPERATURE_RANGE,
    K.AMBIENT_TEMPERATURE: old.AMBIENT_TEMPERATURE_RANGE,
    K.HEAT_TRANSFER: old.HEAT_TRANSFER_RANGE,
    K.SOURCE_POWER: old.SOURCE_POWER_RANGE,
    K.SOURCE_SIZE: old.SOURCE_SIZE_RANGE,
    K.CYCLE_ON: old.CYCLE_RANGE,
    K.CYCLE_OFF: old.CYCLE_RANGE,
    K.HEATER_POWER: old.HEATER_POWER_RANGE,
    K.HEATER_RADIUS: old.HEATER_RADIUS_RANGE,
}
OLD_FIELDS = {"scenario": _SCENARIO_FIELDS, "plate": _PLATE_FIELDS, "source": _SOURCE_FIELDS, "heater": _HEATER_FIELDS}


def check_against_code() -> None:
    QApplication([])
    panel = ControlPanel({"aluminum": "Aluminium"})
    data = tomllib.loads(old.DEFAULT_CONFIG_PATH.read_text(encoding="utf-8"))
    sections = {"heater": data["heater"]} | dict.fromkeys(("scenario", "plate", "source"), data["scenarios"]["heated_element"])
    assert list(panel._sliders) == list(SLIDERS), "kolejność w oknie"
    for key, row in SLIDERS.items():
        widget = panel._sliders[key]
        form = widget.parent().layout()
        assert isinstance(form, QFormLayout)
        assert form.labelForField(widget).text() == row.label, key
        assert (widget._unit, widget._display_scale) == (row.unit.name, row.unit.per_si), key
        assert isinstance(widget, LogSlider if row.decimals is None else LinearSlider), key
        assert row.decimals is None or row.decimals == widget._decimals, key
        assert OLD_FIELDS[row.section][key] == row.field, key
        assert row.restarts == (old.CHANGE_EFFECTS[key] == ChangeEffect.RESTART), key
        assert row.toml_key in sections[row.section], key
        if key in OLD_RANGES:
            assert (row.low, row.high) == (OLD_RANGES[key].low, OLD_RANGES[key].high), key
    numbers = {row.toml_key for row in SLIDERS.values() if row.section != "heater"}
    texts = {"material", "source_profile"}
    assert numbers | texts == old_file._PLATE_KEYS | old_file._SOURCE_KEYS, "klucze TOML"
    print(f"{len(SLIDERS)} wierszy zgadza się z oknem, zakresami, skutkami zmian i kluczami TOML")


def read(table: dict, prefix: str, row: Slider, low: float, high: float, unit: str, key: str = "") -> float:
    key = key or row.toml_key
    value = old_file._read_number(table, key, prefix) * row.unit.to_si
    if not low <= value <= high:
        bounds = f"[{low / row.unit.to_si:g}, {high / row.unit.to_si:g}] {unit}".rstrip()
        raise old_file.SimulationConfigError(f"{prefix}.{key}", table[key], f"wartość w zakresie {bounds}")
    return value


def read_rows(table: dict, prefix: str, section: str, skip: tuple[SettingKey, ...] = ()) -> dict[str, float]:
    rows = [row for key, row in SLIDERS.items() if row.section == section and key not in skip]
    return {row.field: read(table, prefix, row, row.low, row.high, row.unit.name) for row in rows}


def read_plate(table: dict, prefix: str, materials: dict) -> PlateSettings:
    material = old_file._read_text(table, "material", prefix)
    if material not in materials:
        expected = f"materiał z sekcji materials: {', '.join(materials)}"
        raise old_file.SimulationConfigError(f"{prefix}.material", material, expected)
    values = read_rows(table, prefix, "plate", skip=(K.HEAT_TRANSFER,))
    row = SLIDERS[K.HEAT_TRANSFER]
    high = resolve_heat_transfer_max(materials[material], values["thickness_m"])
    h = read(table, prefix, row, row.low, high, f"{row.unit.name}, góra z liczby Biota")
    return PlateSettings(material_key=material, heat_transfer_w_m2k=h, **values)


def read_source(table: dict, prefix: str, plate: PlateSettings) -> SourceSettings:
    centers = (K.SOURCE_CENTER_X, K.SOURCE_CENTER_Y)
    values = read_rows(table, prefix, "source", skip=centers)
    profile = old_file._read_choice(table, "source_profile", prefix, SourceProfile)
    for key in centers:
        row = SLIDERS[key]
        values[row.field] = old_file._read_number(table, row.toml_key, prefix) * row.unit.to_si
    source = SourceSettings(profile=profile, **values)
    fitted = resolve_source_in_plate(source, plate)
    for key in (K.SOURCE_SIZE, *centers):
        row = SLIDERS[key]
        if getattr(source, row.field) != getattr(fitted, row.field):
            path = f"{prefix}.{row.toml_key}"
            raise old_file.SimulationConfigError(path, table[row.toml_key], "źródło musi leżeć w całości na płytce")
    return source


def check_toml() -> None:
    """Odczyt z tabeli podmieniony w dzisiejszym module ma dać te same komunikaty co wzorzec."""
    before = list(wzorzec.config_lines())
    old_file._build_plate = read_plate
    old_file._build_source = read_source
    old_file._build_heater = lambda table: old_file._require_exact_keys(table, "heater", old_file._HEATER_KEYS) or HeaterSettings(**read_rows(table, "heater", "heater"))
    after = list(wzorzec.config_lines())
    different = [(a, b) for a, b in zip(before, after, strict=True) if a != b]
    print(f"komunikaty: {len(before)} przypadków, różnych {len(different)}")
    for a, b in different[:5]:
        print(f"  było: {a}\n  jest: {b}")


def check_one_factor() -> None:
    """Czy wystarczy jeden przelicznik na jednostkę, czyli wyświetlanie przez dzielenie zamiast mnożenia."""
    different = 0
    for row in SLIDERS.values():
        if row.decimals is None or row.unit.per_si == 1.0:
            continue
        positions = round((row.high - row.low) * row.unit.per_si * 10**row.decimals)
        assert positions == round((row.high - row.low) / row.unit.to_si * 10**row.decimals)
        for k in range(positions + 1):
            value = row.low + (row.high - row.low) * k / positions
            shown = [f"{v:.{row.decimals}f}" for v in (value * row.unit.per_si, value / row.unit.to_si)]
            different += shown[0] != shown[1]
    print(f"etykiety różne po zamianie mnożenia na dzielenie: {different}")
    assert math.isclose(CM.to_si * CM.per_si, 1.0)


if __name__ == "__main__":
    check_against_code()
    check_one_factor()
    check_toml()
