# SPDX-License-Identifier: ISC
#
# ISC License
#
# Copyright (c) 2020, Timothée Mazzucotelli and contributors
#
# Permission to use, copy, modify, and/or distribute this software for any
# purpose with or without fee is hereby granted, provided that the above
# copyright notice and this permission notice appear in all copies.
#
# THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
# WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
# MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
# ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
# WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
# ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
# OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.

"""Tests for the CLI."""

# IMPORTANT: Do not call `git_changelog.main()`
# without passing a config file path, otherwise
# it will use its own config file and possibly modify
# the CHANGELOG!

from __future__ import annotations

import re
from contextlib import chdir
from textwrap import dedent
from typing import TYPE_CHECKING, Any

import pytest
import tomli_w

from git_changelog import CONVENTIONS, DEFAULT_SETTINGS, get_version, main, parse_settings, read_config
from git_changelog._internal import debug
from git_changelog._internal.cli import _DEFAULT_DEBIAN_VERSION_REGEX, _DEFAULT_RPMBUILD_VERSION_REGEX

if TYPE_CHECKING:
    from pathlib import Path

    from tests.helpers import GitRepo


# IMPORTANT: See top module comment.
def test_main(tmp_path: Path) -> None:
    """Basic CLI test.

    Parameters:
        tmp_path: A temporary path to write an empty config to.
    """
    assert main(["--config-file", str(tmp_path / "conf.toml")]) == 0


# IMPORTANT: See top module comment.
def test_show_help(capsys: pytest.CaptureFixture) -> None:
    """Show help.

    Parameters:
        capsys: Pytest fixture to capture output.
    """
    with pytest.raises(SystemExit):
        main(["-h"])
    captured = capsys.readouterr()
    assert "git-changelog" in captured.out


def test_get_version() -> None:
    """Get self version."""
    assert get_version()


@pytest.mark.parametrize("config_key", ["remote_url", "remote-url"])
@pytest.mark.parametrize("cli_override", [False, True])
@pytest.mark.parametrize("is_pyproject", [False, True])
def test_remote_url_option(repo: GitRepo, config_key: str, cli_override: bool, is_pyproject: bool) -> None:
    """Render links using the configured URL, with CLI arguments taking precedence."""
    repo.tag("1.0.0")
    commit_hash = repo.commit("fix: Resolve a bug\n\nFixes #12.")

    config_file = repo.path / ("pyproject.toml" if is_pyproject else "conf.toml")
    config = {config_key: "https://gitlab.com/config/project.git"}
    config_file.write_text(
        tomli_w.dumps({"tool": {"git-changelog": config}} if is_pyproject else config),
        encoding="utf8",
    )
    output_file = repo.path / "changelog.md"
    args = [str(repo.path), "--config-file", str(config_file), "--output", str(output_file), "--parse-refs"]
    expected_url = "https://gitlab.com/config/project"
    if cli_override:
        args.extend(["--remote-url", "https://github.com/cli/project.git"])
        expected_url = "https://github.com/cli/project"

    result = main(args)

    # Rendered commit, issue, tag, and comparison links all use the selected URL.
    rendered = output_file.read_text(encoding="utf8")
    tag_path = "releases/tag" if cli_override else "tags"
    assert result == 0
    assert f"{expected_url}/commit/{commit_hash}" in rendered
    assert f"{expected_url}/issues/12" in rendered
    assert f"{expected_url}/{tag_path}/1.0.0" in rendered
    assert f"{expected_url}/compare/1.0.0...HEAD" in rendered
    assert "https://github.com/example/example" not in rendered


