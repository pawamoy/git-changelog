"""Tests for the `build` module."""

from __future__ import annotations

from time import sleep
from typing import TYPE_CHECKING, Literal

import pytest

from git_changelog import (
    AngularConvention,
    BasicConvention,
    Changelog,
    Commit,
    ConventionalCommitConventionV0,
    ConventionalCommitConventionV1,
    Version,
    get_template,
    parse_pep440,
    parse_semver,
)

if TYPE_CHECKING:
    from tests.helpers import GitRepo


def test_version_breaking_changes() -> None:
    """Aggregate descriptions for initial commits and commits added later, regardless of tag."""
    first = Commit(
        "aaaaaaa",
        subject="feat!: Replace the API",
        body=["BREAKING CHANGE: Rename the API.", "BREAKING CHANGE: Remove the old option."],
    )
    first.update_with_convention(ConventionalCommitConventionV1())
    version = Version(tag="0.2.0", commits=[first])

    assert version.breaking_changes == ["Rename the API.", "Remove the old option."]

    # Adding ordinary commits contributes no descriptions; new major commits extend the list.
    version.add_commit(Commit("bbbbbbb", subject="fix: Correct a typo"))
    second = Commit("ccccccc", subject="fix!: Remove the legacy format")
    second.update_with_convention(ConventionalCommitConventionV1())
    version.add_commit(second)

    assert version.breaking_changes == ["Rename the API.", "Remove the old option.", "Remove the legacy format"]
    assert Version().breaking_changes == []


@pytest.mark.parametrize("convention", ["basic", "linux", "angular", "conventional-v0", "conventional-v1"])
@pytest.mark.parametrize("tagged", [False, True])
def test_reverted_commits_cancel_within_version(repo: GitRepo, convention: str, tagged: bool) -> None:
    """Canceled changes disappear from every rendered section and do not trigger a bump."""
    repo.tag("1.0.0")
    original = repo.commit("feat: Add a feature")
    repo.git("revert", "--no-edit", original)
    revert = repo.git("rev-parse", "HEAD").strip()
    if tagged:
        repo.tag("1.1.0")

    changelog = Changelog(repo.path, convention=convention, sections=[":all:"], include_all=True, bump="auto")

    latest = changelog.versions_list[0]
    assert latest.sections_list == []
    assert latest.sections_dict == {}
    assert latest.planned_tag is None
    assert latest.tag == ("1.1.0" if tagged else "")
    assert latest.previous_version is not None
    assert latest.previous_version.tag == "1.0.0"
    assert latest.compare_url.endswith(f"1.0.0...{'1.1.0' if tagged else 'HEAD'}")

    # Preserve the complete history for callers and for Git graph traversal.
    assert {commit.hash for commit in latest.commits} == {original, revert}
    assert all(commit.reverted for commit in latest.commits)

    rendered = get_template("keepachangelog").render(changelog=changelog)
    assert "Add a feature" not in rendered
    assert "### Features" not in rendered
    assert "### Reverts" not in rendered


@pytest.mark.parametrize("convention", ["angular", "conventional-v0", "conventional-v1"])
def test_revert_preserves_previous_release(repo: GitRepo, convention: str) -> None:
    """Reverting a released change preserves its original entry and renders the new revert."""
    original = repo.commit("feat: Add a feature")
    repo.tag("1.0.0")
    repo.git("revert", "--no-edit", original)

    changelog = Changelog(repo.path, convention=convention)

    latest, released = changelog.versions_list
    assert len(latest.sections_dict["Reverts"].commits) == 1
    assert released.sections_dict["Features"].commits[0].hash == original
    assert not any(commit.reverted for commit in changelog.commits)

    rendered = get_template("keepachangelog").render(changelog=changelog)
    assert 'Revert "feat: Add a feature"' in rendered
    assert "### Features" in rendered
    assert "### Reverts" in rendered


@pytest.mark.parametrize("revert_count", [1, 2, 3, 4])
def test_reverting_reverts(repo: GitRepo, revert_count: int) -> None:
    """An even number of reverts restores the original feature and its minor bump."""
    repo.tag("1.0.0")
    original = repo.commit("feat: Add a feature")
    for _ in range(revert_count):
        repo.git("revert", "--no-edit", "HEAD")

    changelog = Changelog(repo.path, convention="conventional-v1", bump="auto")

    latest = changelog.versions_list[0]
    if revert_count % 2:
        assert latest.sections_list == []
        assert latest.planned_tag is None
    else:
        assert latest.sections_dict["Features"].commits[0].hash == original
        assert "Reverts" not in latest.sections_dict
        assert latest.planned_tag == "1.1.0"


