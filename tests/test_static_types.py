import os
import subprocess
import sys
import pytest
import tum_esm_utils

PROJECT_DIR = tum_esm_utils.files.get_parent_dir_path(__file__, current_depth=2)


@pytest.mark.order(1)
def test_with_mypy() -> None:
    for path in ["run.py", "src/", "tests/"]:
        subprocess.run(
            [sys.executable, "-m", "mypy", "--no-incremental", "--cache-dir", os.devnull, path],
            cwd=PROJECT_DIR,
            check=True,
        )


@pytest.mark.order(1)
def test_with_pyright() -> None:
    subprocess.run(
        [sys.executable, "-m", "pyright"],
        cwd=PROJECT_DIR,
        env={**os.environ, "TUM_ESM_UTILS_EXPLICIT_IMPORTS": "1"},
        check=True,
    )