@pytest.mark.parametrize(
    "args",
    [
        (".", "-s", "feat,fix"),
        ("-s", "feat,fix", "."),
    ],
)
def test_passing_repository_and_sections(tmp_path: Path, args: tuple[str]) -> None:
    """Render the changelog of given repository, choosing sections.

    Parameters:
        tmp_path: A temporary path to write the changelog into.
        args: Command line arguments.
    """
    ch = tmp_path.joinpath("ch.md")
    parsed_settings = parse_settings([*args, "-o", ch.as_posix(), "-c", "angular"])

    assert parsed_settings["output"] == str(ch.as_posix())
    assert parsed_settings["sections"] == ["feat", "fix"]
    assert parsed_settings["repository"] == "."
    assert parsed_settings["convention"] == "angular"


def test_sections_all_parameter(tmp_path: Path) -> None:
    """Test that :all: is passed through correctly from CLI.

    Parameters:
        tmp_path: A temporary path to write the changelog into.
    """
    ch = tmp_path.joinpath("ch.md")
    parsed_settings = parse_settings([".", "-s", ":all:", "-o", ch.as_posix(), "-c", "angular"])

    assert parsed_settings["output"] == str(ch.as_posix())
    assert parsed_settings["sections"] == [":all:"]
    assert parsed_settings["repository"] == "."
    assert parsed_settings["convention"] == "angular"


@pytest.mark.parametrize("is_pyproject", [True, False])
def test_custom_type_settings(tmp_path: Path, is_pyproject: bool) -> None:
    """CLI mappings extend configured types and override matching prefixes."""
    config = {"types": {"enh": "Enhancements", "sty": "Style"}}
    config_file = tmp_path / ("pyproject.toml" if is_pyproject else "conf.toml")
    config_file.write_text(
        tomli_w.dumps({"tool": {"git-changelog": config}} if is_pyproject else config), encoding="utf8"
    )

    settings = parse_settings(["--config-file", str(config_file), "--type", "enh=Features", "--type", "bug=Bug Fixes"])

    assert settings["types"] == {"enh": "Features", "sty": "Style", "bug": "Bug Fixes"}
    assert read_config(config_file)["types"] == {"enh": "Enhancements", "sty": "Style"}
    assert DEFAULT_SETTINGS["types"] == {}


@pytest.mark.parametrize("mapping", ["enh", "=Features", "enh=", " =Features", "enh= "])
def test_invalid_custom_type(mapping: str, capsys: pytest.CaptureFixture) -> None:
    """Malformed mappings produce an argparse error."""
    with pytest.raises(SystemExit) as error:
        parse_settings(["--config-file", "no", "--type", mapping])

    assert error.value.code == 2
    assert "Expected TYPE=SECTION" in capsys.readouterr().err


@pytest.mark.parametrize("use_config", [False, True])
@pytest.mark.parametrize("sections", ["enh,sty", ":all:"])
def test_render_custom_types(repo: GitRepo, use_config: bool, sections: str) -> None:
    """Custom prefixes share sections with built-in prefixes and render once."""
    repo.commit("feat: Original feature")
    repo.commit("enh: Custom feature")
    repo.commit("sty: Custom style")
    output = repo.path / "changelog.md"
    config_file = repo.path / "conf.toml"
    args = [str(repo.path), "--config-file", str(config_file), "-c", "angular", "-s", sections, "-o", str(output)]
    if use_config:
        config_file.write_text(tomli_w.dumps({"types": {"enh": "Features", "sty": "Style"}}), encoding="utf8")
    else:
        args.extend(["--type", "enh=Features", "--type", "sty=Style"])

    result = main(args)

    assert result == 0
    rendered = output.read_text(encoding="utf8")
    assert rendered.count("### Features") == 1
    assert rendered.count("### Style") == 1
    assert "Original feature" in rendered
    assert "Custom feature" in rendered
    assert "Custom style" in rendered


@pytest.mark.parametrize("convention", CONVENTIONS)
def test_custom_type_bumped_version(repo: GitRepo, convention: str, capsys: pytest.CaptureFixture) -> None:
    """The version-only CLI uses custom feature prefixes for automatic bumps."""
    repo.tag("1.2.3")
    component = "parser: " if convention == "linux" else ""
    repo.commit(f"{component}enh: Custom feature")
    feature_title = "Added" if convention in {"basic", "linux"} else "Features"

    result = main(
        [str(repo.path), "--config-file", "no", "-c", convention, "--type", f"enh={feature_title}", "--bumped-version"]
    )

    assert result == 0
    assert capsys.readouterr().out.strip() == "1.3.0"


