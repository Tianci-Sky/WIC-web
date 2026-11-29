#!/usr/bin/env python3
"""Validate JSON/TOML syntax and, if PyYAML is available, the OpenAPI YAML."""

from __future__ import annotations

import json
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    failures = 0
    for relative in ["default.project.json", ".luaurc"]:
        try:
            json.loads((ROOT / relative).read_text(encoding="utf-8"))
            print(f"JSON OK   {relative}")
        except Exception as exc:  # noqa: BLE001
            failures += 1
            print(f"JSON FAIL {relative}: {exc}")

    for relative in ["rokit.toml", "wally.toml", ".stylua.toml", "selene.toml"]:
        try:
            with (ROOT / relative).open("rb") as handle:
                tomllib.load(handle)
            print(f"TOML OK   {relative}")
        except Exception as exc:  # noqa: BLE001
            failures += 1
            print(f"TOML FAIL {relative}: {exc}")

    try:
        import yaml  # type: ignore
    except ImportError:
        print("YAML SKIP (PyYAML not installed)")
    else:
        try:
            data = yaml.safe_load((ROOT / "website/api/openapi.yaml").read_text(encoding="utf-8"))
            assert data["openapi"] == "3.1.0"
            print(f"YAML OK   openapi 3.1.0, paths={len(data['paths'])}")
        except Exception as exc:  # noqa: BLE001
            failures += 1
            print(f"YAML FAIL website/api/openapi.yaml: {exc}")

    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
