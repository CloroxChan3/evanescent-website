# Repository layout

| Directory | Owns |
| --- | --- |
| `home/` | React homepage, shadcn and Audiocn components, radio, clip rotation, and frontend tests. |
| `app/` | Django Media and Blog application, migrations, templates, and tests. |
| `edge/` | Loopback nginx fixture and local smoke checks. It does not contain the live VPS configuration. |
| `docs/` | Release approvals, rollback guidance, and the source and asset policy. |

Media and Blog share Django settings, data migrations, and the owner session. Keep changes to those shared contracts in the same commit as their dependents. Blog specific routing, views, templates, and tests stay separate from Media code within the app.