@pytest.mark.parametrize("is_pyproject", [True, False, None])
@pytest.mark.parametrize(
    ("sections", "sections_value"),
    [
        (None, None),
        ("", None),
        (",,", None),
        ("a, b, ", ["a", "b"]),
        ("a,  , ", ["a"]),
        ("a, b, c", ["a", "b", "c"]),
        (["a", "b", "c"], ["a", "b", "c"]),
        # Uncomment if None/null is once allowed as a value
        # ("none", None),
        # ("none, none, none", None),
    ],
)
@pytest.mark.parametrize("parse_refs", [None, False, True])
def test_config_reading(
    tmp_path: Path,
    is_pyproject: bool | None,
    sections: str | list[str] | None,
    sections_value: list | None,
    parse_refs: bool | None,
) -> None:
    """Check settings files are correctly interpreted.

    Parameters:
        tmp_path: A temporary path to write the settings file into.
        is_pyproject: Controls whether a `pyproject.toml` (`True`),
            a `.git-changelog.toml` (`False`) or a custom file (`None`) is being tested.
        sections: A `sections` config to override defaults.
        sections_value: The expectation for `sections` after reading the config file.
        parse_refs: An explicit override of the `parse_refs` of the config (if boolean)
            or skip writing the override into the test config file (`None`).
    """
    with chdir(str(tmp_path)):
        config_content: dict[str, Any] = {}

        if sections is not None:
            config_content["sections"] = sections

        if parse_refs is not None:
            config_content["parse_refs"] = parse_refs

        config_fname = "custom-file.toml" if is_pyproject is None else ".git-changelog.toml"
        config_fname = "pyproject.toml" if is_pyproject else config_fname
        tmp_path.joinpath(config_fname).write_text(
            tomli_w.dumps(
                config_content if not is_pyproject else {"tool": {"git-changelog": config_content}},
            ),
            encoding="utf8",
        )

        settings = read_config(tmp_path / config_fname) if config_fname == "custom-file.toml" else read_config()

        ground_truth: dict[str, Any] = DEFAULT_SETTINGS.copy()
        ground_truth["sections"] = sections_value
        ground_truth["parse_refs"] = bool(parse_refs)

        assert settings == ground_truth


# YORE: Bump 3: Remove block.
@pytest.mark.parametrize("value", [None, False, True])
def test_settings_warning(
    tmp_path: Path,
    value: bool,
) -> None:
    """Check warning on bump_latest.

    Parameters:
        tmp_path: A temporary path to write the settings file into.
    """
    with chdir(str(tmp_path)):
        args: list[str] = []
        if value is not None:
            (tmp_path / ".git-changelog.toml").write_text(
                tomli_w.dumps({"bump_latest": value}),
                encoding="utf8",
            )
        else:
            args = ["--bump-latest"]

        with pytest.warns(FutureWarning) as record:
            parse_settings(args)

        solution = "is deprecated in favor of"  # Warning comes from CLI parsing.
        if value is not None:  # Warning is issued when parsing the config file.
            solution = "remove" if not value else "auto"

        assert len(record) == 1
        assert solution in str(record[0].message)

        # If setting is in config file AND passed by CLI, two FutureWarnings are issued.
        if (tmp_path / ".git-changelog.toml").exists():
            with pytest.warns(FutureWarning) as record:
                parse_settings(["--bump-latest"])

            assert len(record) == 2


# IMPORTANT: See top module comment.
def test_show_version(capsys: pytest.CaptureFixture) -> None:
    """Show version.

    Parameters:
        capsys: Pytest fixture to capture output.
    """
    with pytest.raises(SystemExit):
        main(["-V"])
    captured = capsys.readouterr()
    assert debug._get_version() in captured.out


