# Repository layout

| Folder | What’s in it |
| --- | --- |
| `home/` | The React homepage, radio, clip rotation, and frontend tests. |
| `app/` | Media and Blog, built on Django. |
| `edge/` | Local nginx staging and smoke checks. This isn’t the VPS configuration. |
| `docs/` | Project documentation. |

Media and Blog share a Django app, migrations, and the owner login. Blog routes, views, templates, and tests have their own files.

Start with the [homepage setup](../home/README.md), [Media setup](../app/README.md), [Blog notes](../app/BLOG-README.md), or [local proxy setup](../edge/README.md). For the launch history, see the [changelog](../CHANGELOG.md).
