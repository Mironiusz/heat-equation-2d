import math
from collections.abc import Iterable, Mapping
from enum import StrEnum

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QRadioButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from heat2d.settings import (
    BALANCE_CURVE_LABELS,
    BALANCE_CURVES_AT_START,
    GRID_NODES_FULL_LIMIT,
    GRID_NODES_LIMIT_DEFAULT,
    HEATER_SCENARIOS,
    SCENARIO_LABELS,
    SLIDERS,
    BalanceCurve,
    ColorScaleMode,
    Range,
    Section,
    SettingKey,
    Slider,
    SourceProfile,
)
from heat2d.simulation import SimulationSession

_LOG_POSITIONS = 1000
_SOURCE_PROFILE_LABELS = {SourceProfile.CONSTANT: "stały", SourceProfile.CYCLE: "cykl włącz/wyłącz"}
_COLOR_MODE_LABELS = {ColorScaleMode.FIXED: "stała", ColorScaleMode.AUTO: "automatyczna"}


class PanelName(StrEnum):
    MAP = "map"
    SURFACE = "surface"
    PLOT = "plot"
    BALANCE = "balance"


_PANEL_LABELS = {
    PanelName.MAP: "Mapa ciepła",
    PanelName.SURFACE: "Powierzchnia 3D",
    PanelName.PLOT: "Wykres w czasie",
    PanelName.BALANCE: "Bilans mocy",
}


class ValueSlider(QWidget):
    """Wartość jest w SI, a etykieta w jednostce z wiersza tabeli."""

    value_changed = Signal(float)

    def __init__(self, row: Slider) -> None:
        """Zakres i wartość ustawia dopiero `show_value`."""
        super().__init__()
        self._row = row
        self._range = Range(row.low, row.high)
        self._unit_name = row.unit.name
        self._value = row.low
        self._slider = QSlider(Qt.Orientation.Horizontal)
        self._label = QLabel()
        self._label.setMinimumWidth(80)
        self._label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._slider, 1)
        layout.addWidget(self._label)
        self._slider.valueChanged.connect(self._on_position)

    def show_value(self, value: float, bounds: Range, unit_name: str) -> None:
        """Nie wysyła `value_changed`, bo pokazuje stan sesji, a nie ruch użytkownika."""
        self._range = bounds
        self._unit_name = unit_name
        self._value = bounds.clip(value)
        self._slider.blockSignals(True)
        self._slider.setRange(0, self._position_count())
        self._slider.setValue(self._to_position(self._value))
        self._slider.blockSignals(False)
        self._refresh_label()

    def value(self) -> float:
        return self._value

    def _position_count(self) -> int:
        """Krok suwaka liniowego to najmniejsza zmiana widoczna w etykiecie, np. 1 węzeł albo 0.1 cm."""
        if self._row.decimals is None:
            return _LOG_POSITIONS
        span = (self._range.high - self._range.low) / self._row.unit.to_si
        return max(1, round(span * 10**self._row.decimals))

    def _to_position(self, value: float) -> int:
        low, high = self._range.low, self._range.high
        if high <= low:
            return 0
        if self._row.decimals is None:
            return round(math.log(value / low) / math.log(high / low) * _LOG_POSITIONS)
        return round((value - low) / (high - low) * self._position_count())

    def _to_value(self, position: int) -> float:
        low, high = self._range.low, self._range.high
        if self._row.decimals is None:
            return low * (high / low) ** (position / _LOG_POSITIONS)
        return low + (high - low) * position / self._position_count()

    def _on_position(self, position: int) -> None:
        self._value = self._to_value(position)
        self._refresh_label()
        self.value_changed.emit(self._value)

    def _refresh_label(self) -> None:
        shown = self._value / self._row.unit.to_si
        text = f"{shown:.3g}" if self._row.decimals is None else f"{shown:.{self._row.decimals}f}"
        self._label.setText(f"{text} {self._unit_name}".strip())


