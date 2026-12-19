import json
import subprocess
import sys
from pathlib import Path

import pytest

from magraspec.cli import main

ROOT = Path(__file__).resolve().parents[3]
EX = ROOT / "examples"


def test_stdio():
    def run(*args, data=b""):
        return subprocess.run(
            [sys.executable, "-m", "magraspec", *args], input=data, capture_output=True
        )

    assert b"0.1.0" in run("--version").stdout
    src = (EX / "advanced/build.magraspec").read_bytes()
    result = run("normalize", "-", data=src)
    assert result.returncode == 0
    report = run("validate", "-", "--report", "json", data=result.stdout)
    assert report.returncode == 0 and not report.stderr
    assert json.loads(report.stdout)["requirements"] == "satisfied"
    assert run("validate", "-", data=b"broken").returncode == 1


def test_commands(tmp_path, monkeypatch, capsys):
    def run(*args):
        monkeypatch.setattr(sys, "argv", ["magraspec", *map(str, args)])
        return main()

    doc = EX / "networks/mixed.magraspec"
    assert run("inspect", doc, "--report", "json") == 0
    assert json.loads(capsys.readouterr().out)["relations"]["physical"] == 2
    assert run("check", doc, "--property", "connected", "--relation", "physical") == 1
    assert run("check", doc, "--property", "regular", "--degree", 2) == 2
    assert (
        run("check", EX / "basic/triangle.magraspec", "--property", "regular", "--degree", 2) == 0
    )
    assert run("validate", doc, "--profile", "Core") == 3
    assert run("validate", doc, "--mode", "structural") == 0
    assert run("validate", doc, "--max-work", "0") == 3
    assert run("validate", tmp_path / "missing") == 2
    assert run("validate", ROOT / "conformance/valid/false-claim.magraspec") == 1
    with pytest.raises(SystemExit):
        run("check", doc, "--property", "planar")
    xml = tmp_path / "g.graphml"
    assert run("convert", doc, "--to", "graphml", "-o", xml) == 2
    assert not xml.exists()
    with pytest.warns(UserWarning):
        assert run("convert", doc, "--to", "graphml", "--allow-lossy", "-o", xml) == 0
    out = tmp_path / "round.magraspec"
    assert run("convert", xml, "--to", "magraspec", "-o", out) == 0
    assert run("validate", out) == 0
