#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Add the native codecs observed inside the bindings to the CycloneDX scan input."""
import json
import sys
from pathlib import Path

inventory_path, bom_path = map(Path, sys.argv[1:])
inventory = json.loads(inventory_path.read_text())
bom = json.loads(bom_path.read_text())
components = bom["components"]
relationships = bom.setdefault("dependencies", [])
for codec in inventory["native_codecs"]:
    name, version = codec["name"], codec["version"]
    parent_purl = f"pkg:pypi/{codec['binding']}@{codec['binding_version']}"
    parent = next(component["bom-ref"] for component in components if component.get("purl") == parent_purl)
    reference = f"pkg:generic/{name}@{version}"
    if all(component.get("purl") != reference for component in components):
        components.append({
            "type": "library", "bom-ref": reference, "name": name, "version": version,
            "purl": reference, "cpe": f"cpe:2.3:a:{codec['vendor']}:{name}:{version}:*:*:*:*:*:*:*",
            "licenses": [{"license": {"id": codec["license"]}}],
            "externalReferences": [{"type": "vcs", "url": codec["source"]}],
        })
    relation = next((item for item in relationships if item["ref"] == parent), None)
    if relation is None:
        relationships.append({"ref": parent, "dependsOn": [reference]})
    elif reference not in relation.get("dependsOn", []):
        relation.setdefault("dependsOn", []).append(reference)
bom_path.write_text(json.dumps(bom, separators=(",", ":"), ensure_ascii=False) + "\n")
