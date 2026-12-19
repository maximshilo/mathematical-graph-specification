"""Embed authoritative resources in both direct wheels and standalone sdists."""

from pathlib import Path

from hatchling.builders.hooks.plugin.interface import BuildHookInterface


class Resources(BuildHookInterface):
    def initialize(self, version, build_data):
        # Hatch adds parent VCS configuration to sdists by default.
        for source, destination in list(build_data["force_include"].items()):
            if destination in (".gitignore", ".hgignore"):
                del build_data["force_include"][source]
        root = Path(self.root)
        prefix = Path("src/magraspec/resources")
        for resource in [
            "spec/manifest.json",
            "schemas/magraspec-0.1.schema.json",
            "schemas/advanced-0.1.schema.json",
            "schemas/report-0.1.schema.json",
        ]:
            local = root / prefix / Path(resource).name
            if local.exists():
                continue
            source = root.parent.parent / resource
            if not source.exists():
                raise FileNotFoundError(source)
            dest = prefix / Path(resource).name
            if self.target_name == "wheel":
                dest = dest.relative_to("src")
            build_data["force_include"][str(source)] = dest.as_posix()
