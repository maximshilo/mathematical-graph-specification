"""Build component archives from the Git index, without requiring the SDK."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
GROUPS = {
    "spec": (
        "spec/",
        "docs/",
        "schemas/",
        "examples/",
        "conformance/",
        "proposals/",
        "README.md",
        "CONTRIBUTING.md",
        "SECURITY.md",
        "CHANGELOG.md",
        "ROADMAP.md",
        "RELEASING.md",
    ),
    "schemas": ("schemas/",),
    "examples": ("examples/",),
    "conformance": ("conformance/", "examples/", "schemas/"),
}


def build(out: Path, tag: str | None = None) -> None:
    index = (
        subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
        .decode()
        .split("\0")
    )
    files = {
        path: (ROOT / path).read_bytes()
        for path in sorted(index)
        if path
        and (path == "LICENSE" or path.startswith(("LICENSES/", *GROUPS["spec"])))
    }
    meta = json.loads(files["spec/manifest.json"])
    version = meta["revision"]
    if tag and tag != "spec/v" + version:
        raise ValueError("tag differs from the specification manifest")
    for path in ("spec/README.md", "spec/versioning.md", "CHANGELOG.md"):
        if version.encode() not in files[path]:
            raise ValueError(f"revision missing from {path}")
    out.mkdir(exist_ok=True, parents=True)
    sums = []
    for group, prefixes in GROUPS.items():
        selected = {
            p: b
            for p, b in files.items()
            if p.startswith(prefixes) or p == "LICENSE" or p.startswith("LICENSES/")
        }
        manifest = dict(
            meta,
            component=group,
            sha256={p: sha256(b).hexdigest() for p, b in selected.items()},
        )
        selected["manifest.json"] = (
            json.dumps(manifest, indent=2, sort_keys=True) + "\n"
        ).encode()
        target = out / f"magraspec-{group}-{version}.zip"
        with ZipFile(target, "w") as bundle:
            for path, data in sorted(selected.items()):
                info = ZipInfo(path)
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                bundle.writestr(info, data)
        sums.append(f"{sha256(target.read_bytes()).hexdigest()}  {target.name}\n")
    (out / "SHA256SUMS").write_bytes("".join(sums).encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "artifacts" / "spec")
    parser.add_argument("--tag")
    args = parser.parse_args()
    build(args.out, args.tag)
