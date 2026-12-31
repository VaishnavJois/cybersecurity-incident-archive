# Cybersecurity Incident Archive

Archive of cybersecurity incidents compiled from @DarkWebInformer, @haveibeenpwned, and @BleepingComputer. This repository is a snapshot export dated 31 December 2026, synced from the live archive. The dashboard is at https://vaishnavjois.github.io/cybersecurity-incident-archive/ and loads its data from the `data` folder in this repository. The live archive continues to be checked and updated about every 6 hours, and this repository is synced daily, so incidents added after 31 December 2026 will not appear here until the next sync.

## Counts

- Total incidents: 25,332
- Major incidents: 6,936
- India related incidents: 440
- Sources: 3
- @DarkWebInformer incident count in the archive source record: 13,437, including cross-source merges
- @haveibeenpwned incident count in the archive source record: 1,068
- @BleepingComputer incident count in the archive source record: 11,005, including cross-source merges

Source incident counts add to more than the total because an incident reported by more than one source is archived once and recorded against each source that reported it.

## Coverage

- @DarkWebInformer: 6 September 2023 to 29 December 2026. The account joined in August 2023, and August 2023 had no posts. The first indexed posts are dated 6 September 2023, and the oldest incident is dated 7 September 2023.
- September 2023 to April 2024: full extraction from signed-in X search.
- May 2024 onward: keyword sweep plus a separate India keyword pass in signed-in X search, merged with the DarkWebInformer blog, Mastodon mirror, and Bluesky mirror records already archived.
- @haveibeenpwned: the Have I Been Pwned breach catalog, 1,067 entries, with added dates from 30 November 2013 to 28 December 2026 and breach dates reaching back to 2007.
- @BleepingComputer: added 29 December 2026. Security news articles swept from 7 October 2015 to 29 December 2026, with deals, promotions, advertisements, and how-tos excluded. The oldest BleepingComputer incident in this export is dated 13 October 2015. The sweep added 10,853 incidents not already in the archive, after deduplication against the other two sources.

## Files

- `index.html`: the dashboard. It fetches `data/sources.json` and the incident parts below, so it needs no change when counts change, only when the number of parts changes.
- `data/incidents-0001.jsonl` to `data/incidents-0007.jsonl`: every incident, one JSON object per line, sorted by `reportedAt` ascending, then `id` ascending, split into seven parts for GitHub push size limits. 25,332 lines in total. Concatenate in order to rebuild the full dataset.
- `data/incidents-india.jsonl`: the subset with `indiaRelated` set to true, in the same order. 440 lines.
- `data/incidents-major-0001.jsonl` and `data/incidents-major-0002.jsonl`: the subset with `major` set to true, in the same order, split into two parts for GitHub push size limits. 6,936 lines in total. This replaces the single `data/incidents-major.jsonl` file from the first export, which no longer fits in one push.
- `data/sources.json`: the three tracked sources, archive counts, and the export date.
- `scripts/validate_archive.py`: dependency-free checks for the export, source counts, and derived subsets. GitHub Actions runs it on pushes and pull requests.
- `docs/coverage-report.md`: how the historical backfill was built, route by route, with its limits. It covers the @DarkWebInformer and @haveibeenpwned backfill; the BleepingComputer sweep is summarised under Coverage above.
- `docs/historical-india-list.md`: the historical India related incidents as a readable list, from the backfill before BleepingComputer was added.

## Validation

Run `python3 scripts/validate_archive.py` to check the primary JSONL files, source and archive counts, record ordering and IDs, and the major and India subsets. The same check runs in GitHub Actions for pushes and pull requests.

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
- `sourceHandle`: the tracked source handle or catalog. For Have I Been Pwned records, the incident comes from the HIBP breach catalog and the handle identifies its tracked account.
- `sourceProfileUrl`: profile or site URL for the tracked source, not necessarily the incident's original publication.
- `sourcePostUrl`: direct post URL where one was captured, or null. Null means no direct link was captured. No post URL has been invented.
- `referenceUrl`: incident reference where available, such as a DarkWebInformer article, a BleepingComputer article, a mirror post, or a Have I Been Pwned breach page, or null.
- `alsoReportedBy`: other tracked handles that reported the same incident.
- `archivedAt`: when the record was added to the archive.
- `updatedAt`: when the record was last updated in the archive.

## Status labels

Status labels are preserved as reported and are never upgraded. A relayed claim stays a claim, alleged, or unverified until a source confirms it. Treat `claim`, `alleged`, and `unverified` records as unconfirmed reports, not established facts.

## Completeness

Completeness is bounded, not proven. Known limits:

- X search indexing and visibility filtering can hide posts, so signed-in search cannot prove that every post was returned.
- From May 2024 onward the X sweep used keyword search plus an India keyword pass, not full extraction of every post, so posts matching neither pass can be missing. The blog and mirror records archived earlier cover part of that period, but the blog is a curated subset and the mirrors have gaps.
- The BleepingComputer sweep covered its security news categories and excluded deals, promotions, advertisements, and how-tos. Borderline articles were parked undecided rather than imported, so some security relevant items can be missing, and deduplication against the other sources can merge distinct reports of the same incident into one record.
- Some records have no captured post URL. Their `sourcePostUrl` is null rather than guessed.
- Bundled posts naming several victims were split into separate records where victims were named. Where victims were unnamed, the bundle is one record, and identically named unnamed bundles in the same month can merge into a single row during deduplication, so distinct unnamed posts can collapse.
- India flagging depends on an India signal in the public text. An Indian organisation with no such signal in the post can be missed.
- Paid DarkWebInformer feeds and its API were not imported, older Telegram channels were not bulk fetched, and no paywall was bypassed. Nothing was bought, no leak forum was logged in to, and no leaked data or samples were downloaded.

See `docs/coverage-report.md` for the full backfill method, per-route counts, and caveats.