@pytest.mark.parametrize("convention", ["angular", "conventional-v0", "conventional-v1"])
@pytest.mark.parametrize("subject", ["feat: Add a feature", "feat!: Change the API"])
def test_reverted_changes_do_not_affect_remaining_bump(repo: GitRepo, convention: str, subject: str) -> None:
    """A remaining fix triggers only a patch bump after a feature or breaking change is reverted."""
    repo.tag("1.0.0")
    original = repo.commit(subject)
    repo.git("revert", "--no-edit", original)
    fix = repo.commit("fix: Correct a bug")

    changelog = Changelog(repo.path, convention=convention, bump="auto", zerover=False)

    latest = changelog.versions_list[0]
    assert latest.planned_tag == "1.0.1"
    assert list(latest.sections_dict) == ["Bug Fixes"]
    assert latest.sections_dict["Bug Fixes"].commits[0].hash == fix


def test_revert_in_merged_branch(repo: GitRepo) -> None:
    """Cancel reverts even when version graph traversal visits the original commit first."""
    repo.tag("1.0.0")
    original = repo.commit("feat: Add a feature")
    repo.branch("revert-feature")
    repo.checkout("revert-feature")
    repo.git("revert", "--no-edit", original)
    repo.checkout("main")
    repo.merge("revert-feature")

    changelog = Changelog(repo.path, convention="conventional-v1", bump="auto")

    latest = changelog.versions_list[0]
    assert "Features" not in latest.sections_dict
    assert "Reverts" not in latest.sections_dict
    assert latest.planned_tag is None


def test_revert_chain_with_out_of_order_commit_dates(repo: GitRepo, monkeypatch: pytest.MonkeyPatch) -> None:
    """A restored feature survives even if Git lists the first revert before its own revert."""
    repo.tag("1.0.0")
    original = repo.commit("feat: Add a feature")
    repo.git("revert", "--no-edit", original)
    repo.branch("restore-feature")
    repo.checkout("restore-feature")

    # Simulate a contributor whose clock is behind the other branch's clock.
    with monkeypatch.context() as context:
        context.setenv("GIT_COMMITTER_DATE", "2000-01-01T00:00:00+00:00")
        repo.git("revert", "--no-edit", "HEAD")

    repo.checkout("main")
    repo.commit("docs: Explain the feature")
    repo.merge("restore-feature")

    changelog = Changelog(repo.path, convention="conventional-v1", bump="auto")

    latest = changelog.versions_list[0]
    assert latest.sections_dict["Features"].commits[0].hash == original
    assert "Reverts" not in latest.sections_dict
    assert latest.planned_tag == "1.1.0"


def test_revert_target_outside_revision_range(repo: GitRepo) -> None:
    """Keep a revert whose original commit is excluded by the revision filter."""
    original = repo.commit("feat: Add a feature")
    repo.git("revert", "--no-edit", original)

    changelog = Changelog(repo.path, convention="angular", filter_commits=f"{original}..HEAD")

    latest = changelog.versions_list[0]
    assert len(latest.commits) == 1
    assert latest.sections_dict["Reverts"].commits == latest.commits
    assert not latest.commits[0].reverted


def test_conventional_revert_message(repo: GitRepo) -> None:
    """Conventional revert subjects use the same cancellation as Git's default subject."""
    repo.tag("1.0.0")
    original = repo.commit("feat: Add a feature")
    repo.git("revert", "--no-edit", original)
    repo.git("commit", "--amend", "-m", f"revert: Undo a feature\n\nThis reverts commit {original}.")

    changelog = Changelog(repo.path, convention="angular", bump="auto")

    assert changelog.versions_list[0].sections_list == []
    assert changelog.versions_list[0].planned_tag is None


@pytest.mark.parametrize("convention", ["angular", AngularConvention, AngularConvention()])
def test_changelog_custom_types(repo: GitRepo, convention: str | type[AngularConvention] | AngularConvention) -> None:
    """Changelog mappings support convention names, classes, and reusable instances."""
    repo.commit("enh: Add a feature")
    repo.commit("fix: Correct a bug")

    changelog = Changelog(
        repo.path, convention=convention, types={"enh": "Features", "fix": "Corrections"}, sections=[":all:"]
    )
    unchanged = Changelog(repo.path, convention=convention, sections=[":all:"])

    assert "Features" in changelog.versions_list[0].sections_dict
    assert "Corrections" in changelog.versions_list[0].sections_dict
    assert "Corrections" in changelog.sections
    assert "enh" not in unchanged.convention.TYPES
    assert "Corrections" not in unchanged.sections
    assert "Bug Fixes" in unchanged.versions_list[0].sections_dict


