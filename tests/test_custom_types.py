"""Tests for custom commit prefixes and section titles."""

from __future__ import annotations

import pytest

from git_changelog import Changelog, Commit, CommitConvention, LinuxConvention


@pytest.mark.parametrize("convention_class", list(dict.fromkeys(Changelog.CONVENTION.values())))
def test_custom_types(convention_class: type[CommitConvention]) -> None:
    """Aliases retain section grouping and minor bump behavior in every convention."""
    convention = convention_class()
    feature_type = "add" if "add" in convention.TYPES else "feat"
    feature_title = convention.TYPES[feature_type]
    convention.add_types({"enh": feature_title, "sty": "Style"})

    # Linux subjects put the commit type after a component prefix.
    component = "parser: " if convention_class is LinuxConvention else ""
    feature = convention.parse_commit(Commit("aaaaaaa", subject=f"{component}enh: Add a feature"))
    style = convention.parse_commit(Commit("bbbbbbb", subject=f"{component}sty: Adjust whitespace"))
    original = convention.parse_commit(Commit("ccccccc", subject=f"{component}{feature_type}: Add another feature"))

    assert feature["type"] == original["type"] == feature_title
    assert feature["is_minor"]
    assert style["type"] == "Style"
    assert not style["is_minor"]

    # Custom mappings must not change later instances or shared class defaults.
    assert "enh" not in convention_class().TYPES
    assert "sty" not in convention_class.TYPES


@pytest.mark.parametrize("convention_name", ["angular", "conventional-v0", "conventional-v1"])
def test_custom_type_scope_and_breaking_change(convention_name: str) -> None:
    """Custom prefixes preserve scope parsing and breaking change detection."""
    convention = Changelog.CONVENTION[convention_name]()
    convention.add_types({"enh": "Features"})
    marker = "" if convention_name == "angular" else "!"
    commit = Commit("aaaaaaa", subject=f"enh(parser){marker}: Change behavior", body=["BREAKING CHANGE: Remove an API"])

    parsed = convention.parse_commit(commit)

    assert parsed["type"] == "Features"
    assert parsed["scope"] == "parser"
    assert parsed["subject"] == "Change behavior"
    assert parsed["is_major"]
    assert not parsed["is_minor"]
    assert not parsed["is_patch"]


@pytest.mark.parametrize("convention_name", ["basic", "angular", "conventional-v0", "conventional-v1"])
def test_custom_prefixes_are_literal(convention_name: str) -> None:
    """Regex characters in prefixes are matched literally."""
    convention = Changelog.CONVENTION[convention_name]()
    convention.add_types({"enh+": "Enhancements"})

    literal = convention.parse_commit(Commit("aaaaaaa", subject="enh+: Add a feature"))
    regex_match = convention.parse_commit(Commit("bbbbbbb", subject="enhhh: Add a feature"))

    assert literal["type"] == "Enhancements"
    assert regex_match["type"] != "Enhancements"


def test_custom_basic_prefix_can_extend_existing_prefix() -> None:
    """A longer custom prefix takes precedence over its built-in prefix."""
    convention = Changelog.CONVENTION["basic"]()
    convention.add_types({"added": "Enhancements"})

    parsed = convention.parse_commit(Commit("aaaaaaa", subject="Added a feature"))

    assert parsed["type"] == "Enhancements"


def test_conventional_v1_alias_bumps_and_case() -> None:
    """V1 aliases retain case-insensitive matching and fix-specific patch bumps."""
    convention = Changelog.CONVENTION["conventional-v1"]()
    convention.add_types({"bug": "Bug Fixes", "sty": "Style"})

    fix = convention.parse_commit(Commit("aaaaaaa", subject="BUG: Correct a bug"))
    style = convention.parse_commit(Commit("bbbbbbb", subject="STY: Adjust whitespace"))

    assert fix["type"] == "Bug Fixes"
    assert fix["is_patch"]
    assert style["type"] == "Style"
    assert not any(style[key] for key in ("is_major", "is_minor", "is_patch"))
