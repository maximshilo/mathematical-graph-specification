import json
from importlib.resources import files

import magraspec


def test_package():
    data = files(magraspec) / "resources"
    spec = json.loads((data / "manifest.json").read_bytes())
    assert spec["wire"] == "0.1"
    for k in ["schema", "reportSchema"]:
        assert (data / spec[k].split("/")[-1]).is_file()


def test_sdk_guide(tmp_path, monkeypatch):
    import re
    from pathlib import Path

    guide = (Path(__file__).resolve().parents[1] / "README.md").read_text(encoding="utf8")
    monkeypatch.chdir(tmp_path)
    scope = {}
    blocks = re.findall(r"```python\n(.*?)```", guide, re.DOTALL)
    assert len(blocks) >= 4
    for code in blocks:
        exec(compile(code, "README.md", "exec"), scope)