@pytest.mark.parametrize(
    ("versioning", "bump", "expected"),
    [
        ("semver", "auto", "0.0.1"),  # chore commit
        ("semver", "major", "1.0.0"),
        ("semver", "minor", "0.1.0"),
        ("semver", "patch", "0.0.1"),
        ("semver", "1.1.1", "1.1.1"),
        ("pep440", "auto", "0.0.1"),  # chore commit
        ("pep440", "major", "1.0.0"),
        ("pep440", "minor+dev", "0.1.0.dev0"),
        ("pep440", "micro+alpha+dev", "0.0.1a0.dev0"),
        ("pep440", "1.1.1", "1.1.1"),
    ],
)
def test_bump_with_semver_on_new_repo(
    repo: GitRepo,
    versioning: Literal["pep440", "semver"],
    bump: str,
    expected: str,
) -> None:
    """Bump to user specified version on new Git repo.

    Parameters:
        repo: GitRepo to a temporary repository.
        bump: The bump parameter value.
        expected: Expected version for the new changelog entry.
    """
    changelog = Changelog(
        repo.path,
        convention=AngularConvention,
        bump=bump,
        versioning=versioning,
        zerover=False,
    )
    assert len(changelog.versions_list) == 1
    assert changelog.versions_list[0].planned_tag == expected


@pytest.mark.parametrize("bump", ["auto", "major", "minor", "2.0.0"])
def test_no_bump_on_first_tag(repo: GitRepo, bump: str) -> None:
    """Ignore bump on new git repo without unreleased commits.

    Parameters:
        repo: GitRepo to a temporary repository.
        bump: The bump parameter value.
    """
    repo.tag("1.1.1")

    changelog = Changelog(repo.path, convention=AngularConvention, bump=bump)
    assert len(changelog.versions_list) == 1
    assert changelog.versions_list[0].tag == "1.1.1"


@pytest.mark.parametrize("versioning", ["semver", "pep440"])
@pytest.mark.parametrize(
    ("subjects", "expected"),
    [
        (["ci: Speed up CI", "docs: Update the guide"], None),
        (["custom: Update something", "Unstructured commit"], None),
        (["fix: Correct a bug", "ci: Speed up CI"], "1.2.4"),
        (["ci: Speed up CI", "fix: Correct a bug"], "1.2.4"),
        (["feat: Add a feature", "fix: Correct a bug"], "1.3.0"),
        (["fix: Correct a bug", "feat: Add a feature"], "1.3.0"),
        (["build!: Remove an API", "feat: Add a feature"], "2.0.0"),
        (["feat: Add a feature", "custom!: Remove an API"], "2.0.0"),
        (["fix: Correct a bug\n\nBREAKING CHANGE: Remove an API"], "2.0.0"),
        (["fix: Correct a bug\n\nBREAKING-CHANGE: Remove an API"], "1.2.4"),
    ],
)
def test_conventional_v1_auto_bump(
    repo: GitRepo,
    versioning: Literal["semver", "pep440"],
    subjects: list[str],
    expected: str | None,
) -> None:
    """Automatic bumps use the highest eligible commit and preserve unreleased URLs otherwise."""
    repo.tag("1.2.3")
    for subject in subjects:
        repo.commit(subject)

    changelog = Changelog(
        repo.path,
        convention="conventional-v1",
        bump="auto",
        versioning=versioning,
        sections=[":all:"],
        include_all=True,
    )

    latest = changelog.versions_list[0]
    assert latest.planned_tag == expected
    assert latest.previous_version is not None
    assert latest.previous_version.tag == "1.2.3"
    assert latest.compare_url.endswith(f"1.2.3...{expected or 'HEAD'}")

    # A skipped bump must still render an unreleased entry with a HEAD comparison link.
    rendered = get_template("keepachangelog").render(changelog=changelog)
    assert ("## Unreleased" in rendered) == (expected is None)
    assert latest.compare_url in rendered


@pytest.mark.parametrize(
    ("convention", "expected_class"),
    [
        ("conventional", ConventionalCommitConventionV0),
        ("conventional-v0", ConventionalCommitConventionV0),
        ("conventional-v1", ConventionalCommitConventionV1),
    ],
)
def test_versioned_conventional_selection(repo: GitRepo, convention: str, expected_class: type) -> None:
    """String selectors expose both versions while the original selector retains V0."""
    changelog = Changelog(repo.path, convention=convention, bump="auto")

    assert type(changelog.convention) is expected_class
    assert changelog.versions_list[0].planned_tag == (None if convention == "conventional-v1" else "0.0.1")


