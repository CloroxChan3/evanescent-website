# Local edge staging

The historical homepage installer declares nginx, apex and www server names, and a static document root. The Blog release README describes preserved Host routing into the shared Media/Blog Django application, with local static serving. Neither artifact establishes the current production listener layout, TLS termination, include order, upstream address or loaded modules. The port numbers here belong to the fixture.

From the candidate root, build home/dist, then run the following in one local shell. Pick an unused staging environment for ports 18480, 18481 and 18443. To exercise proxied application pages, run the synthetic Django instance on 127.0.0.1:18481.

```sh
stage=$(sh edge/prepare-stage.sh)
nginx -p "$stage/" -e stderr -c nginx.conf -t
nginx -p "$stage/" -e stderr -c nginx.conf
python3 edge/check-edge.py "$stage"
nginx -p "$stage/" -e stderr -c nginx.conf -s quit
```

The harness generates a temporary one-day certificate. The cleartext Media redirect preserves the URI, locks the target hostname and returns before any proxy or sign-in view. The fixture intentionally returns 404 for unrelated HTTP hosts. Existing homepage/Blog HTTP handling must be retained when mapping the Media-specific block into the real topology.

The production-built module and stylesheet, avatar, posters and radio tracks load from the homepage origin. The player sets inline style properties for progress and volume. The clip iframe uses https://medal.tv. Social and cross-site navigation are ordinary links. CSP allows that iframe and same-origin media; script execution stays same-origin. The HSTS trial is one day and host-scoped. While browsers retain it, restoring the previous config cannot immediately clear their cached policy.

Review CSP violations in staging browser DevTools. The fixture's report URI returns 204 and discards report bodies. Exercise opening/closing Medal, audio play/seek/resume, avatars, links and both motion preferences. Inspect actual iframe redirects and blocked origins. Before enforcement, review the observed requests, test the same candidate with an enforced header locally, and review the adjusted policy and rollback with Franklin. Roll back enforced CSP to report-only if playback fails. A later rollout requires separate explicit GO, the exact approved candidate, a backup of active includes and static files, validation against the real nginx configuration and preservation of app-owned security/cache headers, existing TLS aliases, certificates and upstreams. Never install this loopback harness as the production configuration.

The app proxy overwrites the client-supplied X-ShareX-Client-IP header with nginx's peer address. The Django upstream must only be reachable through the trusted edge when proxy-IP trust is enabled. If a verified trusted proxy sits ahead of nginx, configure the actual trusted proxy addresses and real-IP handling before enabling that trust. An unchecked forwarded header is unsuitable for per-client throttling.
