# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""The pages written from the design (3D views, arm analysis, measuring list) match the design."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "cad"))


def test_generated_pages_match_the_design():
    import build_docs
    recorded = json.loads((ROOT / "docs" / "generated.json").read_text(encoding="utf-8"))
    assert recorded == build_docs.inputs(), "the design changed: run python tools/build_docs.py <sw-claude-kit> and commit what it writes"


def test_every_drawn_part_has_a_view_and_every_arm_is_analysed():
    import design
    views = {p.stem for p in (ROOT / "docs" / "viewer" / "parts").glob("*.json")}
    specs = {p.name.split(".")[0] for p in (ROOT / "cad" / "specs").glob("*.json") if not p.name.split(".")[0].endswith("_stub")}
    assert specs == views
    page = (ROOT / "docs" / "arm-analysis.md").read_text(encoding="utf-8")
    for arm in design.ARM_VARIANTS:
        assert f"### {arm['name']}" in page
        if arm["status"] == "drawn":
            assert arm["spec"] in specs
