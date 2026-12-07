import os
import subprocess
import sys


def test_cli_launches() -> None:
    script = os.path.join(os.path.dirname(__file__), "..", "run.py")
    result = subprocess.run(
        [sys.executable, script],
        input="n\n",
        capture_output=True,
        text=True,
        timeout=4,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "Welcome to the pyra-setup-tool!" in result.stdout
    assert "Aborting" in result.stdout
