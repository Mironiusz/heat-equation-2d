"""Odczyt i ścisła walidacja pliku `config/simulation.toml`.

To jedyne miejsce, które zna format pliku: nazwy kluczy z jednostkami, przeliczenie cm i mm na m oraz
zapis wartości materiałowych jako `{ value, source }`. Reszta kodu dostaje gotowy `SimulationConfig`.
Każdy błąd kończy się `SimulationConfigError` ze ścieżką pola i wartością, bez wartości zapasowych.
"""

import tomllib
from collections.abc import Mapping
from enum import StrEnum
from pathlib import Path

from heat2d.model import (
    HeaterSettings,
    LimitKind,
    Material,
    PlateSettings,
    ScenarioSettings,
    SimulationConfig,
    SourcedValue,
    SourceSettings,
)
from heat2d.physics import fit_source_to_plate, max_heat_transfer
from heat2d.settings import (
    AMBIENT_TEMPERATURE_RANGE,
    CYCLE_RANGE,
    GRID_NODES_LIMIT_DEFAULT,
    GRID_NODES_MIN,
    HEAT_TRANSFER_RANGE,
    HEATER_POWER_RANGE,
    HEATER_RADIUS_RANGE,
    INITIAL_TEMPERATURE_RANGE,
    PLATE_SIZE_RANGE,
    SOURCE_POWER_RANGE,
    SOURCE_SIZE_RANGE,
    TEMPO_RANGES,
    THICKNESS_RANGE,
    TIME_STEP_RANGES,
    ScenarioKind,
    SliderRange,
    SourceProfile,
)

_CM = 0.01
_MM = 0.001
_ABSOLUTE_ZERO_C = -273.15

_TOP_KEYS = frozenset({"materials", "scenarios", "heater"})
_HEATER_KEYS = frozenset({"power_w", "radius_mm"})
_MATERIAL_KEYS = frozenset(
    {
        "name",
        "limit_kind",
        "density_kg_m3",
        "specific_heat_j_kgk",
        "conductivity_w_mk",
        "conductivity_through_w_mk",
        "temperature_limit_c",
    },
)
_SOURCED_KEYS = frozenset({"value", "source"})
_ACADEMIC_KEYS = frozenset({"grid_nodes", "time_step", "tempo"})
_PLATE_KEYS = frozenset(
    {
        "material",
        "plate_width_cm",
        "plate_height_cm",
        "thickness_mm",
        "initial_temperature_c",
        "ambient_temperature_c",
        "heat_transfer_w_m2k",
        "grid_nodes",
        "time_step_s",
        "tempo_s",
    },
)
_SOURCE_KEYS = frozenset(
    {
        "source_power_w",
        "source_profile",
        "source_size_cm",
        "source_center_x_cm",
        "source_center_y_cm",
        "cycle_on_s",
        "cycle_off_s",
    }
)
_SOURCE_SCENARIOS = frozenset({ScenarioKind.HEATED_ELEMENT})


class SimulationConfigError(ValueError):
    """Błąd pliku konfiguracyjnego: które pole, jaka wartość i czego oczekiwano."""

    def __init__(self, field_path: str, value: object, expected: str) -> None:
        """Zapamiętuje ścieżkę pola, błędną wartość i opis oczekiwania, a komunikat składa jako `<pole> = <wartość>: <oczekiwanie>`."""
        super().__init__(f"{field_path} = {value!r}: {expected}")
        self.field_path = field_path
        self.value = value
        self.expected = expected


def load_config(path: Path) -> SimulationConfig:
    """Wczytuje plik konfiguracyjny, sprawdza każde pole i przelicza jednostki na SI.

    Zgłasza `SimulationConfigError`, gdy pliku brak, gdy TOML ma błąd składni, gdy brakuje klucza albo jest klucz
    nieznany, gdy typ jest zły albo gdy wartość wychodzi poza dopuszczalny zakres.
    """
    data = _fetch_toml(path)
    _require_exact_keys(data, "", _TOP_KEYS)
    materials = _build_materials(_require_table(data, "materials", ""))
    scenarios = _build_scenarios(_require_table(data, "scenarios", ""), materials)
    heater = _build_heater(_require_table(data, "heater", ""))
    return SimulationConfig(materials=materials, scenarios=scenarios, heater=heater)


