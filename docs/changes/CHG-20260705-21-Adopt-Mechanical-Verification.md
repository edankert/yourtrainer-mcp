---
type: "[[change]]"
id: CHG-20260705-21
title: "Adopt project-os mechanical verification (validator, blocking hooks, pre-commit/CI, review+audit skills)"
status: merged
owner: user:edwin
created: 2026-07-05
updated: 2026-07-05
source: []
commit: ""
pr: ""
impacts: ["docs-system", "tooling", "ci"]
issues: []
features: []
reviewed_by: ""
review_date: ""
review_verdict: ""
related: []
---

# Adopt project-os mechanical verification

## Summary
Synced the "mechanical verification" change set from the canonical project-os template (baseline 77b4d5e → current HEAD). The docs system is now mechanically enforced instead of convention-only:

- **Validator:** new `tools/scripts/validate-docs.py` (+ `validate-docs.sh` wrapper) checks snapshot↔note status drift, counter integrity, dangling frontmatter links, path/file keys, and taxonomy values.
- **Blocking verification gate:** `tools/adapters/claude-code/hooks/verification-gate.py` (new) and updated `verification-gate.sh` / `close-out-check.sh` / `hooks.json` — the close-out gate now blocks instead of advising. The full `tools/adapters/claude-code/` adapter was added to this repo (it previously had none), and `hooks.json` was installed as `.claude/settings.json` (none existed before).
- **Pre-commit + CI backstop:** `tools/scripts/hooks/pre-commit` (installed into `.git/hooks` via new `tools/scripts/install-git-hooks.sh`) runs the validator on every commit; `.github/workflows/validate-docs.yml` runs the same validator in CI as the non-bypassable backstop.
- **New skills:** `tools/skills/independent-review/SKILL.md` and `tools/skills/docs-audit/SKILL.md`. This repo previously had no `tools/skills/` tree, so the manifest skills (README, issue-intake, snapshot-sync, backlog-grooming, close-out, release-prep) were also brought in, plus `tools/scripts/sync-project-os.sh`.
- **Instruction/template updates:** HOOKS.md, QUALITY.md, TESTING.md, SYNCING.md, LIFECYCLE.md, and templates test.md / change.md / SCHEMAS.md (new adequacy/mutation_score and reviewed_by/review_date/review_verdict fields) overwritten from template — all matched the pre-change baseline, so no hand-merges were needed.

## Drift fixed (found by first validator run: 6 errors → 0)
- Note-vs-snapshot status drift, notes stale (snapshot is source of truth and actively maintained): FEAT-0001 backlog→done, FEAT-0002 backlog→in-progress, FEAT-0004 backlog→in-progress, TASK-0045 backlog→done, ISS-0001 triage→fixed. Note frontmatter aligned to snapshot; `updated` bumped.
- FEAT-0003 frontmatter listed `[[TASK-0096]]` as a local task, but this repo's TASK counter is 66 and no such note exists here; TASK-0096 is your-applications.com's "Integrator documentation page" task (FEAT-0025 there, done). Removed the dangling local wikilink from `tasks` and recorded it in `related` as an external cross-repo reference following the snapshot's existing `external: ../your-applications.com/...` convention. Flagged for Edwin to confirm the representation.
- Remaining WARN only: 99 items use legacy `path:` instead of `file:` — left as-is; it is the repo's consistent existing convention and the validator treats it as a warning.

## Why
Downstream adoption of the template's TASK-0014 mechanical-verification wave: agents were documented closing items without passing tests and bypassing advisory gates; the validator plus blocking hooks plus CI make the documented invariants enforceable in every project-os repo, including this one.

## Documentation Coverage (All Types Considered)
- features: not-applicable (tooling/docs-system sync, no product feature)
- tasks: not-applicable (template sync tracked upstream in project-os TASK-0014; no local functional code change)
- issues: not-applicable
- tests: not-applicable (validator is template tooling, verified by running it)
- decisions: not-applicable (decision made upstream in the template repo)
- risks: not-applicable (no new runtime dependency; validator is stdlib-python + bash, dev/CI-only)
- changes: new (this note)
- snapshot: updated (`updated` timestamp, CHG counter last_date/last_seq → 20260705/21; no items.changes section exists in this snapshot — notes are the archive per retention policy)

## Verification
- `bash tools/scripts/validate-docs.sh` → OK, exit 0 (was FAIL, 6 errors).
- `bash tools/scripts/install-git-hooks.sh` → pre-commit installed at `.git/hooks/pre-commit`; commit of this change set passed through the hook (no `--no-verify`).

## Follow-up
- Edwin to confirm the FEAT-0003 `related` external-reference representation for TASK-0096.
- Optional later cleanup: migrate the 99 legacy `path:` keys to `file:` to silence the PATH-ALIAS warning.
