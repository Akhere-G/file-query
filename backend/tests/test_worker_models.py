import subprocess
import sys
from pathlib import Path

import pytest

BACKEND_DIR = Path(__file__).resolve().parent.parent

CONFIGURE_MAPPERS = """
import importlib
import sys
from sqlalchemy.orm import configure_mappers
importlib.import_module(sys.argv[1])
configure_mappers()
"""


@pytest.mark.parametrize(
    "entry_point", ["src.file_embedding_worker", "src.file_embedding_worker_local"]
)
def test_worker_entry_point_can_map_every_model_on_its_own(entry_point):
    result = subprocess.run(
        [sys.executable, "-c", CONFIGURE_MAPPERS, entry_point],
        cwd=BACKEND_DIR,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
