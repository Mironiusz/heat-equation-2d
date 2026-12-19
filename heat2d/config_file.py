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
    NO_UNIT,
    SLIDERS,
    Range,
    ScenarioKind,
    Section,
    SettingKey,
    SourceProfile,
    Unit,
    slider_range,
)

_ABSOLUTE_ZERO_C = -273.15


def _slider_keys(*sections: Section) -> frozenset[str]:
    """Klucze TOML suwaków z podanych sekcji tabeli `SLIDERS`."""
    return frozenset(row.toml_key for row in SLIDERS.values() if row.section in sections)


_TOP_KEYS = frozenset({"materials", "scenarios", "heater"})
_HEATER_KEYS = _slider_keys("heater")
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
_PLATE_KEYS = _slider_keys("scenario", "plate") | {"material"}
_SOURCE_KEYS = _slider_keys("source") | {"source_profile"}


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
    data = _read_toml(path)
    _require_exact_keys(data, "", _TOP_KEYS)
    materials = _read_materials(_require_table(data, "materials", ""))
    scenarios = _read_scenarios(_require_table(data, "scenarios", ""), materials)
    heater = _read_heater(_require_table(data, "heater", ""))
    return SimulationConfig(materials=materials, scenarios=scenarios, heater=heater)


def _read_toml(path: Path) -> dict[str, object]:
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


def _read_number(table: Mapping[str, object], key: str, prefix: str) -> float:
    """Zwraca liczbę (`int` albo `float`, bez `bool`) spod klucza albo zgłasza błąd typu."""
    value = table[key]
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise SimulationConfigError(_join(prefix, key), value, "liczba")
    return float(value)


def _read_in_range(table: Mapping[str, object], key: str, prefix: str, bounds: Range, unit: Unit) -> float:
    """Zwraca liczbę przeliczoną na SI, sprawdzając, że leży w zakresie `bounds`, a błąd podaje go w jednostce pliku."""
    value = _read_number(table, key, prefix) * unit.to_si
    if not bounds.low <= value <= bounds.high:
        allowed = f"[{bounds.low / unit.to_si:g}, {bounds.high / unit.to_si:g}] {unit.name}".rstrip()
        raise SimulationConfigError(_join(prefix, key), table[key], f"wartość w zakresie {allowed}")
    return value


def _read_sliders(table: Mapping[str, object], prefix: str, section: Section, *skip: SettingKey) -> dict[str, float]:
    """Czyta wartości suwaków jednej sekcji oprócz `skip` i zwraca je pod nazwami pól rekordu."""
    return {
        row.field: _read_in_range(table, row.toml_key, prefix, Range(row.low, row.high), row.unit)
        for key, row in SLIDERS.items()
        if row.section == section and key not in skip
    }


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


def _read_materials(table: Mapping[str, object]) -> dict[str, Material]:
    """Czyta tabelę materiałów, klucz sekcji TOML staje się kluczem materiału."""
    return {key: _read_material(key, _require_table(table, key, "materials")) for key in table}


def _read_material(key: str, table: Mapping[str, object]) -> Material:
    """Czyta jeden materiał: stałe muszą być dodatnie, a temperatura graniczna powyżej zera bezwzględnego."""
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


def _read_scenarios(
    table: Mapping[str, object], materials: Mapping[str, Material]
) -> dict[ScenarioKind, ScenarioSettings]:
    """Czyta ustawienia startowe czterech scenariuszy, każdy musi wystąpić dokładnie raz."""
    _require_exact_keys(table, "scenarios", frozenset(kind.value for kind in ScenarioKind))
    scenarios: dict[ScenarioKind, ScenarioSettings] = {}
    for kind in ScenarioKind:
        section = _require_table(table, kind.value, "scenarios")
        if kind == ScenarioKind.ACADEMIC:
            scenarios[kind] = _read_academic(section)
        else:
            scenarios[kind] = _read_si_scenario(kind, section, materials)
    return scenarios


def _read_grid_nodes(table: Mapping[str, object], prefix: str, kind: ScenarioKind) -> int:
    """Zwraca liczbę węzłów na dłuższym boku, w pliku najwyżej do domyślnego limitu siatki."""
    value = table["grid_nodes"]
    if isinstance(value, bool) or not isinstance(value, int):
        raise SimulationConfigError(_join(prefix, "grid_nodes"), value, "liczba całkowita")
    return round(_read_in_range(table, "grid_nodes", prefix, slider_range(SettingKey.GRID_NODES, kind), NO_UNIT))


