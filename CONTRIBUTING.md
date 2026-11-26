# Contributing to UniFix

## Golden rules

1. **Names come from `docs/05_data_dictionary.md`.** Models, fields, choices, URL names, templates and CSS classes must match it exactly. To rename or add something, update 05 first, in the same pull request.
2. **Workflow changes start in `docs/03_workflow.md`.** Statuses and transitions are the foundation; flag any change to 03 or 05 with the `foundation` label.
3. **Every change is traceable.** Reference IDs (C-xx, VR-xx, S-xx, CR-xx) in branches, commits and pull requests.
4. **Log it.** What changed goes in `CHANGELOG.md`; why it changed (feedback FB-xx, change request CR-xx) goes in `docs/08_iteration_log.md`; decisions go in `docs/07_decision_log.md`.

## Branches and commits

- `main` always runs.
- Branch per feature: `feature/c05-admin-actions`, `fix/vr06-reopen-window`, `docs/cr09-search-extension`.
- Commit messages start with the ID: `C-05: add verify action and form`.
- Small commits, one logical change each.

## Merging and tags

A sprint branch is merged into `main` and tagged in **one chained command**. The tests run before and after the merge, so any failure stops everything before the tag or the push, and a tag always sits on a tested merge commit in `main` (`docs/07`). Run it only after review, with `verify_docs.py` passing:

```
source .venv/Scripts/activate && git checkout feature/sprint-N && python manage.py test && git checkout main && git merge --no-ff feature/sprint-N -m "Merge feature/sprint-N (CR-xx)" && python manage.py migrate && python manage.py test && git tag -a v0.N-sprintN -m "Sprint N" && git push origin main && git push origin v0.N-sprintN
```

- Checking out `main` to merge (inside this command) is the only branch switch allowed in the main folder. Older versions run only in separate copies (`unifix-demo`, `unifix-s1` … `unifix-s3`), each with its own database and `media/`; never swap database files.
- Only Ahnaf runs this command, never Claude Code.
- `main` and the new tag are pushed by name, never with `--tags`, so `update-1-release` (on `update-1`, for the Update 1 presentation, the one exception) is never pushed again by accident. Never create, move or delete a tag on its own.

## Database

- Every model change gets a new migration (`python manage.py makemigrations`).
- Never edit or delete a migration that has been applied or pushed.
- Never commit `db.sqlite3`, `media/` or `.env`; recreate data with `python manage.py seed_demo`.

## Before opening a pull request

- `python manage.py test` passes.
- `python docs/verify_docs.py` reports no issues.
- New pages checked in the browser with seed data.
- `CHANGELOG.md` updated under "Unreleased".