def _fetch_toml(path: Path) -> dict[str, object]:
    """Czyta plik TOML, a brak pliku albo błąd składni zamienia na `SimulationConfigError` ze ścieżką pliku."""
    if not path.is_file():
        raise SimulationConfigError(str(path), None, "plik konfiguracyjny musi istnieć")
    try:
        with path.open("rb") as handle:
            return tomllib.load(handle)
    except tomllib.TOMLDecodeError as error:
        raise SimulationConfigError(str(path), str(error), "poprawna składnia TOML") from error


def _join(prefix: str, key: str) -> str:
    """Skleja ścieżkę pola w postaci `sekcja.klucz`."""
    return f"{prefix}.{key}" if prefix else key


def _require_exact_keys(table: Mapping[str, object], prefix: str, expected: frozenset[str]) -> None:
    """Sprawdza, że tabela ma dokładnie oczekiwane klucze: zgłasza pierwszy brakujący, a potem pierwszy nieznany."""
    missing = sorted(expected - table.keys())
    if missing:
        raise SimulationConfigError(_join(prefix, missing[0]), None, "wymagany klucz")
    unknown = sorted(table.keys() - expected)
    if unknown:
        raise SimulationConfigError(
            _join(prefix, unknown[0]), table[unknown[0]], f"nieznany klucz, dozwolone: {', '.join(sorted(expected))}"
        )


def _require_table(table: Mapping[str, object], key: str, prefix: str) -> Mapping[str, object]:
    """Zwraca podtabelę TOML spod klucza albo zgłasza błąd, gdy wartość nie jest tabelą."""
    value = table[key]
    if not isinstance(value, dict):
        raise SimulationConfigError(_join(prefix, key), value, "tabela TOML")
    return value


def _format_bounds(bounds: SliderRange, factor: float, unit: str) -> str:
    """Opisuje zakres w jednostkach pliku, np. `[2, 50] cm`."""
    return f"[{bounds.low / factor:g}, {bounds.high / factor:g}]{' ' + unit if unit else ''}"


def _read_number(table: Mapping[str, object], key: str, prefix: str) -> float:
    """Zwraca liczbę (`int` albo `float`, bez `bool`) spod klucza albo zgłasza błąd typu."""
    value = table[key]
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise SimulationConfigError(_join(prefix, key), value, "liczba")
    return float(value)


def _read_in_range(
    table: Mapping[str, object], key: str, prefix: str, bounds: SliderRange, factor: float = 1.0, unit: str = ""
) -> float:
    """Zwraca liczbę przeliczoną na SI (`wartość * factor`), sprawdzając, że leży w zakresie `bounds` podanym w SI."""
    value = _read_number(table, key, prefix) * factor
    if not bounds.low <= value <= bounds.high:
        raise SimulationConfigError(
            _join(prefix, key), table[key], f"wartość w zakresie {_format_bounds(bounds, factor, unit)}"
        )
    return value


def _read_text(table: Mapping[str, object], key: str, prefix: str) -> str:
    """Zwraca niepusty napis spod klucza albo zgłasza błąd."""
    value = table[key]
    if not isinstance(value, str) or not value.strip():
        raise SimulationConfigError(_join(prefix, key), value, "niepusty napis")
    return value


def _read_choice[E: StrEnum](table: Mapping[str, object], key: str, prefix: str, choices: type[E]) -> E:
    """Zwraca wartość typu wyliczeniowego spod klucza albo zgłasza błąd z listą dozwolonych wartości."""
    value = table[key]
    allowed = [member.value for member in choices]
    if not isinstance(value, str) or value not in allowed:
        raise SimulationConfigError(_join(prefix, key), value, f"jedna z wartości: {', '.join(allowed)}")
    return choices(value)


def _read_sourced(table: Mapping[str, object], key: str, prefix: str, minimum: float) -> SourcedValue:
    """Zwraca wartość materiałową `{ value, source }`: liczbę większą od `minimum` i niepuste źródło."""
    path = _join(prefix, key)
    entry = _require_table(table, key, prefix)
    _require_exact_keys(entry, path, _SOURCED_KEYS)
    value = _read_number(entry, "value", path)
    if value <= minimum:
        raise SimulationConfigError(_join(path, "value"), entry["value"], f"liczba większa od {minimum:g}")
    return SourcedValue(value=value, source=_read_text(entry, "source", path))