# IMPORTANT: See top module comment.
def test_show_debug_info(capsys: pytest.CaptureFixture) -> None:
    """Show debug information.

    Parameters:
        capsys: Pytest fixture to capture output.
    """
    with pytest.raises(SystemExit):
        main(["--debug-info"])
    captured = capsys.readouterr().out.lower()
    assert "python" in captured
    assert "system" in captured
    assert "environment" in captured
    assert "packages" in captured


# IMPORTANT: See top module comment.
def test_jinja_context(repo: GitRepo) -> None:
    """Render template with custom template variables.

    Parameters:
        repo: Temporary Git repository (fixture).
    """
    repo.path.joinpath("conf.toml").write_text(
        dedent(
            """
            [jinja_context]
            k1 = "ignored"
            k2 = "v2"
            k3 = "v3"
            """,
        ),
        encoding="utf8",
    )

    template = repo.path.joinpath(".custom_template.md.jinja")
    template.write_text(
        "{% for key, val in jinja_context.items() %}{{ key }} = {{ val }}\n{% endfor %}",
        encoding="utf8",
    )

    exit_code = main(
        [
            "--config-file",
            str(repo.path / "conf.toml"),
            "-o",
            str(repo.path / "CHANGELOG.md"),
            "-t",
            f"path:{template}",
            "--jinja-context",
            "k1=v1",
            "-j",
            "k3=v3",
            str(repo.path),
        ],
    )

    assert exit_code == 0

    contents = repo.path.joinpath("CHANGELOG.md").read_text()
    assert contents == "k1 = v1\nk2 = v2\nk3 = v3\n"


# IMPORTANT: See top module comment.
def test_versioning(repo: GitRepo) -> None:
    """Use a specific versioning scheme.

    Parameters:
        repo: Temporary Git repository (fixture).
    """
    repo.commit("feat: Feature")
    repo.tag("1.0.0")
    repo.commit("fix: Fix")
    with repo.enter():
        assert main(["-cconventional", "-nsemver", "-Bauto"]) == 0
        assert main(["-cconventional", "-npep440", "-Bauto"]) == 0
        assert main(["-cconventional", "-nsemver", "-B1.1.0"]) == 0
        assert main(["-cconventional", "-npep440", "-B1.1.0"]) == 0
        assert main(["-cconventional", "-nsemver", "-Bunknown"]) == 1
        assert main(["-cconventional", "-npep440", "-Bunknown"]) == 1
        assert main(["-cconventional", "-npep440", "-Balpha"]) == 1


def test_bumped_version_option(repo: GitRepo, capsys: pytest.CaptureFixture) -> None:
    """The `--bumped-version` CLI option outputs the expected bumped version string."""
    main(
        [
            str(repo.path),
            "--config-file",
            str(repo.path / "conf.toml"),
            "--bump",
            "1.2.3",
            "--bumped-version",
        ],
    )
    captured = capsys.readouterr()
    assert captured.out.strip() == "1.2.3"


@pytest.mark.parametrize("versioning", ["semver", "pep440"])
@pytest.mark.parametrize("bump", ["auto", "patch", "2.0.0"])
def test_bumped_version_without_required_bump(
    repo: GitRepo,
    capsys: pytest.CaptureFixture,
    versioning: str,
    bump: str,
) -> None:
    """A tagged HEAD has no planned version and reports that no bump is required."""
    # There are no unreleased commits after this tag, even with an explicit bump.
    repo.tag("1.2.3")

    result = main(
        [
            str(repo.path),
            "--config-file",
            str(repo.path / "conf.toml"),
            "--versioning",
            versioning,
            "--bump",
            bump,
            "--bumped-version",
        ],
    )

    captured = capsys.readouterr()
    assert result == 1
    assert captured.out == ""
    assert captured.err == "git-changelog: No version bump required.\n"


