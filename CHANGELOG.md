# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](http://keepachangelog.com/en/1.0.0/)
and this project adheres to [Semantic Versioning](http://semver.org/spec/v2.0.0.html).

<!-- insertion marker -->
## [2.13.1](https://github.com/pawamoy/git-changelog/releases/tag/2.13.1) - 2026-12-21

<small>[Compare with 2.13.0](https://github.com/pawamoy/git-changelog/compare/2.13.0...2.13.1)</small>

### Bug Fixes

- Hide signature when getting logs to avoid parsing errors ([1dbdb7a](https://github.com/pawamoy/git-changelog/commit/1dbdb7a1dca7bf21bd7e1ba1f240756517518bb0) by Timothée Mazzucotelli). [Issue-149](https://github.com/pawamoy/git-changelog/issues/149)

## [2.13.0](https://github.com/pawamoy/git-changelog/releases/tag/2.13.0) - 2026-12-08

<small>[Compare with 2.12.0](https://github.com/pawamoy/git-changelog/compare/2.12.0...2.13.0)</small>

### Features

- Support custom commit types ([20a5a7b](https://github.com/pawamoy/git-changelog/commit/20a5a7b8fffde20d13b52f7668006ce5bf31afe3) by Timothée Mazzucotelli). [Issue-48](https://github.com/pawamoy/git-changelog/issues/48)
- Handle reverted commits ([3a07a9a](https://github.com/pawamoy/git-changelog/commit/3a07a9a7b1d873817feb5e7e5275b3bba7bc2a47) by Timothée Mazzucotelli). [Issue-21](https://github.com/pawamoy/git-changelog/issues/21)
- Expose parsed breaking changes ([25aa1ea](https://github.com/pawamoy/git-changelog/commit/25aa1ea5c0d1601111d7e4e6fa379a7523346d84) by Timothée Mazzucotelli). [Issue-14](https://github.com/pawamoy/git-changelog/issues/14)
- Add support for `ssh://`, `git+ssh://` and `ssh+git://` remote URLs ([5a4f5da](https://github.com/pawamoy/git-changelog/commit/5a4f5da73cdd7f561ac3f80874a3ed0ee6f7aef1) by Patrik Dufresne). [PR-147](https://github.com/pawamoy/git-changelog/pull/147), Signed-off-by: Patrik Dufresne <patrik@ikus-soft.com>

## [2.12.0](https://github.com/pawamoy/git-changelog/releases/tag/2.12.0) - 2026-11-19

<small>[Compare with 2.11.0](https://github.com/pawamoy/git-changelog/compare/2.11.0...2.12.0)</small>

### Features

- Add CLI and configuration options for remote and remote URL ([be6ea3a](https://github.com/pawamoy/git-changelog/commit/be6ea3a4e4c8fba2d4e589452b512d702131f65b) by Goutham). [Issue-77](https://github.com/pawamoy/git-changelog/issues/77), [PR-142](https://github.com/pawamoy/git-changelog/pull/142)

### Bug Fixes

- Improve major/minor version detection in `Version` ([8286c8e](https://github.com/pawamoy/git-changelog/commit/8286c8ed3d3cdd522fc753093c1da0295031375c) by Goutham). [PR-144](https://github.com/pawamoy/git-changelog/pull/144), Co-authored-by: Timothée Mazzucotelli <dev@pawamoy.fr>

## [2.11.0](https://github.com/pawamoy/git-changelog/releases/tag/2.11.0) - 2026-11-09

<small>[Compare with 2.10.0](https://github.com/pawamoy/git-changelog/compare/2.10.0...2.11.0)</small>

### Build

- Drop support for Python 3.10 ([4a74b7d](https://github.com/pawamoy/git-changelog/commit/4a74b7d3363f37b8cd96285ebbf183ea1c7fc043) by Timothée Mazzucotelli).

### Features

- Provide v1 of Conventional Commit ([1323df7](https://github.com/pawamoy/git-changelog/commit/1323df799f0c0b42ba18a269b940de6ad6bea648) by Timothée Mazzucotelli). [Follow-up-of-PR-109](https://github.com/pawamoy/git-changelog/pull/109), Co-authored-by: Stefan Hackenberg <Stefan.Hackenberg@infineon.com>
- Add Forgejo provider ([915cfbd](https://github.com/pawamoy/git-changelog/commit/915cfbdb3fed8440e2dc6816b6b6ce2b4588614a) by Patrik Dufresne). [PR-132](https://github.com/pawamoy/git-changelog/pull/132), Signed-off-by: Patrik Dufresne <patrik@ikus-soft.com>

### Bug Fixes

- Handle `v` prefix when searching latest version in changelog ([647bf7c](https://github.com/pawamoy/git-changelog/commit/647bf7c829b0842291cec01e98e3bac5f0174878) by Timothée Mazzucotelli). [Issue-140](https://github.com/pawamoy/git-changelog/issues/140)
- Exit 1 with error message when `--bumped-version` is passed and nothing is bumped ([dbcb3c5](https://github.com/pawamoy/git-changelog/commit/dbcb3c5e31ebd8b81d5dd5157a54e1b3f9a0f022) by Timothée Mazzucotelli). [Issue-135](https://github.com/pawamoy/git-changelog/issues/135), [Follow-up-of-PR-136](https://github.com/pawamoy/git-changelog/pull/136), [PR-137](https://github.com/pawamoy/git-changelog/pull/137), Signed-off-by: Patrik Dufresne <patrik@ikus-soft.com>, Co-authored-by: Patrik Dufresne <patrik@ikus-soft.com>
- Dedup trailing line after in-place insertion ([e5dfd2e](https://github.com/pawamoy/git-changelog/commit/e5dfd2e63090d187eada60cfe5dd19030296b087) by Patrik Dufresne). [Issue-131](https://github.com/pawamoy/git-changelog/issues/131), [PR-134](https://github.com/pawamoy/git-changelog/pull/134), Signed-off-by: Patrik Dufresne <patrik@ikus-soft.com>

## [2.10.0](https://github.com/pawamoy/git-changelog/releases/tag/2.10.0) - 2026-09-26

<small>[Compare with 2.9.7](https://github.com/pawamoy/git-changelog/compare/2.9.7...2.10.0)</small>

### Features

- Add `--latest-version` flag to print latest version found in the changelog ([6730328](https://github.com/pawamoy/git-changelog/commit/6730328c830082f47c50c64e8150f776520a017b) by Timothée Mazzucotelli).
- Add `rpmbuld` template ([de83c48](https://github.com/pawamoy/git-changelog/commit/de83c48f6452114df6294275d715d98dba9619f3) by Patrik Dufresne). [PR-130](https://github.com/pawamoy/git-changelog/pull/130), Signed-off-by: Patrik Dufresne <patrik@ikus-soft.com>

## [2.9.7](https://github.com/pawamoy/git-changelog/releases/tag/2.9.7) - 2026-08-20

<small>[Compare with 2.9.6](https://github.com/pawamoy/git-changelog/compare/2.9.6...2.9.7)</small>

### Bug Fixes

- Create file if it doesn't exist when in-place is true ([0f05430](https://github.com/pawamoy/git-changelog/commit/0f05430fa2b7b52f4eaede8eda30a3fda34fa390) by Timothée Mazzucotelli). [Issue-127](https://github.com/pawamoy/git-changelog/issues/127)

## [2.9.6](https://github.com/pawamoy/git-changelog/releases/tag/2.9.6) - 2026-08-07

<small>[Compare with 2.9.5](https://github.com/pawamoy/git-changelog/compare/2.9.5...2.9.6)</small>

### Bug Fixes

- Add Debian version fallback when no previous tag exists ([9747723](https://github.com/pawamoy/git-changelog/commit/97477233babd71d3ccc2972d74ecd132ed018728) by Patrik Dufresne). [PR-126](https://github.com/pawamoy/git-changelog/pull/126)

## [2.9.5](https://github.com/pawamoy/git-changelog/releases/tag/2.9.5) - 2026-07-29

<small>[Compare with 2.9.4](https://github.com/pawamoy/git-changelog/compare/2.9.4...2.9.5)</small>

### Bug Fixes

- Adjust `debian_distribution` values ([b61d0e1](https://github.com/pawamoy/git-changelog/commit/b61d0e17bb0378ab566825acba472221de8922e6) by Patrik Dufresne). [PR-125](https://github.com/pawamoy/git-changelog/pull/125), Signed-off-by: Patrik Dufresne <patrik@ikus-soft.com>

## [2.9.4](https://github.com/pawamoy/git-changelog/releases/tag/2.9.4) - 2026-04-29

<small>[Compare with 2.9.3](https://github.com/pawamoy/git-changelog/compare/2.9.3...2.9.4)</small>

### Bug Fixes

- Don't use marker line when getting release notes ([dab074b](https://github.com/pawamoy/git-changelog/commit/dab074bd9c8b358dc0921f7c6366ca4c911e59fc) by Timothée Mazzucotelli). [Issue-122](https://github.com/pawamoy/git-changelog/issues/122)

## [2.9.3](https://github.com/pawamoy/git-changelog/releases/tag/2.9.3) - 2026-03-26

<small>[Compare with 2.9.2](https://github.com/pawamoy/git-changelog/compare/2.9.2...2.9.3)</small>

### Bug Fixes

- Change Debian template to wrap long commit message ([4f44a92](https://github.com/pawamoy/git-changelog/commit/4f44a928a5652388f251874cc16babffcda02d87) by Patrik Dufresne). Signed-off-by: Patrik Dufresne <patrik@ikus-soft.com>, [Issue-121](https://github.com/pawamoy/git-changelog/pull/121)

## [2.9.2](https://github.com/pawamoy/git-changelog/releases/tag/2.9.2) - 2026-03-20

<small>[Compare with 2.9.1](https://github.com/pawamoy/git-changelog/compare/2.9.1...2.9.2)</small>

### Bug Fixes

- Add Linux convention as choice in CLI ([1bee765](https://github.com/pawamoy/git-changelog/commit/1bee765b5e3ec75b2fa98f97cd07a4ed97ed2a5b) by Timothée Mazzucotelli). [Issue-120](https://github.com/pawamoy/git-changelog/issues/120)

## [2.9.1](https://github.com/pawamoy/git-changelog/releases/tag/2.9.1) - 2026-03-17

<small>[Compare with 2.9.0](https://github.com/pawamoy/git-changelog/compare/2.9.0...2.9.1)</small>

### Bug Fixes

- Change Debian version regex to be more permissive ([2e2fd9c](https://github.com/pawamoy/git-changelog/commit/2e2fd9c4956207137f958651e0d39b3fed08efc3) by Patrik Dufresne). [PR-119](https://github.com/pawamoy/git-changelog/pull/119), Signed-off-by: Patrik Dufresne <patrik@ikus-soft.com>

## [2.9.0](https://github.com/pawamoy/git-changelog/releases/tag/2.9.0) - 2026-03-13

<small>[Compare with 2.8.1](https://github.com/pawamoy/git-changelog/compare/2.8.1...2.9.0)</small>

### Features

- Add Linux commit message convention ([4e19299](https://github.com/pawamoy/git-changelog/commit/4e192992f704d0320f431b71895f0ae267c498fb) by Patrik Dufresne). [Issue-116](https://github.com/pawamoy/git-changelog/issues/116), [PR-118](https://github.com/pawamoy/git-changelog/pull/118)

## [2.8.1](https://github.com/pawamoy/git-changelog/releases/tag/2.8.1) - 2026-03-12

<small>[Compare with 2.8.0](https://github.com/pawamoy/git-changelog/compare/2.8.0...2.8.1)</small>

### Bug Fixes

- Correctly use default version-regex and marker-line when printing release notes ([86b6811](https://github.com/pawamoy/git-changelog/commit/86b6811ca464128e4598e6d101578835c53abfc0) by Timothée Mazzucotelli).

## [2.8.0](https://github.com/pawamoy/git-changelog/releases/tag/2.8.0) - 2026-03-12

<small>[Compare with 2.7.1](https://github.com/pawamoy/git-changelog/compare/2.7.1...2.8.0)</small>

### Features

- Add Debian changelog template ([c990e7a](https://github.com/pawamoy/git-changelog/commit/c990e7a79740e426455cab5c4df94537d986f2c1) by Patrik Dufresne).
- Add special marker-line `:prepend:` ([214cbb8](https://github.com/pawamoy/git-changelog/commit/214cbb86adf766cbb26c78159fce4dc0cc8fb775) by Patrik Dufresne).

### Bug Fixes

- Keep timezone information from Git commit ([5b2763a](https://github.com/pawamoy/git-changelog/commit/5b2763af34a34c2c345d4728c31a13f2a8fcf096) by Patrik Dufresne). [Issue-117](https://github.com/pawamoy/git-changelog/issues/117)

## [2.7.1](https://github.com/pawamoy/git-changelog/releases/tag/2.7.1) - 2026-01-30

<small>[Compare with 2.7.0](https://github.com/pawamoy/git-changelog/compare/2.7.0...2.7.1)</small>

### Build

- Depend on packaging 26 ([8fef14d](https://github.com/pawamoy/git-changelog/commit/8fef14d5c20b11d7e74d753e293afa25c25122f5) by Timothée Mazzucotelli).

### Bug Fixes

- Don't crash on packaging 26 ([97f58fa](https://github.com/pawamoy/git-changelog/commit/97f58fa154834a7cf6dcffab39b84c22259f6941) by Timothée Mazzucotelli).
- Remove duplicate section keys ([27f185a](https://github.com/pawamoy/git-changelog/commit/27f185ac2a8fdb954ae5748d6ba791e42acd35d4) by Werner Robitza). [PR-111](https://github.com/pawamoy/git-changelog/pull/111)

### Code Refactoring

- Stop using deprecated `_version` attribute on `packaging.Version` instances ([7bfaa86](https://github.com/pawamoy/git-changelog/commit/7bfaa863e622397345573d499f7c69b880b6cddf) by Timothée Mazzucotelli).

## [2.7.0](https://github.com/pawamoy/git-changelog/releases/tag/2.7.0) - 2025-11-21

<small>[Compare with 2.6.3](https://github.com/pawamoy/git-changelog/compare/2.6.3...2.7.0)</small>

### Features

- Add `--include-all` option to include non-conventional commits ([15bcad7](https://github.com/pawamoy/git-changelog/commit/15bcad73cc328ef7572515f599826fcf9bb2f4ad) by Werner Robitza). [PR-107](https://github.com/pawamoy/git-changelog/pull/107), Co-Authored-By: Claude <noreply@anthropic.com>, Co-authored-by: Timothée Mazzucotelli <dev@pawamoy.fr>
- Add `:all:` special value for `--sections` option ([4ba1293](https://github.com/pawamoy/git-changelog/commit/4ba12931e60561fa7be58afa31a175ccfb8bf9eb) by Werner Robitza). [Discussion-98](https://github.com/pawamoy/git-changelog/discussions/98), [PR-106](https://github.com/pawamoy/git-changelog/pull/106)

### Code Refactoring

- Always specify encoding when reading/writing files ([8d3aacb](https://github.com/pawamoy/git-changelog/commit/8d3aacbc4e35be961727e68955cc434279369907) by Timothée Mazzucotelli).

## [2.6.3](https://github.com/pawamoy/git-changelog/releases/tag/2.6.3) - 2025-09-18

<small>[Compare with 2.6.2](https://github.com/pawamoy/git-changelog/compare/2.6.2...2.6.3)</small>

### Bug Fixes

- Use UTF-8 encoding in all text-mode `open()` calls ([982377c](https://github.com/pawamoy/git-changelog/commit/982377c1997d05b7d2d5ac5fbc2a29abafdbf23c) by Bartosz Sławecki). [PR-105](https://github.com/pawamoy/git-changelog/pull/105)

## [2.6.2](https://github.com/pawamoy/git-changelog/releases/tag/2.6.2) - 2025-09-03

<small>[Compare with 2.6.1](https://github.com/pawamoy/git-changelog/compare/2.6.1...2.6.2)</small>

### Dependencies

- Replace appdirs (deprecated) by platformdirs ([12623b4](https://github.com/pawamoy/git-changelog/commit/12623b4e99c00f3905b59064b6ffadf1bbd3a720) by Timothée Mazzucotelli).
- Upgrade lower bounds of Jinja2 and semver to 3.0 ([169d7bf](https://github.com/pawamoy/git-changelog/commit/169d7bf50771023b4db0a1c64f266077e505f1fa) by Timothée Mazzucotelli).

### Code Refactoring

- Update entry point to avoid deprecation warning ([e7ca136](https://github.com/pawamoy/git-changelog/commit/e7ca136e7effa47b1e4bdee1b5a1e9f6768c477a) by fgagarin). [PR-104](https://github.com/pawamoy/git-changelog/pull/104)

## [2.6.1](https://github.com/pawamoy/git-changelog/releases/tag/2.6.1) - 2025-09-01

<small>[Compare with 2.6.0](https://github.com/pawamoy/git-changelog/compare/2.6.0...2.6.1)</small>

### Deprecations

- Symbols must now be imported from the top-level `git_changelog` module. All submodules are deprecated.

### Code Refactoring

- Re-expose API in the top-level module, sync docs ([093721c](https://github.com/pawamoy/git-changelog/commit/093721c62687b7c9f01bd304b2e826d5b4a514f2) by Timothée Mazzucotelli).
- Move modules under internal folder ([06e7282](https://github.com/pawamoy/git-changelog/commit/06e7282d56c915b74e0ffb34faba00cd774ae7b6) by Timothée Mazzucotelli).

## [2.6.0](https://github.com/pawamoy/git-changelog/releases/tag/2.6.0) - 2025-09-01

<small>[Compare with 2.5.3](https://github.com/pawamoy/git-changelog/compare/2.5.3...2.6.0)</small>

### Features

- Add `--bumped-version` CLI option to print the computed new version ([abaf28a](https://github.com/pawamoy/git-changelog/commit/abaf28afe1d89cf4cfaa53add5b1948711b6a987) by fgagarin). [PR-103](https://github.com/pawamoy/git-changelog/pull/103), Co-authored-by: Timothée Mazzucotelli <dev@pawamoy.fr>

## [2.5.3](https://github.com/pawamoy/git-changelog/releases/tag/2.5.3) - 2024-11-26

<small>[Compare with 2.5.2](https://github.com/pawamoy/git-changelog/compare/2.5.2...2.5.3)</small>

### Build

- Drop support for Python 3.8 ([ff2b8bb](https://github.com/pawamoy/git-changelog/commit/86b6f8ffe9afcf83d6d69e8697daf870e94e325d) by Timothée Mazzucotelli).

### Bug Fixes

- Support multiple trailers with same title ([0ef65f9](https://github.com/pawamoy/git-changelog/commit/0ef65f9c286a63ed704dde597201cdbcd3034586) by Timothée Mazzucotelli). [Issue-68](https://github.com/pawamoy/git-changelog/issues/68)
- Restore "untyped section" feature ([fe041fa](https://github.com/pawamoy/git-changelog/commit/fe041fa44647ee6553262f50c25db3f8282f65f4) by Autumn Jolitz). [Issue-88](https://github.com/pawamoy/git-changelog/issues/88), [PR-89](https://github.com/pawamoy/git-changelog/pull/89), Co-authored-by: Autumn Jolitz <autumn@aible.com>

## [2.5.2](https://github.com/pawamoy/git-changelog/releases/tag/2.5.2) - 2024-04-04

<small>[Compare with 2.5.1](https://github.com/pawamoy/git-changelog/compare/2.5.1...2.5.2)</small>

### Bug Fixes

- Fix bumping initial version ([37a3b62](https://github.com/pawamoy/git-changelog/commit/37a3b62e23c010ee0c7283c8870d6625e97cd8d1) by Timothée Mazzucotelli). [Issue-82](https://github.com/pawamoy/git-changelog/issues/82)

## [2.5.1](https://github.com/pawamoy/git-changelog/releases/tag/2.5.1) - 2024-04-02

<small>[Compare with 2.5.0](https://github.com/pawamoy/git-changelog/compare/2.5.0...2.5.1)</small>

### Dependencies

- Declare dependency to packaging ([29c4fa8](https://github.com/pawamoy/git-changelog/commit/29c4fa8d377f60e7dda302864f030a11d7481645) by Timothée Mazzucotelli).

## [2.5.0](https://github.com/pawamoy/git-changelog/releases/tag/2.5.0) - 2024-04-02

<small>[Compare with 2.4.1](https://github.com/pawamoy/git-changelog/compare/2.4.1...2.5.0)</small>

### Features

- Add CLI and configuration option `-n`, `--versioning` to select versioning scheme ([f9c91f1](https://github.com/pawamoy/git-changelog/commit/f9c91f1c58ba647de133e09ee4f0645816d5e603) by Timothée Mazzucotelli).
- Implement SemVer and PEP 440 versioning schemes ([f7c8bfa](https://github.com/pawamoy/git-changelog/commit/f7c8bfa2d29358718e2d22f213f93bb1b99d9e05) by Timothée Mazzucotelli).
- Support for additional template variables ([58a4d88](https://github.com/pawamoy/git-changelog/commit/58a4d885f1e7a20542e7eb00e5912c30df33c717) by Christian Meffert). [Issue-17](https://github.com/pawamoy/git-changelog/issues/17), [PR-73](https://github.com/pawamoy/git-changelog/pull/73), Co-authored-by: Timothée Mazzucotelli <dev@pawamoy.fr>

### Bug Fixes

- Deduplicate commits for unreleased version with merged branches ([b61199f](https://github.com/pawamoy/git-changelog/commit/b61199ff7a06e8614754baadf18ba31cda810d6a) by Christian Meffert). [PR-76](https://github.com/pawamoy/git-changelog/pull/76)
- Handle no remote gracefully ([92f6f94](https://github.com/pawamoy/git-changelog/commit/92f6f945dafb18350f42e64a1c07cbbf0b4c6b05) by Christian Meffert). [Issue-24](https://github.com/pawamoy/git-changelog/issues/24), [PR-75](https://github.com/pawamoy/git-changelog/pull/75)

### Code Refactoring

- Ignore tags that are not valid given versioning scheme ([5fdc68a](https://github.com/pawamoy/git-changelog/commit/5fdc68ae0c1ecb10d223744da154a0dc34821bb9) by Timothée Mazzucotelli). Co-authored-by: Christian Meffert <chme@users.noreply.github.com>

## [2.4.1](https://github.com/pawamoy/git-changelog/releases/tag/2.4.1) - 2024-03-14

<small>[Compare with 2.4.0](https://github.com/pawamoy/git-changelog/compare/2.4.0...2.4.1)</small>

### Bug Fixes

- Assign commits to versions following their commit graph (follow SemVer) ([f191ed7](https://github.com/pawamoy/git-changelog/commit/f191ed7c05029674e52c8ada55e0d9e861c320cc) by Christian Meffert). [Issue-70](https://github.com/pawamoy/git-changelog/issues/70), [Issue-42](https://github.com/pawamoy/git-changelog/issues/42), [PR-72](https://github.com/pawamoy/git-changelog/pull/72), Co-authored-by: Timothée Mazzucotelli <dev@pawamoy.fr>
- Ignore bump on new Git repo without unreleased commits ([438968c](https://github.com/pawamoy/git-changelog/commit/438968c711da86bc7398246deb8679e534d67453) by Christian Meffert). [PR-71](https://github.com/pawamoy/git-changelog/pull/71)
- Use provided version when creating first changelog entry ([dd264cc](https://github.com/pawamoy/git-changelog/commit/dd264cc9f8c530371b33c1e5d3b5083839659bd9) by Christian Meffert). [PR-69](https://github.com/pawamoy/git-changelog/pull/69)

## [2.4.0](https://github.com/pawamoy/git-changelog/releases/tag/2.4.0) - 2023-11-04

<small>[Compare with 2.3.2](https://github.com/pawamoy/git-changelog/compare/2.3.2...2.4.0)</small>

### Features

- Add option to enable/disable "ZeroVer" behavior ([7d0c259](https://github.com/pawamoy/git-changelog/commit/7d0c259f2ec4c5666d15a3616de8765f52fb282c) by Mark Minakov). [Issue #57](https://github.com/pawamoy/git-changelog/issues/57), [PR #58](https://github.com/pawamoy/git-changelog/pull/58), Co-authored-by: Timothée Mazzucotelli <pawamoy@pm.me>
- Add `-F,--filter-commits` to filter by revision-range ([e016965](https://github.com/pawamoy/git-changelog/commit/e0169654c917497ce88966fca1baf47d0a4586f7) by Pedro Brochado). [Issue #63](https://github.com/pawamoy/git-changelog/issues/63), [Issue #16](https://github.com/pawamoy/git-changelog/issues/16), [PR #64](https://github.com/pawamoy/git-changelog/pull/64), Co-authored-by: Timothée Mazzucotelli <pawamoy@pm.me>

### Bug Fixes

- Always output release notes to stdout ([1e44bca](https://github.com/pawamoy/git-changelog/commit/1e44bcaf82da9c5be4e853bf504fcd8faae06a3d) by Timothée Mazzucotelli). [Issue #65](https://github.com/pawamoy/git-changelog/issues/65)

## [2.3.2](https://github.com/pawamoy/git-changelog/releases/tag/2.3.2) - 2023-10-25

<small>[Compare with 2.3.1](https://github.com/pawamoy/git-changelog/compare/2.3.1...2.3.2)</small>

### Dependencies

- Use tomli instead of toml on Python less than 3.11 ([37f7cf1](https://github.com/pawamoy/git-changelog/commit/37f7cf1766944223e5ad2bc51fe7f48539aa1729) by Timothée Mazzucotelli).

## [2.3.1](https://github.com/pawamoy/git-changelog/releases/tag/2.3.1) - 2023-10-10

<small>[Compare with 2.3.0](https://github.com/pawamoy/git-changelog/compare/2.3.0...2.3.1)</small>

### Bug Fixes

- Remove any credentials from remote URLs, not just GitHub tokens ([5d07e91](https://github.com/pawamoy/git-changelog/commit/5d07e91c0ce1a8d21ace984ed1481f72da78b175) by Timothée Mazzucotelli). [Issue #61](https://github.com/pawamoy/git-changelog/issues/61)

## [2.3.0](https://github.com/pawamoy/git-changelog/releases/tag/2.3.0) - 2023-10-08

<small>[Compare with 2.2.0](https://github.com/pawamoy/git-changelog/compare/2.2.0...2.3.0)</small>

### Deprecations

- CLI argument `--bump-latest` and API parameter `bump_latest`
    are deprecated in favor of `--bump=auto` and `bump="auto"`
    argument and parameter, respectively.
    See ["Understand the relationship with SemVer"](usage.md#understand-the-relationship-with-semver).

### Features

- Add configuration files ([b527ccf](https://github.com/pawamoy/git-changelog/commit/b527ccf0939a1186254eb3b7003768c9594d0e63) by Oscar Esteban). [Issue #54](https://github.com/pawamoy/git-changelog/issues/54), [PR #55](https://github.com/pawamoy/git-changelog/pull/55), Co-authored-by: Timothée Mazzucotelli <pawamoy@pm.me>
- Add bump option (CLI, library) allowing to specify an exact version to bump to, as well as `auto`, `major`, `minor` or `patch` ([2c0dbb8](https://github.com/pawamoy/git-changelog/commit/2c0dbb84ab4dc7d24f301bbc8a1c25358eca5c36) by Théo Goudout). [Issue #38](https://github.com/pawamoy/git-changelog/issues/38), [PR #41](https://github.com/pawamoy/git-changelog/pull/41), Co-authored-by: Timothée Mazzucotelli <pawamoy@pm.me>
- Add provider CLI option ([908531b](https://github.com/pawamoy/git-changelog/commit/908531b514c92cc0a37b352330450fc070a28821) by Théo Goudout). [Issue #37](https://github.com/pawamoy/git-changelog/issues/37), [PR #40](https://github.com/pawamoy/git-changelog/pull/40), Co-authored-by: Timothée Mazzucotelli <pawamoy@pm.me>

## [2.2.0](https://github.com/pawamoy/git-changelog/releases/tag/2.2.0) - 2023-08-17

<small>[Compare with 2.1.0](https://github.com/pawamoy/git-changelog/compare/2.1.0...2.2.0)</small>

### Features

- Add option to omit empty versions from output ([b91f777](https://github.com/pawamoy/git-changelog/commit/b91f7775317feb79ebd2214c3e3c5e5251449d4d) by Sven Axelsson). [PR #52](https://github.com/pawamoy/git-changelog/pull/52)

### Code Refactoring

- Remove broken Atom commit convention ([2f33180](https://github.com/pawamoy/git-changelog/commit/2f331801134a2519a1d3704a02061b1f297e0f09) by Timothée Mazzucotelli).

## [2.1.0](https://github.com/pawamoy/git-changelog/releases/tag/2.1.0) - 2023-08-04

<small>[Compare with 2.0.0](https://github.com/pawamoy/git-changelog/compare/2.0.0...2.1.0)</small>

### Features

- Add Bitbucket provider ([5d793e5](https://github.com/pawamoy/git-changelog/commit/5d793e540be4fe5a648742c285c0762c111537ee) by Sven Axelsson).

### Code Refactoring

- Stop using deprecated `datetime.utcfromtimestamp` (Python 3.12) ([1f3ed5d](https://github.com/pawamoy/git-changelog/commit/1f3ed5da94e2a7c8938645977e6a7a0ffde7f713) by Sven Axelsson).

## [2.0.0](https://github.com/pawamoy/git-changelog/releases/tag/2.0.0) - 2023-07-03

<small>[Compare with 1.0.1](https://github.com/pawamoy/git-changelog/compare/1.0.1...2.0.0)</small>

### Breaking Changes

- Drop support for Python 3.7

### Features

- Add option to output release notes ([483745a](https://github.com/pawamoy/git-changelog/commit/483745a62078891682df6affd29e6cbfd7fdbe9e) by Timothée Mazzucotelli). [Issue #49](https://github.com/pawamoy/git-changelog/issues/49)

### Bug Fixes

- Remove GitHub tokens from remote URL ([187e26e](https://github.com/pawamoy/git-changelog/commit/187e26e8f1001c86d99689f5f15713a66d3f99ed) by Timothée Mazzucotelli). [Issue #50](https://github.com/pawamoy/git-changelog/issues/50)

### Code Refactoring

- Show default for every CLI option ([f015830](https://github.com/pawamoy/git-changelog/commit/f0158308a2196373c708b42271373f538ba6f53f) by Timothée Mazzucotelli).
- Remove Python 3.7 related code ([3295812](https://github.com/pawamoy/git-changelog/commit/32958129189e5c11573246f20e6900246da09997) by Timothée Mazzucotelli).

## [1.0.1](https://github.com/pawamoy/git-changelog/releases/tag/1.0.1) - 2023-05-10

<small>[Compare with 1.0.0](https://github.com/pawamoy/git-changelog/compare/1.0.0...1.0.1)</small>

### Bug Fixes

- Check if the latest version tag is already part of the changelog ([1fad8a8](https://github.com/pawamoy/git-changelog/commit/1fad8a82b2b6b79e6c989e0f236cc6d11d701ae6) by Kevin Squire).
- Include `v` prefix in default version regular expression ([a50d6a2](https://github.com/pawamoy/git-changelog/commit/a50d6a2b05ea699302b44705e994d84e30d6f489) by Kevin Squire).

## [1.0.0](https://github.com/pawamoy/git-changelog/releases/tag/1.0.0) - 2023-02-04

<small>[Compare with 0.6.0](https://github.com/pawamoy/git-changelog/compare/0.6.0...1.0.0)</small>

### Breaking changes

This version brings a lot of new features, so I took this opportunity
to break things, allowing to clean things up, and to bump to version 1.0.0.

- New version is not automatically guessed anymore (by bumping latest version).
    Enable it again with the `--bump-latest` CLI option.
- Provider-specific references are not parsed by default anymore.
    Parse them again with the `--parse-refs` CLI option.
- The commit convention cannot be passed with the `-s` CLI option anymore.
    This option is now used for declaring sections. Use `-c` instead.
    See [usage](https://pawamoy.github.io/git-changelog/usage/).
- Rename Python objects by replacing occurrences of "style" by "convention" everywhere.

### Features

Lots of new features! Usage is documented here: https://pawamoy.github.io/git-changelog/usage/.

- Support updating changelog in-place ([18029cd](https://github.com/pawamoy/git-changelog/commit/18029cd4982fd350d966bfd40dfda1c2a7c8ba78) by Timothée Mazzucotelli). [Issue #15](https://github.com/pawamoy/git-changelog/issues/15)
- Better handle single, initial versions ([4c6ecf5](https://github.com/pawamoy/git-changelog/commit/4c6ecf582d17b7efe1266f402adbeee8ce7dc0a4) by Timothée Mazzucotelli).
- Use current directory by default ([d50d0b1](https://github.com/pawamoy/git-changelog/commit/d50d0b18b2e7f3319542231b3882377c9850e373) by Timothée Mazzucotelli).
- Allow choosing whether to guess new version by bumping latest ([85c04fd](https://github.com/pawamoy/git-changelog/commit/85c04fd0e4eac883c032d3ef5c9c8d86035d1636) by Timothée Mazzucotelli).
- Support Git trailers, render them in Keep A Changelog template ([cdf17c0](https://github.com/pawamoy/git-changelog/commit/cdf17c0302d4beaf933e237e2d838a2b8546688d) by Timothée Mazzucotelli).
- Disable parsing of provider-specific references by default, allow enabling it ([cf41a97](https://github.com/pawamoy/git-changelog/commit/cf41a97d3aefabc3d97160e540417fa6d276b25f) by Timothée Mazzucotelli).

### Bug Fixes

- Clean up body to fix parsing trailers ([1183c25](https://github.com/pawamoy/git-changelog/commit/1183c259c9b16eea2043a930f7ff775e058c9733) by Timothée Mazzucotelli).
- Fix building commit body ([f76bf32](https://github.com/pawamoy/git-changelog/commit/f76bf3205ab4e696ec9907e95517817e6c04af70) by Timothée Mazzucotelli).
- Fix spacing in keepachangelog templates ([cf5117a](https://github.com/pawamoy/git-changelog/commit/cf5117a27fc28503a12bc133c5ed663628b02740) by Timothée Mazzucotelli).
- Don't crash when trying to parse the latest tag as SemVer ([e90aa2b](https://github.com/pawamoy/git-changelog/commit/e90aa2be1c94fa792f26b82e0db86b10924a8c83) by Timothée Mazzucotelli).
- Keep a Changelog template: don't capitalize commit summary ([87348ed](https://github.com/pawamoy/git-changelog/commit/87348ed1503b043d6bfae2e113c09f7c9c166501) by Timothée Mazzucotelli).
- Keep a Changelog template: respect sections order (don't sort) ([f645e62](https://github.com/pawamoy/git-changelog/commit/f645e62bf49ed61601ba095715f9098b6935ad2f) by Timothée Mazzucotelli).
- Use `importlib.metadata` instead of `pkg_resources` to get current version ([79109d0](https://github.com/pawamoy/git-changelog/commit/79109d0f4e55f821bb8c8299477c7d0693435445) by Timothée Mazzucotelli).

### Code Refactoring

- Allow passing sections with `-s` CLI option (removed from commit convention option) ([a1ae778](https://github.com/pawamoy/git-changelog/commit/a1ae778322d53ecd90ffd2e7e7a085482597855d) by Timothée Mazzucotelli).
- Rename 'style' to 'convention' everywhere ([c454481](https://github.com/pawamoy/git-changelog/commit/c4544816349cfa44644416abd1fa852ed861d779) by Timothée Mazzucotelli).
- Rename `inplace` variable to `in_place` ([7a271ef](https://github.com/pawamoy/git-changelog/commit/7a271ef7d2f889c852685fbba68e1738240c4df6) by Timothée Mazzucotelli).
- Refactor CLI: all flags default to false ([9616bdd](https://github.com/pawamoy/git-changelog/commit/9616bddcf154f2088f34e431f2887614c6a46960) by Timothée Mazzucotelli).
- Refactor CLI for better library usage ([43ec5d1](https://github.com/pawamoy/git-changelog/commit/43ec5d1ce4bbe4fe60d31948365609e5e2111045) by Timothée Mazzucotelli).
- Make changelog methods private ([0b4bbc0](https://github.com/pawamoy/git-changelog/commit/0b4bbc03292fadca4b22e3835718f7165c8e76e0) by Timothée Mazzucotelli).
- Expose `Changelog` and `Commit` from `git_changelog` ([d3dca05](https://github.com/pawamoy/git-changelog/commit/d3dca0582cb64ffe04f42cddfbca0a7e9a8e2fc3) by Timothée Mazzucotelli).
- Detect more commit types (Karma/Angular), rework section titles ([f751736](https://github.com/pawamoy/git-changelog/commit/f75173681bbdd22b7da1928f2e5369018bf56313) by Timothée Mazzucotelli).
- Allow passing datetimes, UTC timestamps as strings, or nothing when creating commit ([34460ab](https://github.com/pawamoy/git-changelog/commit/34460ab79b95754343874701d8287064b8280402) by Timothée Mazzucotelli).
- Build body before instantiating commit ([37de53f](https://github.com/pawamoy/git-changelog/commit/37de53f022a2cfd9f2b9a4f50e56bd1c0cb1c580) by Timothée Mazzucotelli).

## [0.6.0](https://github.com/pawamoy/git-changelog/releases/tag/0.6.0) - 2022-10-26

<small>[Compare with 0.5.0](https://github.com/pawamoy/git-changelog/compare/0.5.0...0.6.0)</small>

### Features

- Add GIT_CHANGELOG_REMOTE variable ([9b9b3fc](https://github.com/pawamoy/git-changelog/commit/9b9b3fc172be4909b47e2bf97d74e6ec68fab882) by Lukáš Zapletal). [PR #35](https://github.com/pawamoy/git-changelog/issues/35)

## [0.5.0](https://github.com/pawamoy/git-changelog/releases/tag/0.5.0) - 2021-11-14

<small>[Compare with 0.4.2](https://github.com/pawamoy/git-changelog/compare/0.4.2...0.5.0)</small>

### Dependencies

- Accept Jinja2 3.x ([9ef3259](https://github.com/pawamoy/git-changelog/commit/9ef3259bd9bce7a654c4e35c731619df37adaa21) by Timothée Mazzucotelli).

### Features

- Allow to choose conventional style from CLI ([aafa779](https://github.com/pawamoy/git-changelog/commit/aafa7793ec02af8b443576262af4e244901787dc) by Ivan Gonzalez). [PR #32](https://github.com/pawamoy/git-changelog/pull/32)
- Add ConventionalCommit commit type ([3becce8](https://github.com/pawamoy/git-changelog/commit/3becce8d344a3985905b0af916e9bcc426760426) by Kevin Squire). [PR #30](https://github.com/pawamoy/git-changelog/pull/30)

### Bug Fixes

- Properly bump SemVer version ([ecc7dd4](https://github.com/pawamoy/git-changelog/commit/ecc7dd430719c90b289acf7f29adb0b82e193fa8) by Kevin Squire). References: [#31](https://github.com/pawamoy/git-changelog/issues/31)
- Fix typo in keepachangelog template ([fa9b434](https://github.com/pawamoy/git-changelog/commit/fa9b4349c1a954a3029e5b35ac306a22fc08babe) by Alexander Schleifer). [PR #28](https://github.com/pawamoy/git-changelog/pull/28)

### Code Refactoring

- Use SemVer to bump version more reliably ([b68a565](https://github.com/pawamoy/git-changelog/commit/b68a565fce51f8d0e94f0f67c98dea30e421dd8f) by Timothée Mazzucotelli).

## [0.4.2](https://github.com/pawamoy/git-changelog/releases/tag/0.4.2) - 2021-01-06

<small>[Compare with 0.4.1](https://github.com/pawamoy/git-changelog/compare/0.4.1...0.4.2)</small>

### Bug Fixes

- Handle prerelease tags better ([4bcc451](https://github.com/pawamoy/git-changelog/commit/4bcc451059bf2e7763a4033b09894a438270b8db) by Timothée Mazzucotelli).

## [0.4.1](https://github.com/pawamoy/git-changelog/releases/tag/0.4.1) - 2020-12-21

<small>[Compare with 0.4.0](https://github.com/pawamoy/git-changelog/compare/0.4.0...0.4.1)</small>

### Bug Fixes

- Fix wrong version being printed ([0ec050f](https://github.com/pawamoy/git-changelog/commit/0ec050f513f8524dc3c65734fbda64c47c42fdbc) by Timothée Mazzucotelli).

## [0.4.0](https://github.com/pawamoy/git-changelog/releases/tag/0.4.0) - 2020-05-21

<small>[Compare with 0.3.0](https://github.com/pawamoy/git-changelog/compare/0.3.0...0.4.0)</small>

### Bug Fixes

- Use actual url for references ([46a8790](https://github.com/pawamoy/git-changelog/commit/46a87907eaa4bdf48c9c5e581cd0a9877145f262) by Timothée Mazzucotelli).
- Use style subject if possible ([7f2c3ad](https://github.com/pawamoy/git-changelog/commit/7f2c3ad43bd9c3cd22e725529b8178663d26e905) by Timothée Mazzucotelli).
- Correctly handle nested subgroups for gitlab repos ([8ca990b](https://github.com/pawamoy/git-changelog/commit/8ca990b8b3a49ca4d21efb30b9888efaa506eead) by Timothée Mazzucotelli).
- Fix bumping versions starting with "v" ([44e7644](https://github.com/pawamoy/git-changelog/commit/44e7644477b1cfe0c0aced748ce1c21af0cf8aca) by Timothée Mazzucotelli).

### Code Refactoring

- Move styles into new commit module to avoid cyclic dependencies ([d90bd15](https://github.com/pawamoy/git-changelog/commit/d90bd154ae13666ddca08682a1f2f0dae3e30852) by Timothée Mazzucotelli).

### Features

- Improve changelog rendering ([e9dd3f4](https://github.com/pawamoy/git-changelog/commit/e9dd3f42b3bc30816dafbfce39c489521d44f994) by Timothée Mazzucotelli).
    - Use today's date for current version
    - Move "compare" link below the heading (better table of contents in documentation)
    - Improve "compare" links to handle first and current version
    - Use selected commit types to render sections
- Add default commit types to render variable ([173392a](https://github.com/pawamoy/git-changelog/commit/173392a60a15ae888fe400ca94f35a37a9a90d85) by Timothée Mazzucotelli).
- Always use today's date for unreleased version ([1c34fa8](https://github.com/pawamoy/git-changelog/commit/1c34fa86ff3f875e63fa9f8390c6a8324e37e3d4) by Timothée Mazzucotelli).

## [0.3.0](https://github.com/pawamoy/git-changelog/releases/tag/0.3.0) - 2020-03-31

<small>[Compare with 0.2.0](https://github.com/pawamoy/git-changelog/compare/0.2.0...0.3.0)</small>

### Bug Fixes

- Fix `is_minor` method for version ([6d08978](https://github.com/pawamoy/git-changelog/commit/6d089785f692d4a21349c9eaa117641a481ba398) by Loïc Viennois).
- Fix `parse_refs` method for `ProviderRefParser` ([dc51589](https://github.com/pawamoy/git-changelog/commit/dc515898fef7dd47cde749c7dd690f607f5cf10c) by Loïc Viennois).
- Correctly detect major version, for both angular style and basic style ([7385e19](https://github.com/pawamoy/git-changelog/commit/7385e1952848e79a18a599119debf4bd75a2ecb7) by Loïc Viennois).

### Code Refactoring

- Add type hints to all classes and methods ([95276ef](https://github.com/pawamoy/git-changelog/commit/95276ef0b600575813ecaca30b582c2067f6439c) by Loïc Viennois).

### Features

- Update template `keepachangelog` ([ce76ed6](https://github.com/pawamoy/git-changelog/commit/ce76ed6bb8d92eb4b44513cf1cac9d34a5ef658f)) by RainChen:
    - Capitalize commit subject
    - Show author name for each commit
    - Sort commits by date
    - Unique commit subjects

## [0.2.0](https://github.com/pawamoy/git-changelog/releases/tag/0.2.0) - 2019-11-24

<small>[Compare with 0.1.1](https://github.com/pawamoy/git-changelog/compare/0.1.1...0.2.0)</small>

Drop support for Python < 3.6.

Use [poetry](https://github.com/sdispater/poetry) to manage the project!

### Fixed

- Fix detection of feature (is_minor) for angular style ([4fbf0ee](https://github.com/pawamoy/git-changelog/commit/4fbf0ee4ae582c1925e80b885bb4da42b69ecc09)).

## [0.1.1](https://github.com/pawamoy/git-changelog/tags/0.1.1) - 2018-06-27

<small>[Compare with 0.1.0](https://github.com/pawamoy/git-changelog/compare/0.1.0...0.1.1)</small>

### Fixed

- Fix build with MANIFEST.in, add license file ([013fb69](https://github.com/pawamoy/git-changelog/commit/013fb691826924d6f71b4159a8fa650e40324db3)).

### Misc

- Improve readability ([5e590f6](https://github.com/pawamoy/git-changelog/commit/5e590f6ac62b23e608a507e08123efba3b0f7e0d)).

## [0.1.0](https://github.com/pawamoy/git-changelog/tags/0.1.0) - 2018-06-27

<small>[Compare with first commit](https://github.com/pawamoy/git-changelog/compare/83845fe8d7deb85a2e093fe68a4b6a48b6d8e446...0.1.0)</small>


### Added
- Add github/github regexes ([584fd73](https://github.com/pawamoy/git-changelog/commit/584fd73ec88ac51abbf8555d8f78b7144529e6b3)).


### Fixed
- Fix patch bump ([8470e69](https://github.com/pawamoy/git-changelog/commit/8470e695128d9892296acdd31c404d85add68983)).
- Fix refs parsing ([8c77cb7](https://github.com/pawamoy/git-changelog/commit/8c77cb736971473837384a8238c3c53886d77c75)).

### Misc

- Continue packaging (#6) ([a29af2c](https://github.com/pawamoy/git-changelog/commit/a29af2cf990edf950b55a46ebea164ab068c9aec)).
- Finish packaging (#6) ([e92b492](https://github.com/pawamoy/git-changelog/commit/e92b4923a60d561c38150331dac9cd2e3ba6c130)).
- Implement reference parsing ([a9b4a89](https://github.com/pawamoy/git-changelog/commit/a9b4a89cd2737056166feb7a46da971549f1ffed)).
- Improve angular template, improve style/refs system ([5b87d48](https://github.com/pawamoy/git-changelog/commit/5b87d48acdf3aa0f5cc2731f48e372c4065d9f9b)).
- Initial commit ([83845fe](https://github.com/pawamoy/git-changelog/commit/83845fe8d7deb85a2e093fe68a4b6a48b6d8e446)).
- Package code (#6) ([1219eaf](https://github.com/pawamoy/git-changelog/commit/1219eafd02521f6f6ab942a02b7a7aee3d664143)).
- Update changelog for version 0.1.0 ([14edcaf](https://github.com/pawamoy/git-changelog/commit/14edcaf078d02c42abf1692664c620c509df88a0)).
- Update changelog for version 0.1.0 ([610633d](https://github.com/pawamoy/git-changelog/commit/610633da8a569e7f2966f1675a30aca651563e0b)).
- Update changelog for version 0.1.0 ([2eaaa2e](https://github.com/pawamoy/git-changelog/commit/2eaaa2e76fc35d111517ecd0a15daf65e705723c)).
- Work in progress ([27a60e8](https://github.com/pawamoy/git-changelog/commit/27a60e80e9a8308b88942311184346b1bfa4b0a8)).
