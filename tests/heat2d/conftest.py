import pytest

from heat2d.config_file import load_config
from heat2d.model import SimulationConfig
from heat2d.settings import DEFAULT_CONFIG_PATH


@pytest.fixture
def simulation_config() -> SimulationConfig:
    return load_config(DEFAULT_CONFIG_PATH)


@pytest.fixture
def config_text() -> str:
    return DEFAULT_CONFIG_PATH.read_text(encoding="utf-8")
