Nova v0.3.1 — Recovery Release
================================

Summary
-------

v0.3.1 is a recovery release created to preserve the working Nova v0.3 tree after a damaged historical commit/tag `v0.3.0` was discovered.

What happened
-------------

- `v0.3.0` exists as a tag pointing to a commit with an effectively empty tree.
- The working v0.3 code was preserved in a local stash (`stash@{0}`) and has now been committed on branch `v0.3.1-recovered` and tagged `v0.3.1`.

Repository state
----------------

- `v0.3.0` — original (broken) tag (preserved for forensic history)
- `v0.3.1` — annotated tag pointing to the recovered/stable commit
- `v0.3.1-recovered` — branch with the recovery commit

Next steps for release managers
-------------------------------

- Review the `v0.3.1-recovered` branch and tag locally.
- Push `v0.3.1` and `v0.3.1-recovered` to the remote when ready.
- Optionally create a `release/v0.3` branch (if you prefer that naming) that points to the `v0.3.1` commit.

Notes
-----

The stash was intentionally preserved. No historical commits were rewritten — this preserves forensic traceability.