@pytest.mark.parametrize(
    ("versioning", "bump", "expected"),
    [
        ("semver", "auto", None),
        ("pep440", "auto", None),
        ("pep440", "auto+dev", None),
        ("semver", "patch", "0.0.1"),
        ("pep440", "micro+dev", "0.0.1.dev0"),
        ("semver", "2.0.0", "2.0.0"),
    ],
)
def test_conventional_v1_bumping_new_repo(
    repo: GitRepo,
    versioning: Literal["semver", "pep440"],
    bump: str,
    expected: str | None,
) -> None:
    """Non-bumping commits skip automatic initial releases but allow explicit versions and strategies."""
    changelog = Changelog(repo.path, convention=ConventionalCommitConventionV1, bump=bump, versioning=versioning)

    assert changelog.versions_list[0].planned_tag == expected


def test_one_release_branch_with_feat_branch(repo: GitRepo) -> None:
    r"""Test parsing and grouping commits to versions.

    Commit graph:
                   1.0.0
                     |
    main       A-B---D
                \   /
    feat         --C

    Expected:
    - 1.0.0: D B C A

    Parameters:
        repo: GitRepo to a temporary repository.
    """
    commit_a = repo.first_hash
    repo.branch("develop")
    commit_b = repo.commit("fix: B")
    repo.checkout("develop")
    commit_c = repo.commit("feat: C")
    repo.checkout("main")
    commit_d = repo.merge("develop")
    repo.tag("1.0.0")

    changelog = Changelog(repo.path, convention=AngularConvention)

    assert len(changelog.versions_list) == 1
    _assert_version(
        changelog.versions_list[0],
        expected_tag="1.0.0",
        expected_prev_tag=None,
        expected_commits=[commit_d, commit_b, commit_c, commit_a],
    )


def test_one_release_branch_with_two_versions(repo: GitRepo) -> None:
    r"""Test parsing and grouping commits to versions.

    Commit graph:
                   1.1.0
               1.0.0 |
                 |   |
    main       A-B---D
                \   /
    feat         --C

    Expected:
    - 1.1.0: D C
    - 1.0.0: B A

    Parameters:
        repo: GitRepo to a temporary repository.
    """
    commit_a = repo.first_hash
    repo.branch("develop")
    commit_b = repo.commit("fix: B")
    repo.tag("1.0.0")
    repo.checkout("develop")
    commit_c = repo.commit("feat: C")
    repo.checkout("main")
    commit_d = repo.merge("develop")
    repo.tag("1.1.0")

    changelog = Changelog(repo.path, convention=AngularConvention)

    assert len(changelog.versions_list) == 2
    _assert_version(
        changelog.versions_list[0],
        expected_tag="1.1.0",
        expected_prev_tag="1.0.0",
        expected_commits=[commit_d, commit_c],
    )
    _assert_version(
        changelog.versions_list[1],
        expected_tag="1.0.0",
        expected_prev_tag=None,
        expected_commits=[commit_b, commit_a],
    )


def test_two_release_branches(repo: GitRepo) -> None:
    r"""Test parsing and grouping commits to versions.

    Commit graph:
                   1.1.0
               1.0.0 |
                 |   |
    main       A-B---D-----G
                \     \   /
    develop      --C---E-F
                       |
                     2.0.0
    Expected:
    - Unreleased: G F
    - 2.0.0: E C
    - 1.1.0: D
    - 1.0.0: B A

    Parameters:
        repo: GitRepo to a temporary repository.
    """
    commit_a = repo.first_hash
    repo.branch("develop")
    commit_b = repo.commit("fix: B")
    repo.tag("1.0.0")
    repo.checkout("develop")
    commit_c = repo.commit("feat: C")
    repo.checkout("main")
    commit_d = repo.commit("fix: C")
    repo.tag("1.1.0")
    repo.checkout("develop")
    # Git timestamp only has second precision,
    # so we delay to ensure git-log lists it before commit C.
    sleep(1)
    commit_e = repo.merge("main")
    repo.tag("2.0.0")
    commit_f = repo.commit("feat: F")
    repo.checkout("main")
    commit_g = repo.merge("develop")

    changelog = Changelog(repo.path, convention=AngularConvention)

    assert len(changelog.versions_list) == 4
    versions = iter(changelog.versions_list)
    _assert_version(
        next(versions),
        expected_tag="",
        expected_prev_tag="2.0.0",
        expected_commits=[commit_g, commit_f],
    )
    _assert_version(
        next(versions),
        expected_tag="2.0.0",
        expected_prev_tag="1.1.0",
        expected_commits=[commit_e, commit_c],
    )
    _assert_version(
        next(versions),
        expected_tag="1.1.0",
        expected_prev_tag="1.0.0",
        expected_commits=[commit_d],
    )
    _assert_version(
        next(versions),
        expected_tag="1.0.0",
        expected_prev_tag=None,
        expected_commits=[commit_b, commit_a],
    )


