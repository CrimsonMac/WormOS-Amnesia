# Development

How work on WormOS is done: the rules every change follows, where things
are written down, and how several people can work at the same time
without losing work. Building and testing are covered in
[building.md](building.md); releases in [releasing.md](releasing.md).

## Where things are written down

| Document | What it holds |
|---|---|
| [README.md](../README.md) | Landing page: highlights, downloads, tour |
| [guide.md](guide.md) | User guide: how to use every feature |
| [building.md](building.md) | Requirements, build, tests, CI, layout, recipes |
| [internals.md](internals.md) | How every part works inside |
| [decisions.md](decisions.md) | Design decisions, with dates and reasons |
| [history.md](history.md) | What each release changed, found and passed |
| [known-issues.md](known-issues.md) | Open problems, untested areas, planned work |
| [lessons.md](lessons.md) | Pitfalls met while building and testing |
| [releasing.md](releasing.md) | Release procedure for WormOS and Amnesia |
| [legal.md](legal.md) | Licences |
| `CHANGES.md` (repository root) | Work in progress since the last release |

## Rules for every change

1. **Document everything in the same change.** A commit that changes
   behaviour also updates the documents it affects:
   - user-facing behaviour: [guide.md](guide.md);
   - how it works: [internals.md](internals.md);
   - builds, tests or CI: [building.md](building.md);
   - a new decision or a changed one: [decisions.md](decisions.md);
   - a bug found or fixed, or something left open:
     [known-issues.md](known-issues.md);
   - a pitfall others would hit again: [lessons.md](lessons.md);
   - headline features and version references: README.md;
   - always a line in `CHANGES.md`: what was done, why, how it was tested,
     and what is left.

   At release time the `CHANGES.md` entries move into
   [history.md](history.md) and the file starts empty again.
2. **Commit and push often.** Use short imperative subjects ("Add X",
   "Fix Y") with a body explaining why when it is not obvious.
3. **Raise the recipe's `release=`** for every package whose files change,
   or installed systems keep the old package.
4. **Test in QEMU**, never on the build host. Use targeted tests for small
   changes and the full suites for major releases (see
   [releasing.md](releasing.md)).
5. **New libraries in C code** must be added to `ci.yml` and `codeql.yml`
   too, and checked with `podman run debian:testing` and
   `scripts/ci-build.sh`.
6. **Never commit secrets:** the signing keys live in `~/.config/wormos/`.
7. **Generic first:** a mechanism any edition could use goes into WormOS;
   only Amnesia-specific work goes into the Amnesia repository.

## Working in parallel

More than one person (or checkout) may work on the repository at once.
To avoid duplicated or lost work:

- **Claim before starting.** Add an entry under "In progress" in
  `CHANGES.md` naming the area (files, recipes, tests) and the goal, then
  commit and push it. Remove or move it to "Done" when finished.
- **Pull before starting and before pushing** (`git pull --rebase`). Keep
  commits small so rebases stay easy.
- **Never work on the same files** as another open claim. When areas
  overlap, agree first or wait.
- **Builds share state.** `build/`, `out/` and `sources/` are per
  checkout. Two builds in the same checkout at once break each other
  (wbuild shares wrapper files), and editing a build script while a build
  runs breaks that build. Use separate checkouts for parallel builds.
- **Releases are made by one person at a time**: a release changes
  versions, the package repository and the tags, so claim it in
  `CHANGES.md` first.
- **Never publish the package repository while someone's test fetches
  the index**, and never replace an already published package with
  different bytes under the same version.

## Repository layout

See [building.md](building.md#layout). In short: `src/` holds WormOS's own
programs, `recipes/` the package recipes, `scripts/` the build and release
scripts, `tests/` the QEMU test suites, `tools/` the package tools,
`kernel/` the kernel configuration and patches, `toolchain/` the
cross-toolchain, `keys/` the public keys, `docs/` the documentation.
