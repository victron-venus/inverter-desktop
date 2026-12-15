#!/usr/bin/env python3
"""Materialize the authored base over the committed placeholders for a local build.

A single-source tree commits a placeholder in every declared version input and a
release build stamps a frozen plan identity over them. A validation or local build
has no plan, so it carries the authored base from `VERSION` instead: that is the
number the tree released before the placeholders existed, and it is what
`src-tauri/build.rs`, the tauri CLI and every packaged manifest can read.
Counters keep their placeholder, because only a frozen plan allocates a build
number.

The rewrite goes through the vendored fixture helper, so this script never
reimplements a version rule: it proves the tree is the committed placeholder
shape, then writes the base the planner would write.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:  # scripts on sys.path, the way the workflows run them
    import version_fixture
    import version_state
except ModuleNotFoundError:  # imported as a package member, scripts not on the path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import version_fixture
    import version_state


def materialize(root: Path) -> dict[str, object]:
    """Write the authored base over the placeholders of one single-source tree."""
    root = Path(root).resolve(strict=True)
    policy = json.loads((root / ".release-policy.json").read_bytes())
    if version_state.state_file(policy) is None:
        return {"version": None, "inputs": []}
    version_state.check(root, policy)
    base = version_fixture.committed_base(root, policy)
    inputs = version_fixture.materialized_inputs(root, policy, base)
    for name, data in inputs.items():
        (root / name).write_bytes(data)
    return {"version": base, "inputs": sorted(inputs)}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    options = parser.parse_args(argv)
    try:
        print(json.dumps(materialize(options.root), indent=2))
        return 0
    except (
        version_state.VersionStateError,
        OSError,
        json.JSONDecodeError,
        KeyError,
    ) as error:
        print(f"materialize-base: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
