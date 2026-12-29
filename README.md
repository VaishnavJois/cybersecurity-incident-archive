# Cybersecurity Incident Archive

Private archive of cybersecurity incidents compiled from @DarkWebInformer and @haveibeenpwned. This repository is a snapshot export dated 29 December 2026. It is not a public site and it is not updated automatically. The live archive in the Muse space continues to be checked and updated about every 6 hours, so incidents added after 29 December 2026 will not appear here until a new export is made.

## Counts

- Total incidents: 14,456
- Major incidents: 4,121
- India related incidents: 374
- Sources: 2
- @DarkWebInformer incident count in the archive source record: 13,424, including cross-source merges
- @haveibeenpwned incident count in the archive source record: 1,067

Source incident counts can add to more than the total because an incident reported by both sources is archived once and recorded against both.

## Coverage

- @DarkWebInformer: 6 September 2023 to 29 December 2026. The account joined in August 2023, and August 2023 had no posts. The first indexed posts are dated 6 September 2023, and the oldest incident is dated 7 September 2023.
- September 2023 to April 2024: full extraction from signed-in X search.
- May 2024 onward: keyword sweep plus a separate India keyword pass in signed-in X search, merged with the DarkWebInformer blog, Mastodon mirror, and Bluesky mirror records already archived.
- @haveibeenpwned: the Have I Been Pwned breach catalog, 1,067 entries, with added dates from 30 November 2013 to 28 December 2026 and breach dates reaching back to 2007.

## Files

- `data/incidents-0001.jsonl` to `data/incidents-0004.jsonl`: every incident, one JSON object per line, sorted by `reportedAt` ascending, then `id` ascending, split into four parts for GitHub push size limits. 14,456 lines in total. Concatenate in order to rebuild the full dataset.
- `data/incidents-india.jsonl`: the subset with `indiaRelated` set to true, in the same order. 374 lines.
- `data/incidents-major.jsonl`: the subset with `major` set to true, in the same order. 4,121 lines.
- `data/sources.json`: the two tracked sources, archive counts, and the export date.
- `docs/coverage-report.md`: how the historical backfill was built, route by route, with its limits.
- `docs/historical-india-list.md`: the historical India related incidents as a readable list.

## Fields

Each incident object carries the fields exactly as returned by the archive:

- `id`: archive record id.
- `organisation`: organisation or subject named in the report.
- `summary`: short summary of the report, including its claim status wording and extraction notes where relevant.
- `category`: one of `data_breach`, `ransomware`, `takedown`, `forum_breach`, `vulnerability`, or `other`.
- `status`: one of `claim`, `alleged`, `unverified`, `confirmed`, `denied`, `resolved`, or `verified`.
- `scale`: claimed or confirmed scale as text, or null when not stated.
- `country`: country where known, or null.
- `major`: true when the incident meets the major rule, such as a large organisation, bank or financial service, government body, healthcare provider, critical infrastructure, roughly 1 million or more records, a widely used consumer service, major ransomware or extortion, a law enforcement takedown, seizure, arrest or shutdown, a major forum or marketplace breach or shutdown, or a critical actively exploited vulnerability.
- `indiaRelated`: true when the incident mentions India, an Indian company, an India related company, Indian users or data, an Indian government body, an Indian city or state in an incident context, or a `.in` service.
- `indiaReason`: why the incident was flagged as India related, or null.
- `reportedAt`: date the incident was reported, or a date and time when `reportedHasTime` is true. For Have I Been Pwned records this is the date the breach was added to the catalog.
- `reportedHasTime`: true when `reportedAt` includes a time.
- `breachDate`: breach month as `YYYY-MM` where known, mainly for Have I Been Pwned records, or null.
- `sourceHandle`: the tracked handle the record came from.
- `sourceProfileUrl`: profile URL of that handle.
- `sourcePostUrl`: direct post URL where one was captured, or null. Null means no direct link was captured. No post URL has been invented.
- `referenceUrl`: supporting reference link where available, such as a DarkWebInformer article, a mirror post, or a Have I Been Pwned breach page, or null.
- `alsoReportedBy`: other tracked handles that reported the same incident.
- `archivedAt`: when the record was added to the archive.
- `updatedAt`: when the record was last updated in the archive.

## Status labels

Status labels are preserved as reported and are never upgraded. A relayed claim stays a claim, alleged, or unverified until a source confirms it. Treat `claim`, `alleged`, and `unverified` records as unconfirmed reports, not established facts.

## Completeness

Completeness is bounded, not proven. Known limits:

- X search indexing and visibility filtering can hide posts, so signed-in search cannot prove that every post was returned.
- From May 2024 onward the X sweep used keyword search plus an India keyword pass, not full extraction of every post, so posts matching neither pass can be missing. The blog and mirror records archived earlier cover part of that period, but the blog is a curated subset and the mirrors have gaps.
- Some records have no captured post URL. Their `sourcePostUrl` is null rather than guessed.
- Bundled posts naming several victims were split into separate records where victims were named. Where victims were unnamed, the bundle is one record, and identically named unnamed bundles in the same month can merge into a single row during deduplication, so distinct unnamed posts can collapse.
- India flagging depends on an India signal in the public text. An Indian organisation with no such signal in the post can be missed.
- Paid DarkWebInformer feeds and its API were not imported, older Telegram channels were not bulk fetched, and no paywall was bypassed. Nothing was bought, no leak forum was logged in to, and no leaked data or samples were downloaded.

See `docs/coverage-report.md` for the full method, per-route counts, and caveats.
