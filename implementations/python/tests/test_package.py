import json
from importlib.resources import files

import magraspec


def test_package():
    data = files(magraspec) / "resources"
    spec = json.loads((data / "manifest.json").read_bytes())
    assert spec["wire"] == "0.1"
    for k in ["schema", "reportSchema"]:
        assert (data / spec[k].split("/")[-1]).is_file()
