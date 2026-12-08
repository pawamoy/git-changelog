# Module containing the commit logic.

from __future__ import annotations

import re
import sys
import warnings
from abc import ABC, abstractmethod
from collections import defaultdict
from contextlib import suppress
from datetime import UTC, datetime
from re import Pattern
from typing import TYPE_CHECKING, Any, ClassVar, SupportsIndex, overload

if sys.version_info < (3, 13):
    from typing_extensions import deprecated
else:
    from warnings import deprecated

if TYPE_CHECKING:
    from collections.abc import Callable, ItemsView, Iterable, Iterator, KeysView, ValuesView

    from git_changelog._internal.providers import ProviderRefParser, Ref
    from git_changelog._internal.versioning import ParsedVersion


def _clean_body(lines: list[str]) -> list[str]:
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return lines


def _is_valid_version(version: str, version_parser: Callable[[str], tuple[ParsedVersion, str]]) -> bool:
    try:
        version_parser(version)
    except ValueError:
        return False
    return True


# YORE: Bump 3: Remove block.
class _Trailers(list[tuple[str, str]]):
    def __init__(self, values: Iterable[tuple[str, str]] | None = None):
        super().__init__(values or ())

    @property
    def _dict(self) -> dict[str, str]:
        return dict(iter(self))

    def __contains__(self, key: str | tuple[str, str]) -> bool:  # ty:ignore[incompatible-method-override]
        if isinstance(key, str):
            warnings.warn(
                "Checking membership of a string in trailers will stop being supported in version 3.",
                DeprecationWarning,
                stacklevel=2,
            )
            return key in (title for title, _ in self)
        return super().__contains__(key)

    @deprecated("Trailers are now a list of 2-tuples.", category=DeprecationWarning, stacklevel=2)
    def items(self) -> ItemsView:
        return self._dict.items()

    @deprecated("Trailers are now a list of 2-tuples.", category=DeprecationWarning, stacklevel=2)
    def keys(self) -> KeysView:
        return self._dict.keys()

    @deprecated("Trailers are now a list of 2-tuples.", category=DeprecationWarning, stacklevel=2)
    def values(self) -> ValuesView:
        return self._dict.values()

    @deprecated("Trailers are now a list of 2-tuples.", category=DeprecationWarning, stacklevel=2)
    def get(self, key: str, default: str | None = None) -> str | None:
        return self._dict.get(key, default)

    @overload
    def __getitem__(self, key: str) -> str: ...

    @overload
    def __getitem__(self, key: SupportsIndex) -> tuple[str, str]: ...

    @overload
    def __getitem__(self, key: slice) -> list[tuple[str, str]]: ...

    def __getitem__(self, key: str | SupportsIndex | slice) -> str | tuple[str, str] | list[tuple[str, str]]:
        if isinstance(key, str):
            warnings.warn(
                "Getting a trailer with a string key will stop being supported in version 3. Instead, use an integer index, or iterate.",
                DeprecationWarning,
                stacklevel=2,
            )
            return self._dict[key]
        return super().__getitem__(key)

    @overload
    def __setitem__(self, key: str, value: str) -> None: ...

    @overload
    def __setitem__(self, key: SupportsIndex, value: tuple[str, str]) -> None: ...

    @overload
    def __setitem__(self, key: slice, value: Iterable[tuple[str, str]]) -> None: ...

    def __setitem__(
        self,
        key: str | SupportsIndex | slice,
        value: str | tuple[str, str] | Iterable[tuple[str, str]],
    ) -> None:
        if isinstance(key, str):
            warnings.warn(
                "Setting a trailer with a string key will stop being supported in version 3. Instead, append a 2-tuple.",
                DeprecationWarning,
                stacklevel=2,
            )
            self.append((key, value))  # ty:ignore[invalid-argument-type]
            return
        super().__setitem__(key, value)  # ty:ignore[no-matching-overload]