def _read_academic(table: Mapping[str, object]) -> ScenarioSettings:
    """Czyta bezwymiarowy scenariusz akademicki, jego klucze nie mają końcówki `_s`."""
    prefix = "scenarios.academic"
    kind = ScenarioKind.ACADEMIC
    _require_exact_keys(table, prefix, _ACADEMIC_KEYS)
    return ScenarioSettings(
        kind=kind,
        grid_nodes=_read_grid_nodes(table, prefix, kind),
        time_step=_read_in_range(table, "time_step", prefix, slider_range(SettingKey.TIME_STEP, kind), NO_UNIT),
        tempo=_read_in_range(table, "tempo", prefix, slider_range(SettingKey.TEMPO, kind), NO_UNIT),
        plate=None,
        source=None,
    )


def _read_si_scenario(
    kind: ScenarioKind, table: Mapping[str, object], materials: Mapping[str, Material]
) -> ScenarioSettings:
    """Czyta scenariusz SI z płytką, a w elemencie z grzaniem także ze źródłem."""
    prefix = f"scenarios.{kind.value}"
    has_source = kind == ScenarioKind.HEATED_ELEMENT
    _require_exact_keys(table, prefix, _PLATE_KEYS | _SOURCE_KEYS if has_source else _PLATE_KEYS)
    plate = _read_plate(table, prefix, materials)
    return ScenarioSettings(
        kind=kind,
        grid_nodes=_read_grid_nodes(table, prefix, kind),
        **_read_sliders(table, prefix, "scenario", SettingKey.GRID_NODES),
        plate=plate,
        source=_read_source(table, prefix, plate) if has_source else None,
    )


def _read_plate(table: Mapping[str, object], prefix: str, materials: Mapping[str, Material]) -> PlateSettings:
    """Czyta płytkę, a `h` sprawdza z granicą Biota dla jej materiału i grubości."""
    material_key = _read_text(table, "material", prefix)
    if material_key not in materials:
        raise SimulationConfigError(
            _join(prefix, "material"), material_key, f"materiał z sekcji materials: {', '.join(materials)}"
        )
    values = _read_sliders(table, prefix, "plate", SettingKey.HEAT_TRANSFER)
    row = SLIDERS[SettingKey.HEAT_TRANSFER]
    bounds = Range(row.low, max_heat_transfer(materials[material_key], values["thickness_m"]))
    unit = Unit(f"{row.unit.name}, góra z liczby Biota")
    heat_transfer = _read_in_range(table, row.toml_key, prefix, bounds, unit)
    return PlateSettings(material_key=material_key, heat_transfer_w_m2k=heat_transfer, **values)


def _read_source(table: Mapping[str, object], prefix: str, plate: PlateSettings) -> SourceSettings:
    """Czyta źródło elementu i sprawdza, że leży w całości na płytce."""
    center_x, center_y = SLIDERS[SettingKey.SOURCE_CENTER_X], SLIDERS[SettingKey.SOURCE_CENTER_Y]
    source = SourceSettings(
        profile=_read_choice(table, "source_profile", prefix, SourceProfile),
        center_x_m=_read_number(table, center_x.toml_key, prefix) * center_x.unit.to_si,
        center_y_m=_read_number(table, center_y.toml_key, prefix) * center_y.unit.to_si,
        **_read_sliders(table, prefix, "source", SettingKey.SOURCE_CENTER_X, SettingKey.SOURCE_CENTER_Y),
    )
    fitted = fit_source_to_plate(source, plate)
    for row in (SLIDERS[SettingKey.SOURCE_SIZE], center_x, center_y):
        if getattr(source, row.field) != getattr(fitted, row.field):
            raise SimulationConfigError(
                _join(prefix, row.toml_key), table[row.toml_key], "źródło musi leżeć w całości na płytce"
            )
    return source


def _read_heater(table: Mapping[str, object]) -> HeaterSettings:
    """Czyta ustawienia startowe nagrzewnicy."""
    _require_exact_keys(table, "heater", _HEATER_KEYS)
    return HeaterSettings(**_read_sliders(table, "heater", "heater"))