def _build_materials(table: Mapping[str, object]) -> dict[str, Material]:
    """Buduje tabelę materiałów, klucz sekcji TOML staje się kluczem materiału."""
    return {key: _build_material(key, _require_table(table, key, "materials")) for key in table}


def _build_material(key: str, table: Mapping[str, object]) -> Material:
    """Buduje jeden materiał: stałe muszą być dodatnie, a temperatura graniczna powyżej zera bezwzględnego."""
    prefix = f"materials.{key}"
    _require_exact_keys(table, prefix, _MATERIAL_KEYS)
    return Material(
        key=key,
        name=_read_text(table, "name", prefix),
        limit_kind=_read_choice(table, "limit_kind", prefix, LimitKind),
        density=_read_sourced(table, "density_kg_m3", prefix, 0.0),
        specific_heat=_read_sourced(table, "specific_heat_j_kgk", prefix, 0.0),
        conductivity=_read_sourced(table, "conductivity_w_mk", prefix, 0.0),
        conductivity_through=_read_sourced(table, "conductivity_through_w_mk", prefix, 0.0),
        temperature_limit_c=_read_sourced(table, "temperature_limit_c", prefix, _ABSOLUTE_ZERO_C),
    )


def _build_scenarios(
    table: Mapping[str, object], materials: Mapping[str, Material]
) -> dict[ScenarioKind, ScenarioSettings]:
    """Buduje ustawienia startowe czterech scenariuszy, każdy musi wystąpić dokładnie raz."""
    _require_exact_keys(table, "scenarios", frozenset(kind.value for kind in ScenarioKind))
    scenarios: dict[ScenarioKind, ScenarioSettings] = {}
    for kind in ScenarioKind:
        section = _require_table(table, kind.value, "scenarios")
        if kind == ScenarioKind.ACADEMIC:
            scenarios[kind] = _build_academic(section)
        else:
            scenarios[kind] = _build_si_scenario(kind, section, materials)
    return scenarios


def _read_grid_nodes(table: Mapping[str, object], prefix: str, kind: ScenarioKind) -> int:
    """Zwraca liczbę węzłów na dłuższym boku: liczbę całkowitą od minimum scenariusza do domyślnego limitu siatki."""
    value = table["grid_nodes"]
    if isinstance(value, bool) or not isinstance(value, int):
        raise SimulationConfigError(_join(prefix, "grid_nodes"), value, "liczba całkowita")
    if not GRID_NODES_MIN[kind] <= value <= GRID_NODES_LIMIT_DEFAULT:
        raise SimulationConfigError(
            _join(prefix, "grid_nodes"),
            value,
            f"wartość w zakresie [{GRID_NODES_MIN[kind]}, {GRID_NODES_LIMIT_DEFAULT}]",
        )
    return value


def _build_academic(table: Mapping[str, object]) -> ScenarioSettings:
    """Buduje bezwymiarowy scenariusz akademicki: siatka, krok czasu i tempo."""
    prefix = "scenarios.academic"
    kind = ScenarioKind.ACADEMIC
    _require_exact_keys(table, prefix, _ACADEMIC_KEYS)
    return ScenarioSettings(
        kind=kind,
        grid_nodes=_read_grid_nodes(table, prefix, kind),
        time_step=_read_in_range(table, "time_step", prefix, TIME_STEP_RANGES[kind]),
        tempo=_read_in_range(table, "tempo", prefix, TEMPO_RANGES[kind]),
        plate=None,
        source=None,
    )