class Commit:
    """A class to represent a commit."""

    def __init__(  # noqa: PLR0917
        self,
        commit_hash: str,
        author_name: str = "",
        author_email: str = "",
        author_date: str | datetime = "",
        committer_name: str = "",
        committer_email: str = "",
        committer_date: str | datetime = "",
        refs: str = "",
        subject: str = "",
        body: list[str] | None = None,
        url: str = "",
        *,
        parse_trailers: bool = False,
        parent_hashes: str | list[str] = "",
        commits_map: dict[str, Commit] | None = None,
        version_parser: Callable[[str], tuple[ParsedVersion, str]] | None = None,
    ):
        """Initialization method.

        Parameters:
            commit_hash: The commit hash.
            author_name: The author name.
            author_email: The author email.
            author_date: The authoring date (datetime, UTC timestamp with optional timezone offset).
            committer_name: The committer name.
            committer_email: The committer email.
            committer_date: The committing date (datetime, UTC timestamp with optional timezone offset).
            refs: The commit refs.
            subject: The commit message subject.
            body: The commit message body.
            url: The commit URL.
            parse_trailers: Whether to parse Git trailers.
        """
        if not author_date:
            author_date = datetime.now().astimezone()
        elif isinstance(author_date, str):
            epoch, _, offset = author_date.partition(" ")
            tz = datetime.strptime(offset, "%z").tzinfo if offset else UTC
            author_date = datetime.fromtimestamp(float(epoch), tz=tz)
        if not committer_date:
            committer_date = datetime.now().astimezone()
        elif isinstance(committer_date, str):
            epoch, _, offset = committer_date.partition(" ")
            tz = datetime.strptime(offset, "%z").tzinfo if offset else UTC
            committer_date = datetime.fromtimestamp(float(epoch), tz=tz)

        self.hash: str = commit_hash
        """The commit hash."""
        self.author_name: str = author_name
        """The author name."""
        self.author_email: str = author_email
        """The author email."""
        self.author_date: datetime = author_date
        """The author date."""
        self.committer_name: str = committer_name
        """The committer name."""
        self.committer_email: str = committer_email
        """The committer email."""
        self.committer_date: datetime = committer_date
        """The committer date."""
        self.subject: str = subject
        """The commit subject."""
        self.body: list[str] = _clean_body(body) if body else []
        """The commit body."""
        self.revert_hash: str | None = next(
            (
                match[1]
                for line in self.body
                if (match := re.fullmatch(r"This reverts commit ([0-9a-f]{40}|[0-9a-f]{64})\.", line))
            ),
            None,
        )
        """The hash reverted by this commit, as recorded by `git revert`."""
        self.reverted: bool = False
        """Whether this commit belongs to a canceled revert pair within its version."""
        self.url: str = url
        """The commit URL."""

        tag = ""
        for ref in refs.split(","):
            ref = ref.strip()  # noqa: PLW2901
            if ref.startswith("tag: "):
                ref = ref.replace("tag: ", "")  # noqa: PLW2901
                if version_parser is None or _is_valid_version(ref, version_parser):
                    tag = ref
                    break
        self.tag: str = tag
        """The commit tag."""
        self.version: str = tag
        """The commit version."""

        if isinstance(parent_hashes, str):
            parent_hashes = parent_hashes.split()
        self.parent_hashes = parent_hashes
        """The parent commit hashes."""
        self._commits_map = commits_map

        self.text_refs: dict[str, list[Ref]] = {}
        """The commit text references."""
        self.convention: dict[str, Any] = {}
        """The commit message convention."""
        self.breaking_changes: list[str] = []
        """Breaking change descriptions, populated when a convention is applied."""

        # YORE: Bump 3: Replace `_Trailers()` with `[]` within line.
        self.trailers: list[tuple[str, str]] = _Trailers()
        """The commit trailers."""
        self.body_without_trailers = self.body
        """The commit body without trailers."""

        if parse_trailers:
            self._parse_trailers()

    @property
    def parent_commits(self) -> list[Commit]:
        """Parent commits of this commit."""
        if not self._commits_map:
            return []
        return [
            self._commits_map[parent_hash] for parent_hash in self.parent_hashes if parent_hash in self._commits_map
        ]

    def update_with_convention(self, convention: CommitConvention) -> None:
        """Apply the convention-parsed data to this commit.

        Parameters:
            convention: The convention to use.
        """
        self.convention.update(convention.parse_commit(self))
        self.breaking_changes = convention.parse_breaking_changes(self)
        if self.revert_hash and not self.convention.get("type") and "revert" in convention.TYPES:
            self.convention["type"] = convention.TYPES["revert"]

    def update_with_provider(
        self,
        provider: ProviderRefParser,
        parse_refs: bool = True,  # noqa: FBT001,FBT002
    ) -> None:
        """Apply the provider-parsed data to this commit.

        Parameters:
            provider: The provider to use.
            parse_refs: Whether to parse references for this provider.
        """
        # Set the commit URL based on the provider.
        # FIXME: hardcoded 'commits'
        if "commits" in provider.REF:
            self.url = provider.build_ref_url("commits", {"ref": self.hash})
        else:
            # Use default "commit" URL (could be wrong).
            self.url = f"{provider.url}/{provider.namespace}/{provider.project}/commit/{self.hash}"

        # Build commit text references from its subject and body.
        if parse_refs:
            for ref_type in provider.REF:
                self.text_refs[ref_type] = provider.get_refs(
                    ref_type,
                    "\n".join([self.subject, *self.body]),
                )

            if "issues" in self.text_refs:
                self.text_refs["issues_not_in_subject"] = []
                for issue in self.text_refs["issues"]:
                    if issue.ref not in self.subject:
                        self.text_refs["issues_not_in_subject"].append(issue)

    def _parse_trailers(self) -> None:
        last_blank_line = -1
        for index, line in enumerate(self.body):
            if not line:
                last_blank_line = index
        with suppress(ValueError):
            trailers = self._parse_trailers_block(self.body[last_blank_line + 1 :])
            if trailers:
                self.trailers.extend(trailers)
                self.body_without_trailers = self.body[:last_blank_line]

    def _parse_trailers_block(self, lines: list[str]) -> list[tuple[str, str]]:
        trailers = []
        for line in lines:
            title, value = line.split(": ", 1)
            trailers.append((title, value.strip()))
        return trailers  # Or raise `ValueError` due to split unpacking.


