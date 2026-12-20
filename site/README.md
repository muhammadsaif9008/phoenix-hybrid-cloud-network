# Publishing and maintaining the portfolio

Run `make site-data site-docs` to refresh the public copies, then `make preview-site`. These helpers do not modify the canonical evidence. The Pages workflow builds from `site/`; enable **GitHub Actions** as the source under **Settings → Pages** and run **Publish Phoenix portfolio** if it has not deployed.

- Measured inputs come from `evidence/benchmarks/results.json` and `results.csv`. The site prefers JSON and falls back to CSV. Published measurements are from Docker on a Linux x86-64 VM (not MacBook, not Azure).
- For each approved recording keep captioned video and WebVTT in `assets/` and set `title`, `label` (Recorded and Local/Azure as appropriate), `src` and `captions` in `js/config.js`. No videos are currently published.
- `make test-site` uses Node.js 20+ and no dependency install. Offline, serve the extracted site over localhost so the browser can fetch data files.