@pytest.mark.parametrize("versioning", ["semver", "pep440"])
def test_bumped_version_with_unreleased_commits(repo: GitRepo, capsys: pytest.CaptureFixture, versioning: str) -> None:
    """Unreleased commits still produce a version on stdout and a successful exit."""
    repo.tag("1.2.3")
    repo.commit("fix: Correct a bug")

    result = main(
        [
            str(repo.path),
            "--config-file",
            str(repo.path / "conf.toml"),
            "--convention",
            "conventional",
            "--versioning",
            versioning,
            "--bumped-version",
        ],
    )

    captured = capsys.readouterr()
    assert result == 0
    assert captured.out == "1.2.4\n"
    assert captured.err == ""


def test_latest_version_option(tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
    """Print the first version in the input changelog without building a changelog."""
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text("# Changelog\n\n## [Unreleased]\n\n## [v2.0.0]\n\n## [v1.0.0]\n", encoding="utf8")

    result = main(["--config-file", str(tmp_path / "conf.toml"), "--input", str(changelog), "--latest-version"])

    captured = capsys.readouterr()
    assert result == 0
    assert captured.out == "v2.0.0\n"
    assert captured.err == ""


def test_latest_version_uses_configured_regex(tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
    """Use the configured regex to extract a version from a custom changelog."""
    changelog = tmp_path / "releases.txt"
    changelog.write_text("Release 3.2.1\nRelease 2.0.0\n", encoding="utf8")
    config = tmp_path / "conf.toml"
    config.write_text('version-regex = "^Release (?P<version>.+)$"\n', encoding="utf8")

    result = main(["--config-file", str(config), "--input", str(changelog), "--latest-version"])

    assert result == 0
    assert capsys.readouterr().out == "3.2.1\n"


def test_latest_version_cli_regex_overrides_config(tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
    """Use the CLI regex when it differs from the configured regex."""
    changelog = tmp_path / "releases.txt"
    changelog.write_text("Version: 4.0.0\n", encoding="utf8")
    config = tmp_path / "conf.toml"
    config.write_text('version-regex = "^Release (?P<version>.+)$"\n', encoding="utf8")

    result = main(
        [
            "--config-file",
            str(config),
            "--input",
            str(changelog),
            "--version-regex",
            r"^Version: (?P<version>.+)$",
            "--latest-version",
        ],
    )

    assert result == 0
    assert capsys.readouterr().out == "4.0.0\n"


@pytest.mark.parametrize(
    ("template", "entry", "version"),
    [
        ("debian", "example (1:2.3.4-1) stable; urgency=medium", "2.3.4"),
        ("rpmbuild", "* Wed Sep 17 2025 John Doe <john@example.com> - 1:2.3.4-1", "2.3.4"),
    ],
)
def test_latest_version_uses_template_regex(
    tmp_path: Path,
    capsys: pytest.CaptureFixture,
    template: str,
    entry: str,
    version: str,
) -> None:
    """Use the selected template's default regex when no regex is configured."""
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text(f"{entry}\n", encoding="utf8")

    result = main(
        [
            "--config-file",
            str(tmp_path / "conf.toml"),
            "--input",
            str(changelog),
            "--template",
            template,
            "--latest-version",
        ],
    )

    assert result == 0
    assert capsys.readouterr().out == f"{version}\n"


def test_latest_version_without_match(tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
    """Report an error if the changelog has no version entry."""
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text("# Changelog\n\n## [Unreleased]\n", encoding="utf8")

    result = main(["--config-file", str(tmp_path / "conf.toml"), "--input", str(changelog), "--latest-version"])

    captured = capsys.readouterr()
    assert result == 1
    assert captured.out == ""
    assert "No version found in the changelog" in captured.err


def test_include_all_cli_option(tmp_path: Path) -> None:
    """Test that --include-all CLI option is parsed correctly.

    Parameters:
        tmp_path: A temporary path to write an empty config to.
    """
    # Test default (False).
    settings = parse_settings(["--config-file", str(tmp_path / "conf.toml")])
    assert settings["include_all"] is False

    # Test explicit --include-all flag.
    settings = parse_settings(["--config-file", str(tmp_path / "conf.toml"), "--include-all"])
    assert settings["include_all"] is True

    # Test short flag -a.
    settings = parse_settings(["--config-file", str(tmp_path / "conf.toml"), "-a"])
    assert settings["include_all"] is True


def test_include_all_config_option(tmp_path: Path) -> None:
    """Test that include-all config option is read correctly.

    Parameters:
        tmp_path: A temporary path to write config file to.
    """
    with chdir(str(tmp_path)):
        # Test include-all = true in config file.
        (tmp_path / ".git-changelog.toml").write_text(
            tomli_w.dumps({"include-all": True}),
            encoding="utf8",
        )
        settings = read_config()
        assert settings["include_all"] is True

        # Test include-all = false in config file.
        (tmp_path / ".git-changelog.toml").write_text(
            tomli_w.dumps({"include-all": False}),
            encoding="utf8",
        )
        settings = read_config()
        assert settings["include_all"] is False


@pytest.mark.parametrize(
    ("line", "version"),
    [
        ("my-pkg-name (4.2.0~dev) UNRELEASED; urgency=medium", None),
        ("my-pkg-name (4.2.0~dev) stable; urgency=medium", "4.2.0"),
        ("my-pkg-name (4.2.0) stable; urgency=medium", "4.2.0"),
        ("my-pkg-name (4.2.0-1) stable; urgency=medium", "4.2.0"),
        ("my-pkg-name (4.2.0+dfsg-1) stable; urgency=medium", "4.2.0"),
        ("my-pkg-name (4.2.0-alpha1-1) stable; urgency=medium", "4.2.0"),
        ("my-pkg-name (1:4.2.0-1) stable; urgency=medium", "4.2.0"),
        ("my-pkg-name (4.2.0-0progress8.99u1) stable; urgency=medium", "4.2.0"),
    ],
)
def test_debian_version_regex(line: str, version: str) -> None:
    """Test that the Debian version regex matches the expected version string."""
    pattern = re.compile(_DEFAULT_DEBIAN_VERSION_REGEX)
    m = pattern.match(line)
    if version is None:
        assert m is None
    else:
        assert m is not None
        assert m.group("version") == version


@pytest.mark.parametrize(
    ("line", "version"),
    [
        ("* Wed Sep 17 2025 John Doe <john@example.com> - 1.0-1", "1.0"),
        ("* Wed Sep 17 2025 John Doe <john@example.com> - 1.0-1.fc40", "1.0"),
        ("* Wed Sep 17 2025 John Doe <john@example.com> - 1:1.0-1", "1.0"),
        ("* Wed Sep 17 2025 John Doe <john@example.com> - 1.2.3-1", "1.2.3"),
        ("* Wed Sep 17 2025 John Doe <john@example.com> - 1.0a-1", "1.0a"),
        ("* Wed Sep 17 2025 John Doe <john@example.com> - 2:1.0.rc1-3.fc40", "1.0.rc1"),
    ],
)
def test_rpmbuild_version_regex(line: str, version: str) -> None:
    """Test that the RPM version regex matches the expected version string."""
    pattern = re.compile(_DEFAULT_RPMBUILD_VERSION_REGEX)
    m = pattern.match(line)
    if version is None:
        assert m is None
    else:
        assert m is not None
        assert m.group("version") == version


def test_outputting_release_notes() -> None:
    """Test that the CLI option to output release notes works as expected."""
    # We make sure that default loaded settings are valid.
    assert main(["--release-notes"]) == 0


@pytest.mark.parametrize("convention", CONVENTIONS)
def test_selecting_convention(convention: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test that the CLI option to select a convention works as expected."""
    monkeypatch.setattr("git_changelog._internal.cli.build_and_render", lambda *args, **kwargs: None)
    assert main(["-c", convention]) == 0
