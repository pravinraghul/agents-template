"""Tests for the plugin files. Run: python3 -m pytest tests"""
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PLUGIN = json.loads((REPO / ".claude-plugin/plugin.json").read_text())
MARKETPLACE = json.loads((REPO / ".claude-plugin/marketplace.json").read_text())
SKILLS = {f.parent.name: f.read_text(encoding="utf-8") for f in (REPO / PLUGIN["skills"]).glob("*/SKILL.md")}
README = (REPO / "README.md").read_text(encoding="utf-8")


def test_marketplace_offers_this_plugin():
    assert [MARKETPLACE["name"], MARKETPLACE["plugins"][0]["name"], PLUGIN["name"]] == ["spr"] * 3


def test_plugin_lists_every_agent():
    listed = {(REPO / a).resolve() for a in PLUGIN["agents"]}
    assert listed == set((REPO / ".claude/agents").glob("*.md"))


def test_skill_names_match_their_folders():
    for folder, text in SKILLS.items():
        assert re.search(r"^name: (.+)$", text, re.M).group(1) == folder


def test_readme_names_every_skill_and_only_real_commands():
    assert [name for name in SKILLS if name not in README] == []
    assert set(re.findall(r"/(spr-[a-z-]+)", README)) == {name for name in SKILLS if name.startswith("spr-")}