class CommitConvention(ABC):
    """A base class for a convention of commit messages."""

    TYPES: dict[str, str]
    """The commit message types."""
    TYPE_REGEX: Pattern
    """The commit message type regex."""
    BREAK_REGEX: ClassVar[Pattern]
    """The commit message breaking change regex."""
    BREAKING_CHANGE_REGEX: ClassVar[Pattern] = re.compile(r"^BREAKING CHANGE: (?P<description>\S.*)$", re.MULTILINE)
    """The singular, space-separated marker used to extract breaking change descriptions."""
    TRAILER_REGEX: ClassVar[Pattern] = re.compile(r"^[A-Za-z0-9-]+[ \t]*(?::(?!//)[^\r\n]*| #[^\r\n]+)$")
    """The trailer token and value regex, also accepting Conventional Commits reference footers."""
    DEFAULT_RENDER: ClassVar[list[str]]
    """The sections rendered by default."""

    def add_types(self, types: dict[str, str]) -> None:
        """Add or override commit types without changing other convention instances.

        Parameters:
            types: Commit prefixes mapped to changelog section titles.
        """
        self.TYPES = {**self.TYPES, **types}

    @abstractmethod
    def parse_commit(self, commit: Commit) -> dict[str, str | bool]:
        """Parse the commit to extract information.

        Parameters:
            commit: The commit to parse.

        Returns:
            A dictionary containing the parsed data.
        """
        raise NotImplementedError

    def _breaking_change_matches(self, message: str) -> Iterator[re.Match[str]]:
        return self.BREAKING_CHANGE_REGEX.finditer(message)

    def parse_breaking_changes(self, commit: Commit) -> list[str]:
        """Extract breaking change sections, or use the subject of a major commit.

        Sections end at another breaking change marker or the final Git trailer block.
        Markdown code fences protect their contents from section delimiters.
        """
        if not commit.convention.get("is_major"):
            return []

        message = commit.subject + "\n\n" + "\n".join(commit.body)
        matches = {match.start(): match for match in self._breaking_change_matches(message)}
        if not matches:
            return [commit.convention.get("subject", commit.subject)]

        lines = message.splitlines(keepends=True)
        trailer_start = next(index + 1 for index in reversed(range(len(lines))) if not lines[index].strip())
        trailer_lines = [line.rstrip("\r\n") for line in lines[trailer_start:]]
        # Only a final, blank-separated block is metadata; colon-bearing prose remains description text.
        has_trailers = bool(trailer_lines and self.TRAILER_REGEX.match(trailer_lines[0])) and all(
            self.TRAILER_REGEX.match(line) or line.startswith((" ", "\t")) for line in trailer_lines
        )

        sections: list[list[str]] = []
        current: list[str] | None = None
        fence = ""
        offset = 0
        for index, raw_line in enumerate(lines):
            if not fence and has_trailers and index == trailer_start:
                break
            line = raw_line.rstrip("\r\n")
            match = matches.get(offset)
            if not fence and match:
                first_line = match.group("description")
                current = [first_line.strip()]
                sections.append(current)
            elif current is not None:
                current.append(line)

            stripped = line.lstrip()
            if stripped.startswith(("```", "~~~")):
                marker = stripped[:3]
                if fence == marker:
                    fence = ""
                elif not fence:
                    fence = marker
            offset += len(raw_line)

        return ["\n".join(cleaned) for section in sections if (cleaned := _clean_body(section))] or [
            commit.convention.get("subject", commit.subject)
        ]

    @classmethod
    def _format_sections_help(cls) -> str:
        reversed_map = defaultdict(list)
        for section_type, section_title in cls.TYPES.items():
            reversed_map[section_title].append(section_type)
        default_sections = cls.DEFAULT_RENDER
        default = "- " + "\n- ".join(f"{', '.join(reversed_map[title])}: {title}" for title in default_sections)
        additional = "- " + "\n- ".join(
            f"{', '.join(types)}: {title}" for title, types in reversed_map.items() if title not in default_sections
        )
        return re.sub(
            r"\n *",
            "\n",
            f"""
            #### {cls.__name__.replace("Convention", "").strip()}

            *Default sections:*

            {default}

            *Additional sections:*

            {additional}
            """,
        )


