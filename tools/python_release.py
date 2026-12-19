"""Build twice, audit artifacts and exercise each in an isolated environment."""

import argparse
import hashlib
import os
import subprocess
import sys
import tarfile
import tomllib
import venv
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "implementations/python"
VERSION = tomllib.loads((PKG / "pyproject.toml").read_text(encoding="utf-8"))[
    "project"
]["version"]


def run(*cmd: object, cwd: Path = PKG) -> None:
    subprocess.run([str(x) for x in cmd], cwd=cwd, check=True)


def normalize_wheel(wheel: Path) -> None:
    """Use the same ZIP host convention for Hatch's POSIX modes on every OS."""
    normalized = wheel.with_suffix(".tmp")
    with ZipFile(wheel) as source, ZipFile(normalized, "w") as target:
        for entry in source.infolist():
            payload = source.read(entry)
            entry.create_system = 3
            target.writestr(entry, payload)
    normalized.replace(wheel)


def build(out: Path, isolated: bool) -> list[Path]:
    args = [] if isolated else ["--no-isolation"]
    run(sys.executable, "-m", "build", *args, "--outdir", out)
    normalize_wheel(out / f"magraspec-{VERSION}-py3-none-any.whl")
    return [
        out / f"magraspec-{VERSION}{suffix}"
        for suffix in ("-py3-none-any.whl", ".tar.gz")
    ]


def audit(files: list[Path]) -> None:
    wheel, source = files
    run(sys.executable, "-m", "twine", "check", "--strict", *files)
    resources = [ROOT / "spec/manifest.json", *list((ROOT / "schemas").glob("*.json"))]
    with ZipFile(wheel) as z, tarfile.open(source) as tar:
        prefix = f"magraspec-{VERSION}/"
        for p in resources:
            path = "magraspec/resources/" + p.name
            item = tar.extractfile(prefix + "src/" + path)
            assert item is not None and item.read() == z.read(path) == p.read_bytes(), (
                path
            )
        assert (
            z.read(f"magraspec-{VERSION}.dist-info/licenses/LICENSE")
            == (ROOT / "LICENSES/Apache-2.0.txt").read_bytes()
        )
        payload = {"magraspec/" + p.name for p in (PKG / "src/magraspec").glob("*.py")}
        payload.add("magraspec/py.typed")
        payload.update("magraspec/resources/" + p.name for p in resources)
        wheel_files = payload | {
            f"magraspec-{VERSION}.dist-info/{p}"
            for p in (
                "WHEEL",
                "METADATA",
                "entry_points.txt",
                "licenses/LICENSE",
                "RECORD",
            )
        }
        sdist_files = {prefix + "src/" + name for name in payload} | {
            prefix + name
            for name in (
                "CHANGELOG.md",
                "LICENSE",
                "README.md",
                "pyproject.toml",
                "hatch_build.py",
                "PKG-INFO",
            )
        }
        assert set(z.namelist()) == wheel_files, set(z.namelist()) ^ wheel_files
        assert set(tar.getnames()) == sdist_files, set(tar.getnames()) ^ sdist_files


def smoke(artifact: Path, directory: Path) -> None:
    venv.create(directory, with_pip=True)
    bin = directory / ("Scripts" if os.name == "nt" else "bin")
    py = bin / "python"
    run(py, "-m", "pip", "install", artifact, cwd=directory)
    run(py, "-m", "pip", "check", cwd=directory)
    run(bin / "magraspec", "--version", cwd=directory)
    run(
        bin / "magraspec",
        "validate",
        ROOT / "examples/advanced/cube.magraspec",
        "--profile",
        "Advanced",
        "--report",
        "json",
        cwd=directory,
    )
    run(
        py,
        "-I",
        "-m",
        "magraspec",
        "validate",
        ROOT / "examples/advanced/build.magraspec",
        "--report",
        "json",
        cwd=directory,
    )
    run(
        py,
        "-I",
        "-c",
        f"import magraspec as m; assert m.__version__=={VERSION!r}; assert m.loads(m.dumps(m.Graph())).graph==m.Graph()",
        cwd=directory,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag")
    parser.add_argument(
        "--no-isolation", action="store_true", help="build using the installed backend"
    )
    opts = parser.parse_args()
    if opts.tag and opts.tag != "python/v" + VERSION:
        raise SystemExit("unexpected Python tag")
    out = ROOT / "artifacts/python"
    out.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        first = build(root / "one", not opts.no_isolation)
        second = build(root / "two", not opts.no_isolation)
        audit(first)
        for a, b in zip(first, second, strict=True):
            if a.read_bytes() != b.read_bytes():
                raise ValueError(f"non-reproducible artifact {a.name}")
            smoke(a, root / a.name.replace(".", "_"))
        for p in first:
            (out / p.name).write_bytes(p.read_bytes())
            print(hashlib.sha256(p.read_bytes()).hexdigest(), p.name)
        if {p.name for p in out.iterdir()} != {p.name for p in first}:
            raise ValueError(
                f"unexpected artifacts in {out}, move older builds elsewhere"
            )


if __name__ == "__main__":
    main()