def _assert_version(
    version: Version,
    expected_tag: str,
    expected_prev_tag: str | None,
    expected_commits: list[str],
) -> None:
    assert expected_tag in (version.tag, version.planned_tag)
    if expected_prev_tag:
        assert version.previous_version is not None, f"Expected previous version '{expected_prev_tag}', but was None"
        assert version.previous_version.tag == expected_prev_tag
    else:
        assert version.previous_version is None
    hashes = [commit.hash for commit in version.commits]
    assert hashes == expected_commits


def test_no_remote_url(repo: GitRepo) -> None:
    """Test parsing and grouping commits to versions without a git remote.

    Parameters:
        repo: GitRepo to a temporary repository.
    """
    repo.git("remote", "remove", "origin")
    commit_a = repo.first_hash
    repo.tag("1.0.0")

    changelog = Changelog(repo.path, convention=AngularConvention)

    assert len(changelog.versions_list) == 1
    _assert_version(
        changelog.versions_list[0],
        expected_tag="1.0.0",
        expected_prev_tag=None,
        expected_commits=[commit_a],
    )


@pytest.mark.parametrize(
    "remote_url",
    [
        "https://gitlab.com/myorg/myproject",
        "https://gitlab.com/myorg/myproject.git",
        "https://user:password@gitlab.com/myorg/myproject.git",
        "git@gitlab.com:myorg/myproject.git",
    ],
)
@pytest.mark.parametrize("has_remote", [True, False])
def test_remote_url_override(repo: GitRepo, monkeypatch: pytest.MonkeyPatch, remote_url: str, has_remote: bool) -> None:
    """Use the supplied URL for links, even without a configured remote."""
    # Select a different remote to ensure the explicit URL takes precedence.
    repo.git("remote", "add", "upstream", "https://github.com/other/project.git")
    monkeypatch.setenv("GIT_CHANGELOG_REMOTE", "upstream")
    if not has_remote:
        repo.git("remote", "remove", "origin")
        repo.git("remote", "remove", "upstream")
    repo.tag("1.0.0")
    commit_hash = repo.commit("fix: Resolve a bug\n\nFixes #12.")

    changelog = Changelog(repo.path, remote_url=remote_url, parse_provider_refs=True)

    # Normalization and provider detection apply to the supplied URL.
    expected_url = "https://gitlab.com/myorg/myproject"
    assert changelog.remote_url == expected_url
    assert changelog.commits[0].url == f"{expected_url}/commit/{commit_hash}"
    assert changelog.commits[0].text_refs["issues"][0].url == f"{expected_url}/issues/12"
    assert changelog.versions_dict["1.0.0"].url == f"{expected_url}/tags/1.0.0"
    assert changelog.versions_list[0].compare_url == f"{expected_url}/compare/1.0.0...HEAD"


@pytest.mark.parametrize("remote", [None, "upstream"])
def test_remote_url_discovery(repo: GitRepo, monkeypatch: pytest.MonkeyPatch, remote: str | None) -> None:
    """Preserve remote discovery when no URL override is supplied."""
    monkeypatch.delenv("GIT_CHANGELOG_REMOTE_URL", raising=False)
    repo.git("remote", "add", "upstream", "https://gitlab.com/myorg/myproject.git")
    if remote is None:
        monkeypatch.delenv("GIT_CHANGELOG_REMOTE", raising=False)
        expected_url = "https://github.com/example/example"
    else:
        monkeypatch.setenv("GIT_CHANGELOG_REMOTE", remote)
        expected_url = "https://gitlab.com/myorg/myproject"

    changelog = Changelog(repo.path)

    assert changelog.remote_url == expected_url
    assert changelog.commits[0].url == f"{expected_url}/commit/{repo.first_hash}"


