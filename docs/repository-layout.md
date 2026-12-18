# Repository layout

| Directory | Owns |
| --- | --- |
| `home/` | React homepage, shadcn and Audiocn components, radio, clip rotation, and frontend tests. |
| `app/` | Django Media and Blog application, migrations, templates, and tests. |
| `edge/` | Loopback nginx fixture and local smoke checks. It does not contain the live VPS configuration. |
| `docs/` | Release approvals, rollback guidance, and the source and asset policy. |

Media and Blog share Django settings, data migrations, and the owner session. Keep changes to those shared contracts in the same commit as their dependents. Blog-specific routing, views, templates, and tests stay separate from Media code within the app.

Stage only the files or hunks that belong to a change. Inspect `git diff --cached --stat` and `git diff --cached --check` before committing. Include the focused tests with the behavior they cover; put unrelated docs, formatting, and infrastructure changes in their own commits. Use the commit body for decisions that aren't apparent from the diff. Use code comments for constraints the next maintainer might otherwise miss.

The import commits are present-day snapshots. The [changelog](../CHANGELOG.md) records earlier releases without inventing historical commits.
