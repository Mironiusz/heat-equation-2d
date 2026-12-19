"""Fixture'y testów modułu heat2d: prawdziwa konfiguracja i jej tekst do psucia w testach błędów."""

import pytest

from heat2d.config_file import fetch_simulation_config
from heat2d.model import SimulationConfig
from heat2d.settings import DEFAULT_CONFIG_PATH


@pytest.fixture
def simulation_config() -> SimulationConfig:
    """Konfiguracja wczytana z prawdziwego `config/simulation.toml`."""
    return fetch_simulation_config(DEFAULT_CONFIG_PATH)


@pytest.fixture
def config_text() -> str:
    """Tekst prawdziwego pliku konfiguracyjnego, który test modyfikuje i zapisuje do `tmp_path`."""
    return DEFAULT_CONFIG_PATH.read_text(encoding="utf-8")