def test_merge_into_unreleased(repo: GitRepo) -> None:
    r"""Test parsing and grouping commits to versions.

    Commit graph:
    main       A---C---E
                \ / \ /
    feat         B   D

    Expected:
    - Unreleased: E D C B A

    Parameters:
        repo: GitRepo to a temporary repository.
    """
    commit_a = repo.first_hash
    repo.branch("feat/1")
    repo.checkout("feat/1")
    commit_b = repo.commit("feat: B")
    repo.checkout("main")
    commit_c = repo.merge("feat/1")
    repo.branch("feat/2")
    repo.checkout("feat/2")
    commit_d = repo.commit("feat: D")
    repo.checkout("main")
    commit_e = repo.merge("feat/2")

    changelog = Changelog(repo.path, convention=AngularConvention)

    assert len(changelog.versions_list) == 1
    version = changelog.versions_list[0]
    _assert_version(
        version,
        expected_tag="",
        expected_prev_tag=None,
        expected_commits=[commit_e, commit_c, commit_d, commit_a, commit_b],
    )


def test_build_changelog_with_pep440_versions(repo: GitRepo) -> None:
    """Test parsing and grouping commits to PEP440 versions.

    Parameters:
        repo: GitRepo to a temporary repository.
    """
    repo.commit("feat: Feature")
    repo.tag("1.0.0")
    repo.commit("fix: Fix")
    repo.tag("1.0.0.post0")
    repo.commit("feat: Feat")
    changelog = Changelog(repo.path, convention=AngularConvention, versioning="pep440")
    assert len(changelog.versions_list) == 3
    assert changelog.versions_list[1].tag == "1.0.0.post0"


def test_ignore_nonsemver_tag(repo: GitRepo) -> None:
    """Test parsing and grouping commits to versions.

    Commit graph:
                 1.0.0
                   |
    main       A-B-C
                 |
               dummy

    Expected:
    - 1.0.0: C B A

    Parameters:
        repo: GitRepo to a temporary repository.
    """
    commit_a = repo.first_hash
    commit_b = repo.commit("fix: B")
    repo.tag("dummy")
    commit_c = repo.commit("feat: C")
    repo.tag("1.0.0")

    changelog = Changelog(repo.path, convention=AngularConvention)

    assert len(changelog.versions_list) == 1
    _assert_version(
        changelog.versions_list[0],
        expected_tag="1.0.0",
        expected_prev_tag=None,
        expected_commits=[commit_c, commit_b, commit_a],
    )


def test_untyped_commits(repo: GitRepo) -> None:
    """Test capture of untyped (i.e. uncategorizable) commits.

    Parameters:
        repo: GitRepo to a temporary repository.
    """
    commit_a = repo.first_hash
    commit_b = repo.commit(
        "this commit is untyped and therefore does not have a section!",
    )
    repo.tag("1.0.0")
    changelog = Changelog(repo.path, convention=AngularConvention)
    assert len(changelog.versions_list) == 1
    (version,) = changelog.versions_list
    assert len(version.sections_list) == 2
    typed_sections = changelog.versions_dict[version.tag].typed_sections
    assert len(typed_sections) == 1
    untyped = changelog.versions_dict[version.tag].untyped_section
    assert untyped is not None
    (typed,) = typed_sections
    assert len(untyped.commits) == 1
    assert len(typed.commits) == 1
    (untyped_commit,) = untyped.commits
    (typed_commit,) = typed.commits
    assert untyped_commit.hash == commit_b
    assert typed_commit.hash == commit_a


def test_include_all_false_excludes_untyped(repo: GitRepo) -> None:
    """Test that untyped commits are excluded from sections when include_all=False (default).

    Parameters:
        repo: GitRepo to a temporary repository.
    """
    repo.commit("feat: Feature A")
    repo.commit("Random commit message without convention")
    repo.commit("fix: Fix B")
    repo.commit("Another random message")
    repo.tag("1.0.0")

    changelog = Changelog(repo.path, convention=AngularConvention, include_all=False)

    assert len(changelog.versions_list) == 1
    version = changelog.versions_list[0]

    # Empty string ("") should NOT be in sections when include_all=False.
    assert "" not in changelog.sections

    # Only conventional commits should be in the rendered sections.
    sections_dict = version.sections_dict
    # Should only have sections for typed commits (feat, fix, and chore from initial commit).
    assert "Features" in sections_dict
    assert "Bug Fixes" in sections_dict
    assert "Chore" in sections_dict

    # The untyped commits are captured but not rendered (empty string not in sections),
    # so they won't appear in the changelog output.


