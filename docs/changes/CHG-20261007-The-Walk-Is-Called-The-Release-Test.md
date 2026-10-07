---
type: "[[change]]"
id: CHG-20261007-The-Walk-Is-Called-The-Release-Test
title: "The template sync renames the walk to the release test, and the test runner skips a retired test"
status: merged
owner: user:edwin
created: 2026-10-07
updated: 2026-10-07
source: ["Edwin 2026-10-07: 'sync the template accross all projects'"]
commit: "the sync of project-os 681675d..e9b7744"
pr: ""
impacts: ["tools/scripts/release-test.py", "tools/scripts/release-test-tags.py", "tools/scripts/run-tests.py", "tools/skills/release-test-procedure/SKILL.md", "tools/skills/release-test-prep/SKILL.md", "docs/__templates__/release-test.md", "CLAUDE.md", ".project-os-sync"]
issues: []
features: []
reviewed_by: ""
review_date: ""
review_verdict: ""
related: []
---

# The walk is called the release test

## Summary

The commands for preparing a release for hand testing have new names here. This repository now carries the project-os template as of `e9b7744`. The template renamed "the walk" to "the release test" (project-os-dev ADR-0050), and its scripts, templates and skill were renamed with it. The same sync brings a test runner fix (project-os-dev ISS-0105): the pre-push hook no longer runs the command of a test marked `retired`.

## Impact

- **Commands**: `tools/scripts/walk-sheet.py` is now `tools/scripts/release-test.py`, and `walk-tags.py` is now `release-test-tags.py`. The validator reports an old name as an OLD-NAME error that names the new one.
- **Skills**: `walk-procedure` is now `release-test-procedure`, and `release-test-prep` is new. `CLAUDE.md` lists both, and the old generated copies under `.claude/skills/` and `.agents/skills/` are deleted.
- **Templates**: `docs/__templates__/walk.md` is now `release-test.md`, and `what-changed.md` is new.
- **Ledgers**: no ledger needed a change.
- **Test runner**: a test at `status: retired` is skipped, even under `--filter`.

## Documentation Coverage (All Types Considered)

- features: not-applicable
- requirements: not-applicable
- tasks: not-applicable (a template sync)
- issues: not-applicable
- tests: not-applicable
- workflows: not-applicable
- decisions: not-applicable (the rename is upstream's ADR-0050)
- risks: not-applicable (no new dependency, variable, path outside the template, or credential)
- changes: new
- snapshot: not-applicable
