# Releasing MaGraSpec

The specification, schemas, examples and corpus share one revision in [spec/manifest.json](spec/manifest.json). Use tags like `spec/v0.1.0-draft.2`. Wire identifiers and module versions are selected separately. During 0.x, incompatible released changes require a new minor version. Patches preserve interpretation. After 1.0, incompatible changes require a new major version. Number prereleases and never move a published tag.

The Python distribution, import and command are all `magraspec`. Its independent PEP 440 version lives in the package manifest. Use tags like `python/v0.1.0rc2`. Record the supported specification, profiles and modules in every release. Publish the matching specification first. During 0.x, document breaking Python API changes in a new minor version.

## Release checklist

1. Review scope, license coverage, changelogs, migration notes, package metadata and conformance results. Make a clean checkout of the reviewed main commit. Confirm no existing release or tag has the intended version.
2. Run the same checks as CI. Build the four deterministic specification ZIPs with `python tools/spec_release.py`. Verify SHA256SUMS and each embedded manifest. Only the full bundle includes background and normative documents. Component bundles retain the license map and refer to the matching specification revision. The conformance bundle includes examples needed by the manifest.
3. Build the Python wheel and source distribution from the same commit. Check installation of both in fresh environments, including schema access outside the checkout. Compare two builds byte for byte using the same platform, Python and pinned build backend.
4. Review the generated assets. Only after authorization create and push the annotated tag matching the exact component version on main. Push one tag at a time. Release workflows reject tag mismatches. Ordinary branch pushes and merges do not publish packages.
5. Verify GitHub downloads, checksums, release classification and applicable package index. Record the commit, supported profiles and checks. If publication is interrupted, inspect existing assets first. Never overwrite a published artifact. For corrections issue a new version.

## Local preflight

Use Python 3.12 in a fresh environment at the root of a clean checkout. Run the development checks in the Python guide before the following commands.

```sh
python -m pip install "./implementations/python[all,dev]"
python tools/check_spec.py
python tools/spec_release.py --tag spec/v0.1.0-draft.2
python tools/python_release.py --tag python/v0.1.0rc2
```

These commands do not publish. The specification builder selects public files from Git's tracked paths using working-tree bytes. Its ZIP entries have fixed timestamps, modes and order. The Python builder runs twice with a pinned backend, normalizes the wheel's ZIP host identifiers, verifies package metadata, license and resource bytes, and tests both artifacts outside the checkout. Compare the outputs in `artifacts/spec/` and `artifacts/python/` with the matching CI jobs. CI artifacts are previews tied to a commit. Tag workflows rebuild and verify the tagged revision.

## One-time publisher setup

Before pushing release tags, protect the `spec/v*` and `python/v*` namespaces against unauthorized creation or rewriting. Set up GitHub environments named `specification-release`, `testpypi` and `pypi` with approval and matching deployment tag restrictions. Environment names alone do not enforce review.

For each Python index, configure its own [Trusted Publisher](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/) for the project `magraspec`, GitHub owner `maximshilo`, repository `mathematical-graph-specification`, workflow `release-python.yml` and the corresponding environment. Use a pending publisher for the first upload. Confirm the distribution name and ownership before release. No persistent index token is required. Update these bindings if repository ownership changes.

| Tag example | Destination after approval |
| --- | --- |
| `spec/v0.1.0-draft.2` | GitHub specification prerelease with four archives and checksums |
| `python/v0.1.0b1` | TestPyPI and a GitHub prerelease, also used for alpha and development versions |
| `python/v0.1.0rc2` | Production PyPI and a GitHub prerelease with the wheel and source distribution |
| `python/v0.1.0` | Production PyPI and GitHub after a separate final version change |

The Python workflow accepts final versions and numbered a, b, rc and .dev suffixes. The package job checks the tag against the metadata before publication. The publishing job can request an identity token but cannot write repository contents. A separate job attaches the same files to the GitHub release. If the index upload succeeds and the GitHub step fails, rerun only the failed job. When testing an untrusted preview index, install runtime dependencies from the normal trusted index first and use `--no-deps` for the pinned preview.