def test_include_all_true_includes_untyped(repo: GitRepo) -> None:
    """Test that untyped commits are included in sections when include_all=True.

    Parameters:
        repo: GitRepo to a temporary repository.
    """
    repo.commit("feat: Feature A")
    commit_b = repo.commit("Random commit message without convention")
    repo.commit("fix: Fix C")
    commit_d = repo.commit("Another random message")
    repo.tag("1.0.0")

    changelog = Changelog(repo.path, convention=AngularConvention, include_all=True)

    assert len(changelog.versions_list) == 1
    version = changelog.versions_list[0]

    # Empty string ("") SHOULD be in sections when include_all=True.
    assert "" in changelog.sections

    # All sections should be present.
    sections_dict = version.sections_dict
    assert "Features" in sections_dict
    assert "Bug Fixes" in sections_dict
    assert "Chore" in sections_dict  # From initial commit
    assert "" in sections_dict  # Untyped section

    # Check that untyped section contains the non-conventional commits.
    untyped_section = sections_dict[""]
    assert len(untyped_section.commits) == 2
    untyped_hashes = [commit.hash for commit in untyped_section.commits]
    assert commit_b in untyped_hashes
    assert commit_d in untyped_hashes


def test_include_all_with_sections_parameter(repo: GitRepo) -> None:
    """Test that include_all works correctly with explicit sections parameter.

    Parameters:
        repo: GitRepo to a temporary repository.
    """
    repo.commit("feat: Feature A")
    commit_b = repo.commit("Random commit message")
    repo.commit("fix: Fix C")
    repo.tag("1.0.0")

    # Specify only feat and fix sections, but with include_all=True.
    changelog = Changelog(
        repo.path,
        convention=AngularConvention,
        sections=["feat", "fix"],
        include_all=True,
    )

    # Empty string should be added at the end.
    assert "" in changelog.sections
    # The specified sections should be present.
    assert "Features" in [s for s in changelog.sections if s]
    assert "Bug Fixes" in [s for s in changelog.sections if s]

    version = changelog.versions_list[0]
    sections_dict = version.sections_dict

    # Untyped section should be present.
    assert "" in sections_dict
    untyped_section = sections_dict[""]
    assert len(untyped_section.commits) == 1
    assert untyped_section.commits[0].hash == commit_b


def test_sections_all_expands_to_all_types(repo: GitRepo) -> None:
    """Test that :all: expands to all available section types for the convention.

    Parameters:
        repo: GitRepo to a temporary repository.
    """
    repo.tag("1.0.0")
    changelog = Changelog(repo.path, convention=AngularConvention, sections=[":all:"])

    # AngularConvention.TYPES contains all available section types.
    expected_sections = list(dict.fromkeys(AngularConvention.TYPES.values()))
    assert changelog.sections == expected_sections


def test_sections_all_with_basic_convention(repo: GitRepo) -> None:
    """Test that :all: works with BasicConvention.

    Parameters:
        repo: GitRepo to a temporary repository.
    """
    repo.tag("1.0.0")
    changelog = Changelog(repo.path, convention=BasicConvention, sections=[":all:"])

    # BasicConvention.TYPES contains all available section types.
    expected_sections = list(BasicConvention.TYPES.values())
    assert changelog.sections == expected_sections


def test_sections_explicit_list_still_works(repo: GitRepo) -> None:
    """Test that explicit section list still works as before.

    Parameters:
        repo: GitRepo to a temporary repository.
    """
    repo.tag("1.0.0")
    changelog = Changelog(
        repo.path,
        convention=AngularConvention,
        sections=["feat", "fix"],
    )

    # Should map to full section names.
    assert changelog.sections == ["Features", "Bug Fixes"]


@pytest.mark.parametrize(
    ("tag", "is_major", "is_minor"),
    [
        ("1.0.0", True, False),
        ("v2.0.0", True, False),
        ("1.2.0", False, True),
        ("v1.2.0", False, True),
        ("0.1.0", False, True),
        ("1.10.0", False, True),
        ("1.2.0-rc.1", False, True),
        ("1.2.0b1", False, True),
        ("1.2.0+build.1", False, True),
        ("1.2.3", False, False),
        ("v1.2.3", False, False),
        ("0.0.1", False, False),
        ("1.2.10", False, False),
        ("", False, False),
        ("not-a-version", False, False),
        ("v", False, False),
        ("1", True, False),
        ("1.2", False, True),
        ("1.0.0rc1", True, False),
        ("1.0.0+build.1", True, False),
        ("1.0.01", False, False),
        ("1.2.dev1", False, True),
        ("1.2.0.1", False, False),
        ("1!2.0", True, False),
        ("1!1.2rc1", False, True),
    ],
)
def test_version_is_major_and_is_minor(tag: str, is_major: bool, is_minor: bool) -> None:
    """Classify the parsed release numbers independently of suffixes.

    Parameters:
        tag: The version tag.
        is_major: Whether the version is expected to be major.
        is_minor: Whether the version is expected to be minor.
    """
    version = Version(tag=tag)

    assert version.is_major is is_major
    assert version.is_minor is is_minor