class BasicConvention(CommitConvention):
    """Basic commit message convention."""

    TYPES: dict[str, str] = {  # noqa: RUF012
        "add": "Added",
        "fix": "Fixed",
        "change": "Changed",
        "remove": "Removed",
        "merge": "Merged",
        "doc": "Documented",
    }
    """The commit message types."""

    TYPE_REGEX: Pattern = re.compile(rf"^(?P<type>({'|'.join(TYPES.keys())}))", re.IGNORECASE)
    """The commit message type regex."""
    BREAK_REGEX: ClassVar[Pattern] = re.compile(
        r"^break(s|ing changes?)?[ :].+$",
        re.IGNORECASE | re.MULTILINE,
    )
    """The commit message breaking change regex."""
    DEFAULT_RENDER: ClassVar[list[str]] = [
        TYPES["add"],
        TYPES["fix"],
        TYPES["change"],
        TYPES["remove"],
    ]
    """The default sections to render."""

    def add_types(self, types: dict[str, str]) -> None:
        """Add commit types and update the prefix regex."""
        super().add_types(types)
        # Match longer prefixes first so an alias such as 'added' can override 'add'.
        prefixes = sorted(self.TYPES, key=len, reverse=True)
        self.TYPE_REGEX = re.compile(
            rf"^(?P<type>({'|'.join(re.escape(prefix) for prefix in prefixes)}))", re.IGNORECASE
        )

    def parse_commit(self, commit: Commit) -> dict[str, str | bool]:
        """Parse the commit to extract information.

        Parameters:
            commit: The commit to parse.

        Returns:
            A dictionary containing the parsed data.
        """
        commit_type = self.parse_type(commit.subject)
        message = "\n".join([commit.subject, *commit.body])
        is_major = self.is_major(message)
        is_minor = not is_major and self.is_minor(commit_type)
        is_patch = not any((is_major, is_minor))

        return {
            "type": commit_type,
            "is_major": is_major,
            "is_minor": is_minor,
            "is_patch": is_patch,
        }

    def parse_type(self, commit_subject: str) -> str:
        """Parse the type of the commit given its subject.

        Parameters:
            commit_subject: The commit message subject.

        Returns:
            The commit type.
        """
        type_match = self.TYPE_REGEX.match(commit_subject)
        if type_match:
            return self.TYPES.get(type_match.groupdict()["type"].lower(), "")
        return ""

    def is_minor(self, commit_type: str) -> bool:
        """Tell if this commit is worth a minor bump.

        Parameters:
            commit_type: The commit type.

        Returns:
            Whether it's a minor commit.
        """
        return commit_type == self.TYPES["add"]

    def is_major(self, commit_message: str) -> bool:
        """Tell if this commit is worth a major bump.

        Parameters:
            commit_message: The commit message.

        Returns:
            Whether it's a major commit.
        """
        return bool(self.BREAK_REGEX.search(commit_message))


