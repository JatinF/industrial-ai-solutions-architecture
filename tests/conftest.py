from pathlib import Path

import pytest
from services.catalog import repo_root


@pytest.fixture()
def root() -> Path:
    return repo_root()
