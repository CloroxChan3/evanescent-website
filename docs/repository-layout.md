# Repository layout

| Folder | What's in it |
| --- | --- |
| `home/` | React homepage, city-pop radio, clip rotation, and frontend tests. |
| `app/` | Django code for Media, the Blog, the Discord dashboard, and case and appeal review. |
| `edge/` | Local nginx preview and smoke tests. This isn't the VPS configuration. |
| `docs/` | Notes on how the site works, release history links, and the function index. |

Media and Blog share an owner login and database. The public Blog can't reach editor routes. The Discord dashboard uses the same owner sign-in and MFA as the rest of Media. On the VPS, the bot service routes stay on the private proxy. The code that runs inside Discord is in the [bot repository](https://github.com/CloroxChan3/Evanescent-bot).

Start with [how the site works](how-the-site-works.md), or go straight to the [function index](functions/README.md). For local setup, see [homepage](../home/README.md), [Media](../app/README.md), [Blog](../app/BLOG-README.md), and [proxy](../edge/README.md). The [changelog](../CHANGELOG.md) starts at the first launch.
