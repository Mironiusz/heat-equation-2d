"""Panel sterowania: suwaki liniowe i logarytmiczne oraz grupy kontrolek wszystkich opcji symulacji."""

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

from heat2d.model import PlateSettings, SourceSettings
from heat2d.physics import max_heat_transfer
from heat2d.settings import (
    AMBIENT_TEMPERATURE_RANGE,
    BALANCE_CURVE_LABELS,
    BALANCE_CURVES_AT_START,
    CYCLE_RANGE,
    GRID_NODES_FULL_LIMIT,
    GRID_NODES_LIMIT_DEFAULT,
    GRID_NODES_MIN,
    HEAT_TRANSFER_RANGE,
    HEATER_POWER_RANGE,
    HEATER_RADIUS_RANGE,
    HEATER_SCENARIOS,
    INITIAL_TEMPERATURE_RANGE,
    PLATE_SIZE_RANGE,
    SCENARIO_LABELS,
    SOURCE_POWER_RANGE,
    SOURCE_SIZE_RANGE,
    TEMPO_RANGES,
    THICKNESS_RANGE,
    TIME_STEP_RANGES,
    BalanceCurve,
    ColorScaleMode,
    ScenarioKind,
    SettingKey,
    SliderRange,
    SourceProfile,
)
from heat2d.simulation import SimulationSession

_SLIDER_STEPS = 1000
_CM = 100.0
_MM = 1000.0
_SOURCE_PROFILE_LABELS = {SourceProfile.CONSTANT: "stały", SourceProfile.CYCLE: "cykl włącz/wyłącz"}
_COLOR_MODE_LABELS = {ColorScaleMode.FIXED: "stała", ColorScaleMode.AUTO: "automatyczna"}


class PanelName(StrEnum):
    """Panel wizualizacji, którego widoczność da się przełączać."""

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


class _ValueSlider(QWidget):
    """Suwak wartości zmiennoprzecinkowej z etykietą wartości i jednostki.

    Wartość jest trzymana w jednostkach SI, a etykieta pokazuje ją przemnożoną przez `display_scale`.
    Podklasy ustalają tylko odwzorowanie pozycji suwaka na wartość.
    """

    value_changed = Signal(float)

    def __init__(self, unit: str, display_scale: float, decimals: int) -> None:
        """Tworzy suwak z etykietą wartości, bez zakresu, który ustawia `set_range`.

        `decimals` to liczba miejsc po przecinku w etykiecie, a ujemna wartość oznacza trzy cyfry znaczące.
        """
        super().__init__()
        self._unit = unit
        self._display_scale = display_scale
        self._decimals = decimals
        self._range = SliderRange(0.0, 1.0, False)
        self._value = 0.0
        self._slider = QSlider(Qt.Orientation.Horizontal)
        self._label = QLabel()
        self._label.setMinimumWidth(80)
        self._label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._slider, 1)
        layout.addWidget(self._label)
        self._slider.valueChanged.connect(self._on_position)

    def set_range(self, bounds: SliderRange) -> None:
        """Ustawia zakres suwaka i obcina do niego bieżącą wartość bez wysyłania sygnału."""
        self._range = bounds
        self._slider.setRange(0, self._position_count())
        self.set_value(self._value)

    def set_unit(self, unit: str) -> None:
        """Zmienia jednostkę w etykiecie wartości, np. przy przejściu do scenariusza bezwymiarowego."""
        self._unit = unit
        self._refresh_label()

    def set_value(self, value: float) -> None:
        """Ustawia wartość obciętą do zakresu i przesuwa suwak bez wysyłania sygnału."""
        self._value = min(max(value, self._range.low), self._range.high)
        self._slider.blockSignals(True)
        self._slider.setValue(self._to_position(self._value))
        self._slider.blockSignals(False)
        self._refresh_label()

    def value(self) -> float:
        """Zwraca bieżącą wartość w jednostkach SI."""
        return self._value

    def _position_count(self) -> int:
        """Zwraca liczbę pozycji suwaka dla bieżącego zakresu."""
        return _SLIDER_STEPS

    def _to_position(self, value: float) -> int:
        """Przelicza wartość na pozycję suwaka."""
        raise NotImplementedError

    def _to_value(self, position: int) -> float:
        """Przelicza pozycję suwaka na wartość."""
        raise NotImplementedError

    def _on_position(self, position: int) -> None:
        """Reaguje na ruch suwaka: zapamiętuje wartość, odświeża etykietę i wysyła `value_changed`."""
        self._value = self._to_value(position)
        self._refresh_label()
        self.value_changed.emit(self._value)

    def _refresh_label(self) -> None:
        """Pisze wartość z jednostką w etykiecie."""
        shown = self._value * self._display_scale
        text = f"{shown:.3g}" if self._decimals < 0 else f"{shown:.{self._decimals}f}"
        self._label.setText(f"{text} {self._unit}".strip())