class ControlPanel(QWidget):
    """Panel nie zmienia sesji sam. Wysyła sygnały do okna, a okno po zmianie woła `sync_to_session`."""

    setting_changed = Signal(object, object)
    play_toggled = Signal(bool)
    reset_requested = Signal()
    export_requested = Signal()
    panel_visibility_changed = Signal(str, bool)
    color_mode_changed = Signal(object)
    grid_limit_changed = Signal(bool)
    heater_mode_changed = Signal(bool)
    balance_curve_toggled = Signal(object, bool)

    def __init__(self, material_names: Mapping[str, str]) -> None:
        super().__init__()
        self._syncing = False
        self._sliders: dict[SettingKey, ValueSlider] = {}
        self._balance_checks: dict[BalanceCurve, QCheckBox] = {}
        layout = QVBoxLayout(self)
        layout.addWidget(self._build_scenario_group())
        layout.addWidget(self._build_playback_group())
        layout.addWidget(self._build_numerics_group())
        layout.addWidget(self._build_plate_group(material_names))
        layout.addWidget(self._build_source_group())
        layout.addWidget(self._build_heater_group())
        layout.addWidget(self._build_view_group())
        layout.addWidget(self._build_balance_group())
        layout.addWidget(self._build_export_group())
        layout.addStretch(1)

    def sync_to_session(self, session: SimulationSession, grid_limit_full: bool) -> None:
        self._syncing = True
        kind = session.scenario
        settings = session.settings
        self._scenario_combo.setCurrentIndex(self._scenario_combo.findData(str(kind)))
        self._full_limit_radio.setChecked(grid_limit_full)
        self._default_limit_radio.setChecked(not grid_limit_full)
        for key, slider in self._sliders.items():
            value = session.slider_value(key)
            if value is not None:
                dimensionless = settings.plate is None and SLIDERS[key].section == "scenario"
                unit_name = "" if dimensionless else SLIDERS[key].unit.name
                slider.show_value(value, session.slider_range(key, grid_limit_full), unit_name)
        if settings.plate is not None:
            self._material_combo.setCurrentIndex(self._material_combo.findData(settings.plate.material_key))
        if settings.source is not None:
            self._profile_combo.setCurrentIndex(self._profile_combo.findData(str(settings.source.profile)))
        self._heater_check.setChecked(session.heater_mode)
        self._plate_group.setEnabled(settings.plate is not None)
        self._source_group.setEnabled(settings.source is not None)
        self._heater_group.setEnabled(kind in HEATER_SCENARIOS)
        self._balance_group.setEnabled(settings.plate is not None)
        self._syncing = False

    # trzy metody dla pomiaru FPS i filmów, działają jak kliknięcie użytkownika
    def set_grid_limit_full(self, full: bool) -> None:
        (self._full_limit_radio if full else self._default_limit_radio).setChecked(True)

    def set_playing(self, playing: bool) -> None:
        self._play_button.setChecked(playing)

    def set_balance_curve_checked(self, curve: BalanceCurve, checked: bool) -> None:
        self._balance_checks[curve].setChecked(checked)

    def _add_slider(self, form: QFormLayout, key: SettingKey) -> None:
        slider = ValueSlider(SLIDERS[key])
        self._sliders[key] = slider
        form.addRow(SLIDERS[key].label, slider)
        slider.value_changed.connect(lambda value: self._emit_setting(key, value))

    def _add_section(self, form: QFormLayout, section: Section) -> None:
        for key, row in SLIDERS.items():
            if row.section == section:
                self._add_slider(form, key)

    def _emit_setting(self, key: SettingKey, value: object) -> None:
        """Pomija zmiany, które przyszły z `sync_to_session`, a nie od użytkownika."""
        if not self._syncing:
            self.setting_changed.emit(key, value)

    def _build_combo(self, items: Iterable[tuple[str, str]]) -> QComboBox:
        combo = QComboBox()
        for data, label in items:
            combo.addItem(label, str(data))
        return combo

    def _connect_combo(self, combo: QComboBox, key: SettingKey) -> None:
        combo.currentIndexChanged.connect(lambda _index: self._emit_setting(key, str(combo.currentData())))

    def _build_scenario_group(self) -> QGroupBox:
        group = QGroupBox("Scenariusz")
        layout = QVBoxLayout(group)
        self._scenario_combo = self._build_combo(SCENARIO_LABELS.items())
        self._connect_combo(self._scenario_combo, SettingKey.SCENARIO)
        layout.addWidget(self._scenario_combo)
        return group

    def _build_playback_group(self) -> QGroupBox:
        group = QGroupBox("Odtwarzanie")
        form = QFormLayout(group)
        buttons = QHBoxLayout()
        self._play_button = QPushButton("Start")
        self._play_button.setCheckable(True)
        self._play_button.toggled.connect(self._on_play_toggled)
        reset_button = QPushButton("Reset")
        reset_button.clicked.connect(self.reset_requested.emit)
        buttons.addWidget(self._play_button)
        buttons.addWidget(reset_button)
        form.addRow(buttons)
        self._add_slider(form, SettingKey.TEMPO)
        return group

    def _build_numerics_group(self) -> QGroupBox:
        group = QGroupBox("Numeryka")
        form = QFormLayout(group)
        self._add_slider(form, SettingKey.GRID_NODES)
        limit = QHBoxLayout()
        self._default_limit_radio = QRadioButton(f"{GRID_NODES_LIMIT_DEFAULT} x {GRID_NODES_LIMIT_DEFAULT}")
        self._full_limit_radio = QRadioButton(f"pełny ({GRID_NODES_FULL_LIMIT})")
        self._limit_buttons = QButtonGroup(group)
        self._limit_buttons.addButton(self._default_limit_radio)
        self._limit_buttons.addButton(self._full_limit_radio)
        self._default_limit_radio.setChecked(True)
        self._full_limit_radio.toggled.connect(self._on_grid_limit_toggled)
        limit.addWidget(self._default_limit_radio)
        limit.addWidget(self._full_limit_radio)
        form.addRow("Limit siatki", limit)
        self._add_slider(form, SettingKey.TIME_STEP)
        return group

    def _build_plate_group(self, material_names: Mapping[str, str]) -> QGroupBox:
        self._plate_group = QGroupBox("Materiał i płytka")
        form = QFormLayout(self._plate_group)
        self._material_combo = self._build_combo(material_names.items())
        self._connect_combo(self._material_combo, SettingKey.MATERIAL)
        form.addRow("Materiał", self._material_combo)
        self._add_section(form, "plate")
        return self._plate_group

    def _build_source_group(self) -> QGroupBox:
        self._source_group = QGroupBox("Źródło elementu")
        form = QFormLayout(self._source_group)
        self._profile_combo = self._build_combo(_SOURCE_PROFILE_LABELS.items())
        self._connect_combo(self._profile_combo, SettingKey.SOURCE_PROFILE)
        form.addRow("Profil mocy", self._profile_combo)
        self._add_section(form, "source")
        return self._source_group

    def _build_heater_group(self) -> QGroupBox:
        self._heater_group = QGroupBox("Nagrzewnica")
        form = QFormLayout(self._heater_group)
        self._heater_check = QCheckBox("Tryb nagrzewnicy (lewy przycisk na mapie grzeje)")
        self._heater_check.toggled.connect(self._on_heater_toggled)
        form.addRow(self._heater_check)
        self._add_section(form, "heater")
        return self._heater_group

    def _build_view_group(self) -> QGroupBox:
        group = QGroupBox("Widok")
        form = QFormLayout(group)
        for name, label in _PANEL_LABELS.items():
            check = QCheckBox(label)
            check.setChecked(True)
            check.toggled.connect(lambda visible, panel=name: self.panel_visibility_changed.emit(panel.value, visible))
            form.addRow(check)
        color_combo = self._build_combo(_COLOR_MODE_LABELS.items())
        color_combo.currentIndexChanged.connect(
            lambda _index: self.color_mode_changed.emit(ColorScaleMode(str(color_combo.currentData())))
        )
        form.addRow("Skala kolorów", color_combo)
        return group

    def _build_balance_group(self) -> QGroupBox:
        self._balance_group = QGroupBox("Krzywe bilansu")
        form = QFormLayout(self._balance_group)
        for curve in BalanceCurve:
            check = QCheckBox(BALANCE_CURVE_LABELS[curve])
            check.setChecked(curve in BALANCE_CURVES_AT_START)
            check.toggled.connect(lambda checked, toggled=curve: self.balance_curve_toggled.emit(toggled, checked))
            self._balance_checks[curve] = check
            form.addRow(check)
        return self._balance_group

    def _build_export_group(self) -> QGroupBox:
        group = QGroupBox("Eksport")
        layout = QVBoxLayout(group)
        button = QPushButton("Zapisz widok do PNG (output/)")
        button.clicked.connect(self.export_requested.emit)
        layout.addWidget(button)
        return group

    def _on_play_toggled(self, playing: bool) -> None:
        self._play_button.setText("Pauza" if playing else "Start")
        self.play_toggled.emit(playing)

    def _on_grid_limit_toggled(self, full: bool) -> None:
        if self._syncing:
            return
        # sprawdzone przed sygnałem, bo okno od razu obcina suwak do nowego zakresu
        shrink_grid = not full and self._sliders[SettingKey.GRID_NODES].value() > GRID_NODES_LIMIT_DEFAULT
        self.grid_limit_changed.emit(full)
        if shrink_grid:
            self.setting_changed.emit(SettingKey.GRID_NODES, float(GRID_NODES_LIMIT_DEFAULT))

    def _on_heater_toggled(self, enabled: bool) -> None:
        if not self._syncing:
            self.heater_mode_changed.emit(enabled)
