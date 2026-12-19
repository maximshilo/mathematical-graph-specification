"""Check public documents and corpus shapes independently of the SDK."""

import json
import re
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from jsonschema import Draft202012Validator
from spec_release import GROUPS, ROOT, build


def read(p):
    return json.loads(p.read_bytes(), parse_float=Decimal)


def check():
    meta = read(ROOT / "spec/manifest.json")
    schema = read(ROOT / meta["schema"])
    report = read(ROOT / meta["reportSchema"])
    overlay = read(ROOT / meta["advancedSchema"])
    assert set(overlay["properties"]["modules"]["properties"]) == set(
        meta["advancedModules"]
    )
    extra = Draft202012Validator(overlay)
    for s in (schema, report, overlay):
        Draft202012Validator.check_schema(s)
    validator = Draft202012Validator(schema)
    assert schema["properties"]["magraspec"]["const"] == meta["wire"]
    assert set(schema["properties"]["modules"]["properties"]) == set(meta["modules"])
    corpus = ROOT / "conformance"
    cases = read(corpus / "manifest.json")["cases"]
    reports = read(corpus / "expected/reports.json")
    assert len(cases) == len(reports) and {c["id"] for c in cases} == set(reports)
    inputs = set()
    for c in cases:
        p = (corpus / c["input"]).resolve()
        assert p.is_relative_to(ROOT) and p.is_file()
        inputs.add(p)
        Draft202012Validator(report).validate(reports[c["id"]])
        if c["shape"] != "skip":
            data = read(p)
            ok = validator.is_valid(data) and (
                c["profile"] != "Advanced" or extra.is_valid(data)
            )
            assert c["shape"] == ("pass" if ok else "fail"), c
    assert inputs == {
        p for d in (corpus, ROOT / "examples") for p in d.rglob("*.magraspec")
    }
    for p in (ROOT / "examples").rglob("*.magraspec"):
        validator.validate(read(p))
    with TemporaryDirectory() as temp:
        out = Path(temp)
        build(out)
        first = (out / "SHA256SUMS").read_bytes()
        build(out)
        assert first == (out / "SHA256SUMS").read_bytes()
        assert len(first.splitlines()) == len(GROUPS)
        for line in first.decode().splitlines():
            digest, name = line.split()
            assert digest == sha256((out / name).read_bytes()).hexdigest()
            with ZipFile(out / name) as z:
                manifest = json.loads(z.read("manifest.json"))
                assert manifest["revision"] == meta["revision"]
                assert set(z.namelist()) == {"manifest.json", *manifest["sha256"]}
                for filename, h in manifest["sha256"].items():
                    data = z.read(filename)
                    assert sha256(data).hexdigest() == h
                    if filename.endswith(".md"):
                        for target in re.findall(r"\]\(([^)]+)\)", data.decode()):
                            if "://" not in target:
                                path = (ROOT / filename).parent / target.split("#")[0]
                                assert path.exists(), (filename, target)
                        for block in re.findall(
                            r"```json\n(.*?)```", data.decode(), re.DOTALL
                        ):
                            json.loads(block)
    print(f"Checked {len(cases)} cases, schemas, links and {len(GROUPS)} archives")


if __name__ == "__main__":
    check()
