# Releasing MaGraSpec

The specification, schemas, examples and corpus share one revision in [spec/manifest.json](spec/manifest.json). Use tags like `spec/v0.1.0-draft.1`. Wire identifiers and module versions are selected separately. During 0.x, incompatible released changes require a new minor version. Patches preserve interpretation. After 1.0, incompatible changes require a new major version. Number prereleases and never move a published tag.

The Python distribution, import and command are all `magraspec`. Its independent PEP 440 version lives in the package manifest. Use tags like `python/v0.1.0rc1`. Record the supported specification, profiles and modules in every release. Publish the matching specification first. During 0.x, document breaking Python API changes in a new minor version.

## Release checklist

1. Review scope, license coverage, changelogs, migration notes, package metadata and conformance results. Make a clean checkout of the reviewed main commit. Confirm no existing release or tag has the intended version.
2. Run the same checks as CI. Build the four deterministic specification ZIPs with `python tools/spec_release.py`. Verify SHA256SUMS and each embedded manifest. Only the full bundle includes background and normative documents. Component bundles retain the license map and refer to the matching specification revision. The conformance bundle includes examples needed by the manifest.
3. Build the Python wheel and source distribution from the same commit. Check installation of both in fresh environments, including schema access outside the checkout. Compare two builds byte for byte using the same platform, Python and pinned build backend.
4. Review the generated assets. Only after authorization create and push the annotated tag matching the exact component version on main. Push one tag at a time. Release workflows reject tag mismatches. Ordinary branch pushes and merges do not publish packages.
5. Verify GitHub downloads, checksums, release classification and applicable package index. Record the commit, supported profiles and checks. If publication is interrupted, inspect existing assets first. Never overwrite a published artifact. For corrections issue a new version.