def _build_si_scenario(
    kind: ScenarioKind, table: Mapping[str, object], materials: Mapping[str, Material]
) -> ScenarioSettings:
    """Buduje scenariusz SI z płytką, a w elemencie z grzaniem także ze źródłem."""
    prefix = f"scenarios.{kind.value}"
    has_source = kind in _SOURCE_SCENARIOS
    _require_exact_keys(table, prefix, _PLATE_KEYS | _SOURCE_KEYS if has_source else _PLATE_KEYS)
    plate = _build_plate(table, prefix, materials)
    return ScenarioSettings(
        kind=kind,
        grid_nodes=_read_grid_nodes(table, prefix, kind),
        time_step=_read_in_range(table, "time_step_s", prefix, TIME_STEP_RANGES[kind], unit="s"),
        tempo=_read_in_range(table, "tempo_s", prefix, TEMPO_RANGES[kind], unit="s"),
        plate=plate,
        source=_build_source(table, prefix, plate) if has_source else None,
    )


def _build_plate(table: Mapping[str, object], prefix: str, materials: Mapping[str, Material]) -> PlateSettings:
    """Buduje płytkę, a współczynnik przejmowania ciepła sprawdza z granicą Biota dla jej materiału i grubości."""
    material_key = _read_text(table, "material", prefix)
    if material_key not in materials:
        raise SimulationConfigError(
            _join(prefix, "material"), material_key, f"materiał z sekcji materials: {', '.join(materials)}"
        )
    thickness = _read_in_range(table, "thickness_mm", prefix, THICKNESS_RANGE, _MM, "mm")
    heat_transfer_max = max_heat_transfer(materials[material_key], thickness)
    heat_transfer_bounds = SliderRange(HEAT_TRANSFER_RANGE.low, heat_transfer_max, HEAT_TRANSFER_RANGE.log_scale)
    return PlateSettings(
        material_key=material_key,
        width_m=_read_in_range(table, "plate_width_cm", prefix, PLATE_SIZE_RANGE, _CM, "cm"),
        height_m=_read_in_range(table, "plate_height_cm", prefix, PLATE_SIZE_RANGE, _CM, "cm"),
        thickness_m=thickness,
        initial_temperature_c=_read_in_range(
            table, "initial_temperature_c", prefix, INITIAL_TEMPERATURE_RANGE, unit="C"
        ),
        ambient_temperature_c=_read_in_range(
            table, "ambient_temperature_c", prefix, AMBIENT_TEMPERATURE_RANGE, unit="C"
        ),
        heat_transfer_w_m2k=_read_in_range(
            table, "heat_transfer_w_m2k", prefix, heat_transfer_bounds, unit="W/(m^2 K), góra z liczby Biota"
        ),
    )


def _build_source(table: Mapping[str, object], prefix: str, plate: PlateSettings) -> SourceSettings:
    """Buduje źródło elementu i sprawdza, że leży w całości na płytce."""
    source = SourceSettings(
        power_w=_read_in_range(table, "source_power_w", prefix, SOURCE_POWER_RANGE, unit="W"),
        profile=_read_choice(table, "source_profile", prefix, SourceProfile),
        size_m=_read_in_range(table, "source_size_cm", prefix, SOURCE_SIZE_RANGE, _CM, "cm"),
        center_x_m=_read_number(table, "source_center_x_cm", prefix) * _CM,
        center_y_m=_read_number(table, "source_center_y_cm", prefix) * _CM,
        cycle_on_s=_read_in_range(table, "cycle_on_s", prefix, CYCLE_RANGE, unit="s"),
        cycle_off_s=_read_in_range(table, "cycle_off_s", prefix, CYCLE_RANGE, unit="s"),
    )
    fitted = fit_source_to_plate(source, plate)
    for key, given, allowed in (
        ("source_size_cm", source.size_m, fitted.size_m),
        ("source_center_x_cm", source.center_x_m, fitted.center_x_m),
        ("source_center_y_cm", source.center_y_m, fitted.center_y_m),
    ):
        if given != allowed:
            raise SimulationConfigError(_join(prefix, key), table[key], "źródło musi leżeć w całości na płytce")
    return source


def _build_heater(table: Mapping[str, object]) -> HeaterSettings:
    """Buduje ustawienia startowe nagrzewnicy."""
    _require_exact_keys(table, "heater", _HEATER_KEYS)
    return HeaterSettings(
        power_w=_read_in_range(table, "power_w", "heater", HEATER_POWER_RANGE, unit="W"),
        radius_m=_read_in_range(table, "radius_mm", "heater", HEATER_RADIUS_RANGE, _MM, "mm"),
    )
