# Versioning and releases

The first commit is an honest import of the current source, not a reconstructed history. The changelog carries the pre-Git history. If older source archives are imported later, label them for what they are and preserve their checksums; do not invent commits or release tags for unverified builds.

1. Keep one private monorepo. Use main for reviewed source and short-lived branches for changes. One change per pull request unless the changes must ship together.
2. Record the affected sites, acceptance checks, actual tests, and linked changelog entry in the pull request. A tag identifies a reviewed commit; a deployment record separately identifies the tested artifact and its checksum.
3. For production, produce and test an exact candidate in isolated staging, review the change, document remaining risk and rollback, then wait for an explicit GO. A push, merge, hook or tag does not deploy.
4. Back up the affected artifacts and config, validate the actual environment and switch only the approved target. Smoke-test from outside the server. Revert to the preceding release if the smoke checks fail.
5. Keep a release record with the date, commit/tag, artifact checksum, scope, tests, unresolved checks and outcome. Keep credentials, backups and operational paths in private operational storage, not in Git.

Current deployment baseline: homepage RC3; Media and Blog RC2. The initial Git commit is a sanitized source baseline, not the exact production bundle.