@pytest.mark.parametrize("previous_tag", ["", "not-a-version", "1.1.8", "9.0.0"])
@pytest.mark.parametrize(
    ("tag", "is_major", "is_minor"), [("2.0.0", True, False), ("1.2.0", False, True), ("1.2.3", False, False)]
)
def test_version_release_type_ignores_predecessor(previous_tag: str, tag: str, is_major: bool, is_minor: bool) -> None:
    """A linked predecessor does not affect classification of the current release numbers."""
    version = Version(tag=tag)
    version.previous_version = Version(tag=previous_tag)

    assert version.is_major is is_major
    assert version.is_minor is is_minor


def test_version_release_type_tracks_mutable_tags() -> None:
    """Recompute the release type when callers update the tag."""
    version = Version(tag="1.2.0")

    assert version.is_minor
    assert not version.is_major

    version.tag = "2.0.0"

    assert version.is_major
    assert not version.is_minor

    version.tag = "2.0.1"

    assert not version.is_major
    assert not version.is_minor


def test_version_constructor_keeps_positional_arguments() -> None:
    """Existing positional arguments keep their meaning with the optional parser keyword."""
    version = Version("1.2.0", None, None, None, "tag-url", "compare-url")

    assert version.tag == "1.2.0"
    assert version.url == "tag-url"
    assert version.compare_url == "compare-url"
    assert version.is_minor


@pytest.mark.parametrize("versioning", ["semver", "pep440"])
def test_version_uses_explicit_parser(versioning: Literal["semver", "pep440"]) -> None:
    """An explicit parser determines which tags are accepted for release classification."""
    parser = parse_semver if versioning == "semver" else parse_pep440
    version = Version(tag="1.2.0rc1", version_parser=parser)

    assert not version.is_major
    assert version.is_minor is (versioning == "pep440")


@pytest.mark.parametrize(
    ("versioning", "previous_tag", "tag", "is_major", "is_minor"),
    [
        ("semver", "1.1.8", "1.2.0-rc.1", False, True),
        ("semver", "1.1.8", "2.3.4", False, False),
        ("semver", "1.1.8", "2.0.0", True, False),
        ("semver", "1.2.0-rc.1", "1.2.0", False, True),
        ("pep440", "1.1.8", "1.2.0rc1", False, True),
        ("pep440", "1.1", "1.2", False, True),
        ("pep440", "1.9", "2", True, False),
        ("pep440", "1!1.1", "1!1.2rc1", False, True),
        ("pep440", "1.2", "1!2.0", True, False),
    ],
)
def test_changelog_release_type(  # noqa: PLR0917
    repo: GitRepo,
    versioning: Literal["semver", "pep440"],
    previous_tag: str,
    tag: str,
    is_major: bool,
    is_minor: bool,
) -> None:
    """Changelog versions classify release numbers using the selected scheme."""
    repo.tag(previous_tag)
    repo.commit("feat: New release")
    repo.tag(tag)

    changelog = Changelog(repo.path, versioning=versioning)
    version = changelog.versions_list[0]

    assert version.previous_version is not None
    assert version.previous_version.tag == previous_tag
    assert version.is_major is is_major
    assert version.is_minor is is_minor


@pytest.mark.parametrize("versioning", ["semver", "pep440"])
@pytest.mark.parametrize(
    ("bump", "is_major", "is_minor"), [("major", True, False), ("minor", False, True), (None, False, False)]
)
def test_changelog_planned_release_type(
    repo: GitRepo,
    versioning: Literal["semver", "pep440"],
    bump: str | None,
    is_major: bool,
    is_minor: bool,
) -> None:
    """Classify planned releases and leave unplanned entries unclassified."""
    repo.tag("1.1.8")
    repo.commit("feat: Unreleased feature")

    changelog = Changelog(repo.path, versioning=versioning, bump=bump)
    version = changelog.versions_list[0]

    assert version.tag == ""
    assert version.is_major is is_major
    assert version.is_minor is is_minor