class AngularConvention(CommitConvention):
    """Angular commit message convention."""

    TYPES: dict[str, str] = {  # noqa: RUF012
        "build": "Build",
        "chore": "Chore",
        "ci": "Continuous Integration",
        "deps": "Dependencies",
        "doc": "Docs",
        "docs": "Docs",
        "feat": "Features",
        "fix": "Bug Fixes",
        "perf": "Performance Improvements",
        "ref": "Code Refactoring",
        "refactor": "Code Refactoring",
        "revert": "Reverts",
        "style": "Style",
        "test": "Tests",
        "tests": "Tests",
    }
    """The commit message types."""
    _SUBJECT_PATTERN: ClassVar[str] = r"^(?P<type>({types}))(?:\((?P<scope>.+)\))?: (?P<subject>.+)$"
    SUBJECT_REGEX: Pattern = re.compile(_SUBJECT_PATTERN.format(types="|".join(TYPES)))
    """The commit message subject regex."""
    BREAK_REGEX: ClassVar[Pattern] = re.compile(
        r"^break(s|ing changes?)?[ :].+$",
        re.IGNORECASE | re.MULTILINE,
    )
    """The commit message breaking change regex."""
    DEFAULT_RENDER: ClassVar[list[str]] = [
        TYPES["feat"],
        TYPES["fix"],
        TYPES["revert"],
        TYPES["refactor"],
        TYPES["perf"],
    ]
    """The default sections to render."""

    def add_types(self, types: dict[str, str]) -> None:
        """Add commit types and update the subject regex."""
        super().add_types(types)
        self.SUBJECT_REGEX = re.compile(
            self._SUBJECT_PATTERN.format(types="|".join(re.escape(commit_type) for commit_type in self.TYPES)),
            self.SUBJECT_REGEX.flags,
        )

    def parse_commit(self, commit: Commit) -> dict[str, str | bool]:
        """Parse the commit to extract information.

        Parameters:
            commit: The commit to parse.

        Returns:
            A dictionary containing the parsed data.
        """
        subject = self.parse_subject(commit.subject)
        message = "\n".join([commit.subject, *commit.body])
        is_major = self.is_major(message)
        is_minor = not is_major and self.is_minor(subject["type"])
        is_patch = not any((is_major, is_minor))

        return {
            "type": subject["type"],
            "scope": subject["scope"],
            "subject": subject["subject"],
            "is_major": is_major,
            "is_minor": is_minor,
            "is_patch": is_patch,
        }

    def parse_subject(self, commit_subject: str) -> dict[str, str]:
        """Parse the subject of the commit (`<type>[(scope)]: Subject`).

        Parameters:
            commit_subject: The commit message subject.

        Returns:
            The parsed data.
        """
        subject_match = self.SUBJECT_REGEX.match(commit_subject)
        if subject_match:
            dct = subject_match.groupdict()
            dct["type"] = self.TYPES[dct["type"]]
            return dct
        return {"type": "", "scope": "", "subject": commit_subject}

    def is_minor(self, commit_type: str) -> bool:
        """Tell if this commit is worth a minor bump.

        Parameters:
            commit_type: The commit type.

        Returns:
            Whether it's a minor commit.
        """
        return commit_type == self.TYPES["feat"]

    def is_major(self, commit_message: str) -> bool:
        """Tell if this commit is worth a major bump.

        Parameters:
            commit_message: The commit message.

        Returns:
            Whether it's a major commit.
        """
        return bool(self.BREAK_REGEX.search(commit_message))


class ConventionalCommitConventionV0(AngularConvention):
    """Original Conventional Commit convention, including patch bumps for other commit types."""

    TYPES: dict[str, str] = AngularConvention.TYPES
    """The commit message types."""
    DEFAULT_RENDER: ClassVar[list[str]] = AngularConvention.DEFAULT_RENDER
    """The default sections to render."""
    _SUBJECT_PATTERN: ClassVar[str] = r"^(?P<type>({types}))(?:\((?P<scope>.+)\))?(?P<breaking>!)?: (?P<subject>.+)$"
    SUBJECT_REGEX: Pattern = re.compile(_SUBJECT_PATTERN.format(types="|".join(TYPES)))
    """The commit message subject regex."""

    def parse_commit(self, commit: Commit) -> dict[str, str | bool]:
        """Parse the commit to extract information.

        Parameters:
            commit: The commit to parse.

        Returns:
            A dictionary containing the parsed data.
        """
        subject = self.parse_subject(commit.subject)
        message = "\n".join([commit.subject, *commit.body])
        is_major = self.is_major(message) or subject.get("breaking") == "!"
        is_minor = not is_major and self.is_minor(subject["type"])
        is_patch = not any((is_major, is_minor))

        return {
            "type": subject["type"],
            "scope": subject["scope"],
            "subject": subject["subject"],
            "is_major": is_major,
            "is_minor": is_minor,
            "is_patch": is_patch,
        }