class LinearSlider(_ValueSlider):
    """Suwak w skali liniowej, którego krok to najmniejsza wartość widoczna w etykiecie (np. 1 węzeł, 0.1 cm)."""

    def _position_count(self) -> int:
        """Jedna pozycja na każdą wartość z dokładnością etykiety, co najmniej jedna pozycja."""
        return max(1, round((self._range.high - self._range.low) * self._display_scale * 10**self._decimals))

    def _to_position(self, value: float) -> int:
        """Pozycja proporcjonalna do odległości od dolnej granicy, 0 przy zakresie zerowej szerokości."""
        span = self._range.high - self._range.low
        if span <= 0.0:
            return 0
        return round((value - self._range.low) / span * self._position_count())

    def _to_value(self, position: int) -> float:
        """Wartość liniowo między granicami zakresu."""
        return self._range.low + (self._range.high - self._range.low) * position / self._position_count()


class LogSlider(_ValueSlider):
    """Suwak w skali logarytmicznej: równe odcinki suwaka to równe ilorazy wartości."""

    def _to_position(self, value: float) -> int:
        """Pozycja proporcjonalna do logarytmu ilorazu wartości i dolnej granicy."""
        ratio = math.log(self._range.high / self._range.low)
        return round(math.log(value / self._range.low) / ratio * _SLIDER_STEPS)

    def _to_value(self, position: int) -> float:
        """Wartość jako dolna granica razy iloraz granic do potęgi ułamka pozycji."""
        return self._range.low * (self._range.high / self._range.low) ** (position / _SLIDER_STEPS)


