# amitsonawane.com

Personal site for Amit Sonawane, served by a Cloudflare Worker with static assets.

- `public/` — the site (single page, hash routes), logos, photos, and workflow downloads. `#flows` lists the 19 growth workflows and `#gtm` is the GTM Engineering section (15 workflows plus a system map). Each workflow is a folder under `public/workflows/<slug>/` with a matching `<slug>.zip`; `gtm-engineering.zip` bundles all fifteen.
- `src/worker.js` — `/api/book` (free audit time request) and `/api/send` (problem + files). Both check Cloudflare Turnstile and email the submission through the `send_email` binding to the verified Email Routing destination.
- Settings: `TURNSTILE_SECRET` is a Worker secret set in the dashboard. The Turnstile site key is in `public/index.html`.

Pushing to `main` deploys through Workers Builds.