# Keep the unversioned name bound to V0 so existing callers retain their release behavior.
ConventionalCommitConvention = ConventionalCommitConventionV0
"""Alias for the original Conventional Commit convention."""


class ConventionalCommitConventionV1(ConventionalCommitConventionV0):
    """Conventional Commits 1.0.0, with version bumps only for features, fixes, and breaking changes."""

    _SUBJECT_PATTERN: ClassVar[str] = (
        r"^(?P<type>[^\s():!]+)(?:\((?P<scope>[^()\r\n]+)\))?(?P<breaking>!)?: (?P<subject>\S.*)$"
    )
    SUBJECT_REGEX: Pattern = re.compile(_SUBJECT_PATTERN, re.IGNORECASE)
    """The commit subject regex, including custom types and case-insensitive matching."""
    BREAK_REGEX: ClassVar[Pattern] = CommitConvention.BREAKING_CHANGE_REGEX
    """The case-sensitive breaking change footer regex."""
    FOOTER_REGEX: ClassVar[Pattern] = re.compile(r"^(?:BREAKING CHANGE|[\w-]+)(?:: | #).+$")
    """The footer token and separator regex."""

    def parse_subject(self, commit_subject: str) -> dict[str, str]:
        """Parse a Conventional Commits subject and map known types to section titles."""
        subject_match = self.SUBJECT_REGEX.match(commit_subject)
        if subject_match:
            subject = subject_match.groupdict()
            commit_type = subject["type"].lower()
            subject["type"] = self.TYPES.get(commit_type, commit_type)
            return subject
        return {"type": "", "scope": "", "subject": commit_subject}

    def _breaking_change_matches(self, message: str) -> Iterator[re.Match[str]]:
        lines = message.splitlines(keepends=True)
        in_footers = False
        offset = 0
        for index, line in enumerate(lines):
            # The first footer follows a blank line; later footers can follow multiline values.
            if index > 0 and not lines[index - 1].strip() and self.FOOTER_REGEX.match(line):
                in_footers = True
            match = self.BREAK_REGEX.match(message, offset) if in_footers else None
            if match:
                yield match
            offset += len(line)

    def is_major(self, commit_message: str) -> bool:
        """Tell whether the message contains an uppercase breaking change footer."""
        return next(self._breaking_change_matches(commit_message), None) is not None

    def is_patch(self, commit_type: str) -> bool:
        """Tell whether the parsed commit type warrants a patch bump."""
        return commit_type == self.TYPES["fix"]

    def parse_commit(self, commit: Commit) -> dict[str, str | bool]:
        """Parse the commit and select its highest applicable version bump."""
        subject = self.parse_subject(commit.subject)
        # Commit.body has its leading blank lines removed, so restore the subject/body separator.
        message = commit.subject + "\n\n" + "\n".join(commit.body)
        is_major = bool(subject["type"]) and (self.is_major(message) or subject.get("breaking") == "!")
        is_minor = not is_major and self.is_minor(subject["type"])
        is_patch = not any((is_major, is_minor)) and self.is_patch(subject["type"])

        return {
            "type": subject["type"],
            "scope": subject["scope"],
            "subject": subject["subject"],
            "is_major": is_major,
            "is_minor": is_minor,
            "is_patch": is_patch,
        }


class LinuxConvention(BasicConvention):
    """Linux commit message convention."""

    def parse_type(self, commit_subject: str) -> str:
        """Parse the type of the commit given its subject.

        Parameters:
            commit_subject: The commit message subject.

        Returns:
            The commit type.
        """
        # Linux commit message are prefixed by "subsystem: " name.
        if ":" in commit_subject:
            commit_subject = commit_subject.split(":", 1)[1].lstrip()
        return super().parse_type(commit_subject)