class ControlPanel(QWidget):
    """Wszystkie kontrolki symulacji pogrupowane tematycznie.

    Panel nie zmienia sesji sam: każda zmiana idzie sygnałem do okna, które zbiera zmiany i stosuje je
    na początku następnej klatki, a potem woła `sync_to_session`, żeby panel pokazał stan sesji.
    """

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
        """Buduje grupy kontrolek, a materiały do wyboru bierze z tabeli konfiguracji (klucz -> nazwa)."""
        super().__init__()
        self._syncing = False
        self._sliders: dict[SettingKey, _ValueSlider] = {}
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
        """Pokazuje stan sesji: wartości, dynamiczne zakresy i wyszarzenie kontrolek bieżącego scenariusza."""
        self._syncing = True
        kind = session.scenario
        settings = session.settings
        self._scenario_combo.setCurrentIndex(self._scenario_combo.findData(str(kind)))
        self._full_limit_radio.setChecked(grid_limit_full)
        self._default_limit_radio.setChecked(not grid_limit_full)
        time_unit = "" if settings.plate is None else "s"
        self._sync_slider(SettingKey.GRID_NODES, self._grid_range(kind, grid_limit_full), settings.grid_nodes)
        self._sync_slider(SettingKey.TIME_STEP, TIME_STEP_RANGES[kind], settings.time_step, time_unit)
        self._sync_slider(SettingKey.TEMPO, TEMPO_RANGES[kind], settings.tempo, time_unit)
        if settings.plate is not None:
            self._sync_plate(session, settings.plate)
        if settings.plate is not None and settings.source is not None:
            self._sync_source(settings.plate, settings.source)
        self._sync_slider(SettingKey.HEATER_POWER, HEATER_POWER_RANGE, session.heater_settings.power_w)
        self._sync_slider(SettingKey.HEATER_RADIUS, HEATER_RADIUS_RANGE, session.heater_settings.radius_m)
        self._heater_check.setChecked(session.heater_mode)
        self._plate_group.setEnabled(settings.plate is not None)
        self._source_group.setEnabled(settings.source is not None)
        self._heater_group.setEnabled(kind in HEATER_SCENARIOS)
        self._balance_group.setEnabled(settings.plate is not None)
        self._syncing = False

    def set_grid_limit_full(self, full: bool) -> None:
        """Przestawia przełącznik limitu siatki tak, jakby zrobił to użytkownik (używane przez narzędzie pomiaru FPS)."""
        (self._full_limit_radio if full else self._default_limit_radio).setChecked(True)

    def set_playing(self, playing: bool) -> None:
        """Ustawia przycisk start/pauza tak, jakby kliknął go użytkownik."""
        self._play_button.setChecked(playing)

    def set_balance_curve_checked(self, curve: BalanceCurve, checked: bool) -> None:
        """Przestawia checkbox krzywej bilansu tak, jakby zrobił to użytkownik (używane przez narzędzie pomiaru FPS)."""
        self._balance_checks[curve].setChecked(checked)

    def _grid_range(self, kind: ScenarioKind, grid_limit_full: bool) -> SliderRange:
        """Zakres suwaka siatki: od minimum scenariusza do limitu 200 albo pełnego."""
        return SliderRange(
            GRID_NODES_MIN[kind], GRID_NODES_FULL_LIMIT if grid_limit_full else GRID_NODES_LIMIT_DEFAULT, False
        )

    def _sync_slider(self, key: SettingKey, bounds: SliderRange, value: float, unit: str | None = None) -> None:
        """Ustawia zakres, wartość i opcjonalnie jednostkę jednego suwaka."""
        slider = self._sliders[key]
        if unit is not None:
            slider.set_unit(unit)
        slider.set_range(bounds)
        slider.set_value(value)

    def _sync_plate(self, session: SimulationSession, plate: PlateSettings) -> None:
        """Pokazuje ustawienia płytki, z górą `h` z granicy Biota dla bieżącego materiału i grubości."""
        self._material_combo.setCurrentIndex(self._material_combo.findData(plate.material_key))
        self._sync_slider(SettingKey.PLATE_WIDTH, PLATE_SIZE_RANGE, plate.width_m)
        self._sync_slider(SettingKey.PLATE_HEIGHT, PLATE_SIZE_RANGE, plate.height_m)
        self._sync_slider(SettingKey.THICKNESS, THICKNESS_RANGE, plate.thickness_m)
        self._sync_slider(SettingKey.INITIAL_TEMPERATURE, INITIAL_TEMPERATURE_RANGE, plate.initial_temperature_c)
        self._sync_slider(SettingKey.AMBIENT_TEMPERATURE, AMBIENT_TEMPERATURE_RANGE, plate.ambient_temperature_c)
        material = session.materials[plate.material_key]
        heat_transfer_bounds = SliderRange(
            HEAT_TRANSFER_RANGE.low, max_heat_transfer(material, plate.thickness_m), False
        )
        self._sync_slider(SettingKey.HEAT_TRANSFER, heat_transfer_bounds, plate.heat_transfer_w_m2k)

    def _sync_source(self, plate: PlateSettings, source: SourceSettings) -> None:
        """Pokazuje ustawienia źródła z zakresem boku i środka ograniczonym do płytki."""
        self._profile_combo.setCurrentIndex(self._profile_combo.findData(str(source.profile)))
        self._sync_slider(SettingKey.SOURCE_POWER, SOURCE_POWER_RANGE, source.power_w)
        size_bounds = SliderRange(
            SOURCE_SIZE_RANGE.low, min(SOURCE_SIZE_RANGE.high, plate.width_m, plate.height_m), False
        )
        self._sync_slider(SettingKey.SOURCE_SIZE, size_bounds, source.size_m)
        half = source.size_m / 2
        self._sync_slider(SettingKey.SOURCE_CENTER_X, SliderRange(half, plate.width_m - half, False), source.center_x_m)
        self._sync_slider(
            SettingKey.SOURCE_CENTER_Y, SliderRange(half, plate.height_m - half, False), source.center_y_m
        )
        self._sync_slider(SettingKey.CYCLE_ON, CYCLE_RANGE, source.cycle_on_s)
        self._sync_slider(SettingKey.CYCLE_OFF, CYCLE_RANGE, source.cycle_off_s)

    def _add_slider(self, form: QFormLayout, title: str, key: SettingKey, slider: _ValueSlider) -> None:
        """Dodaje suwak do formularza i przekazuje jego zmiany jako `setting_changed`."""
        self._sliders[key] = slider
        form.addRow(title, slider)
        slider.value_changed.connect(lambda value, setting=key: self._emit_setting(setting, value))

    def _emit_setting(self, key: SettingKey, value: object) -> None:
        """Wysyła zmianę ustawienia, chyba że kontrolka zmieniła się przez synchronizację z sesją."""
        if not self._syncing:
            self.setting_changed.emit(key, value)

    def _build_combo(self, items: Iterable[tuple[str, str]]) -> QComboBox:
        """Tworzy listę rozwijaną z par (wartość, polski opis), wartość jako napis trafia do danych elementu."""
        combo = QComboBox()
        for data, label in items:
            combo.addItem(label, str(data))
        return combo

    def _connect_combo(self, combo: QComboBox, key: SettingKey) -> None:
        """Przekazuje wybór z listy jako zmianę ustawienia z wartością tekstową."""
        combo.currentIndexChanged.connect(lambda _index: self._emit_setting(key, str(combo.currentData())))

    def _build_scenario_group(self) -> QGroupBox:
        """Grupa wyboru scenariusza."""
        group = QGroupBox("Scenariusz")
        layout = QVBoxLayout(group)
        self._scenario_combo = self._build_combo(SCENARIO_LABELS.items())
        self._connect_combo(self._scenario_combo, SettingKey.SCENARIO)
        layout.addWidget(self._scenario_combo)
        return group

    def _build_playback_group(self) -> QGroupBox:
        """Grupa odtwarzania: start i pauza, reset, tempo animacji."""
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
        self._add_slider(form, "Tempo (czas na klatkę)", SettingKey.TEMPO, LogSlider("s", 1.0, -1))
        return group

    def _build_numerics_group(self) -> QGroupBox:
        """Grupa numeryki: siatka, przełącznik limitu siatki i krok czasu."""
        group = QGroupBox("Numeryka")
        form = QFormLayout(group)
        self._add_slider(form, "Siatka (węzły na dłuższym boku)", SettingKey.GRID_NODES, LinearSlider("", 1.0, 0))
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
        self._add_slider(form, "Krok czasu dt", SettingKey.TIME_STEP, LogSlider("s", 1.0, -1))
        return group

    def _build_plate_group(self, material_names: Mapping[str, str]) -> QGroupBox:
        """Grupa materiału i płytki: materiał, wymiary, grubość, temperatury i współczynnik przejmowania ciepła."""
        self._plate_group = QGroupBox("Materiał i płytka")
        form = QFormLayout(self._plate_group)
        self._material_combo = self._build_combo(material_names.items())
        self._connect_combo(self._material_combo, SettingKey.MATERIAL)
        form.addRow("Materiał", self._material_combo)
        self._add_slider(form, "Szerokość", SettingKey.PLATE_WIDTH, LinearSlider("cm", _CM, 1))
        self._add_slider(form, "Wysokość", SettingKey.PLATE_HEIGHT, LinearSlider("cm", _CM, 1))
        self._add_slider(form, "Grubość d", SettingKey.THICKNESS, LinearSlider("mm", _MM, 2))
        self._add_slider(form, "Temp. początkowa", SettingKey.INITIAL_TEMPERATURE, LinearSlider("C", 1.0, 0))
        self._add_slider(form, "Temp. otoczenia", SettingKey.AMBIENT_TEMPERATURE, LinearSlider("C", 1.0, 1))
        self._add_slider(form, "Przejmowanie ciepła h", SettingKey.HEAT_TRANSFER, LinearSlider("W/(m^2 K)", 1.0, 1))
        return self._plate_group

    def _build_source_group(self) -> QGroupBox:
        """Grupa źródła elementu: profil, moc, bok, środek i czasy cyklu."""
        self._source_group = QGroupBox("Źródło elementu")
        form = QFormLayout(self._source_group)
        self._profile_combo = self._build_combo(_SOURCE_PROFILE_LABELS.items())
        self._connect_combo(self._profile_combo, SettingKey.SOURCE_PROFILE)
        form.addRow("Profil mocy", self._profile_combo)
        self._add_slider(form, "Moc P", SettingKey.SOURCE_POWER, LogSlider("W", 1.0, -1))
        self._add_slider(form, "Bok źródła", SettingKey.SOURCE_SIZE, LinearSlider("cm", _CM, 1))
        self._add_slider(form, "Środek x", SettingKey.SOURCE_CENTER_X, LinearSlider("cm", _CM, 1))
        self._add_slider(form, "Środek y", SettingKey.SOURCE_CENTER_Y, LinearSlider("cm", _CM, 1))
        self._add_slider(form, "Czas włączenia", SettingKey.CYCLE_ON, LinearSlider("s", 1.0, 0))
        self._add_slider(form, "Czas wyłączenia", SettingKey.CYCLE_OFF, LinearSlider("s", 1.0, 0))
        return self._source_group

    def _build_heater_group(self) -> QGroupBox:
        """Grupa nagrzewnicy: przełącznik trybu, moc i promień."""
        self._heater_group = QGroupBox("Nagrzewnica")
        form = QFormLayout(self._heater_group)
        self._heater_check = QCheckBox("Tryb nagrzewnicy (lewy przycisk na mapie grzeje)")
        self._heater_check.toggled.connect(self._on_heater_toggled)
        form.addRow(self._heater_check)
        self._add_slider(form, "Moc nagrzewnicy", SettingKey.HEATER_POWER, LogSlider("W", 1.0, -1))
        self._add_slider(form, "Promień", SettingKey.HEATER_RADIUS, LinearSlider("mm", _MM, 1))
        return self._heater_group

    def _build_view_group(self) -> QGroupBox:
        """Grupa widoku: widoczność czterech paneli i tryb skali kolorów."""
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
        """Grupa krzywych bilansu mocy: siedem checkboxów w kolejności `BalanceCurve`, zaznaczone krzywe startowe.

        Stan checkboxów to ustawienie widoku, więc restart i zmiana scenariusza go nie zmieniają, a w scenariuszu
        akademickim grupa jest tylko wyszarzona.
        """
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
        """Grupa eksportu bieżącego widoku do PNG."""
        group = QGroupBox("Eksport")
        layout = QVBoxLayout(group)
        button = QPushButton("Zapisz widok do PNG (output/)")
        button.clicked.connect(self.export_requested.emit)
        layout.addWidget(button)
        return group

    def _on_play_toggled(self, playing: bool) -> None:
        """Zmienia napis przycisku i przekazuje stan odtwarzania."""
        self._play_button.setText("Pauza" if playing else "Start")
        self.play_toggled.emit(playing)

    def _on_grid_limit_toggled(self, full: bool) -> None:
        """Przekazuje zmianę limitu siatki, a przy powrocie na 200 przy gęstszej siatce wysyła siatkę 200."""
        if self._syncing:
            return
        shrink_grid = not full and self._sliders[SettingKey.GRID_NODES].value() > GRID_NODES_LIMIT_DEFAULT
        self.grid_limit_changed.emit(full)
        if shrink_grid:
            self.setting_changed.emit(SettingKey.GRID_NODES, float(GRID_NODES_LIMIT_DEFAULT))

    def _on_heater_toggled(self, enabled: bool) -> None:
        """Przekazuje ręczne przełączenie trybu nagrzewnicy."""
        if not self._syncing:
            self.heater_mode_changed.emit(enabled)
