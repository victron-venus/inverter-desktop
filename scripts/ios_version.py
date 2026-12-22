"""Propagate the release version into iOS and verify the packaged artifact."""

import argparse
import json
from pathlib import Path
import plistlib
import re
import zipfile

VERSION_KEYS = ("CFBundleShortVersionString", "CFBundleVersion")


def validate_version(version, config):
    """Reject malformed or inconsistent versions before changing build inputs."""
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(f"Unsupported iOS version: {version}")
    if json.loads(config.read_text(encoding="utf-8"))["version"] != version:
        raise ValueError("iOS version does not match tauri.conf.json")


def sync_plist(path, version, build_version=None, release_version=None):
    """Update only version fields, preserving application identity and settings."""
    with path.open("rb") as source:
        info = plistlib.load(source)
    info["CFBundleShortVersionString"] = version
    info["CFBundleVersion"] = build_version or version
    if release_version is not None:
        info["InverterReleaseVersion"] = release_version
    with path.open("wb") as destination:
        plistlib.dump(info, destination, sort_keys=False)


def verify_ipa(path, version, build_version=None, release_version=None):
    """Require the actual packaged app to declare the requested release version."""
    with zipfile.ZipFile(path) as archive:
        manifests = [
            name
            for name in archive.namelist()
            if name.startswith("Payload/")
            and name.count("/") == 2
            and name.endswith(".app/Info.plist")
        ]
        if len(manifests) != 1:
            raise ValueError("Expected exactly one application Info.plist in IPA")
        info = plistlib.loads(archive.read(manifests[0]))
        expected = {
            "CFBundleShortVersionString": version,
            "CFBundleVersion": build_version or version,
        }
        if release_version is not None:
            expected["InverterReleaseVersion"] = release_version
        for key, value in expected.items():
            if info.get(key) != value:
                raise ValueError(f"Packaged {key}={info.get(key)!r}; expected {value}")


def read_plan(path, root=None):
    """Read a release plan only where the workflow that passes the path runs."""
    workspace = (Path.cwd() if root is None else Path(root)).resolve()
    target = path.resolve()
    if not target.is_relative_to(workspace):
        raise ValueError(f"Release plan escapes the workspace: {path}")
    return json.loads(target.read_text(encoding="utf-8"))


def main():
    """Apply or verify versions using explicit artifact paths."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("sync", "verify"))
    parser.add_argument("path", type=Path)
    parser.add_argument("--version", required=True)
    parser.add_argument("--plan", type=Path)
    parser.add_argument(
        "--config", type=Path, default=Path("src-tauri/tauri.conf.json")
    )
    args = parser.parse_args()
    validate_version(args.version, args.config)
    build_version = release_version = None
    if args.plan:
        # Legacy local iOS checks need no release-plan tooling unless requested.
        # pylint: disable-next=import-outside-toplevel
        from version_plan import validate_plan, projected_value

        plan = validate_plan(read_plan(args.plan))
        if plan["base_version"] != args.version:
            raise ValueError("iOS version does not match release plan")
        build_version = projected_value(plan, {"value": "apple-build"})
        release_version = plan["version"]
    if args.mode == "sync":
        sync_plist(args.path, args.version, build_version, release_version)
    else:
        verify_ipa(args.path, args.version, build_version, release_version)
    print(f"iOS {args.mode} version {args.version}: PASS")


if __name__ == "__main__":
    main()
