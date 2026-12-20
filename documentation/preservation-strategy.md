# Four-year preservation strategy

Keep the canonical repository and Pages site in a personal GitHub account, independent of school email or cloud credit. Retain account recovery materials securely outside the repository. Track an owner, stable release tag, public URL, last-tested date, next six-month review and annual rebuild date.

For each tested stable tag, export a source archive and Git history bundle, exact dependency lock manifests, redistributable native OCI images or their documented rebuild context, static site and public doc downloads, Grafana dashboards, sanitized benchmark/incident exports and captioned demo files. Include architecture/OS/digest and license inventories, a SHA-256 checksum manifest and restoration instructions. Keep private state, secrets, account recovery material and sensitive captures out of public copies. Preserve any genuinely needed private data separately and encrypted.

Keep independent verified copies: personal release storage, an external SSD stored separately from the Mac, and a second independent copy (existing offline storage where available). Ensure a hosted link or cloud billing account is not required to access the offline copies. Verify the checksum after each copy; periodically restore into a clean location rather than trusting archive listings.

| Period | Required work |
|---|---|
| Year 1 | Publish known-good tag when tested; seed independent copies; perform one offline extraction, page load and lab rebuild |
| Year 2 | Test native guest and image availability; refresh link/video checks and tested rollback release |
| Year 3 | Verify ownership recovery and backup media, and rehearse fallback host migration |
| Year 4 | Review license and hosting availability, refresh stable release and clean-room offline rebuild; schedule next four years |

Each six months verify site, links and recordings, including offline playback. Each year rebuild lab from pinned release, review compatibility and free static hosting eligibility, refresh backups, and preserve the previous tested release for rollback.

**Fallback:** after checking free terms and publishing approval, deploy the unchanged site directory (relative assets/links) on another static host, e.g. Cloudflare Pages if its current free tier meets the constraints. Update repository/profile links and optionally redirect from the old public page without requiring paid DNS. If no suitable free host exists, distribute the archived site as a release or file. Extract it, run `python3 -m http.server 8000 --directory site`, and use localhost; archive local captions and MP4 copies separately if permitted. Verify links, data loading, docs and playback without network access. Do not recreate Azure merely to restore a demonstration.
