# Cybersecurity Incident Archive

Archive of cybersecurity incidents compiled from @DarkWebInformer, @haveibeenpwned, @BleepingComputer, and @TheHackersNews. This repository is a snapshot export dated 1 January 2027, synced from the live archive. The dashboard is at https://vaishnavjois.github.io/cybersecurity-incident-archive/ and loads its data from the `data` folder in this repository. The live archive continues to be checked and updated about every 2 hours, and this repository is synced daily, so incidents added after the export date above will not appear here until the next sync. Routine syncs use the base plus delta layout described under Files, so each one lands as a single commit.

## Counts

- Total incidents: 33,556
- Major incidents: 8,896
- India related incidents: 725
- Sources: 4
- @DarkWebInformer incident count in the archive source record: 13,439, including cross-source merges
- @haveibeenpwned incident count in the archive source record: 1,068
- @BleepingComputer incident count in the archive source record: 11,008, including cross-source merges
- @TheHackersNews incident count in the archive source record: 9,283, including cross-source merges

Source incident counts add to more than the total because an incident reported by more than one source is archived once and recorded against each source that reported it.

## Coverage

- @DarkWebInformer: 6 September 2023 to 29 December 2026. The account joined in August 2023, and August 2023 had no posts. The first indexed posts are dated 6 September 2023, and the oldest incident is dated 7 September 2023.
- September 2023 to April 2024: full extraction from signed-in X search.
- May 2024 onward: keyword sweep plus a separate India keyword pass in signed-in X search, merged with the DarkWebInformer blog, Mastodon mirror, and Bluesky mirror records already archived.
- @haveibeenpwned: the Have I Been Pwned breach catalog, 1,067 entries, with added dates from 30 November 2013 to 28 December 2026 and breach dates reaching back to 2007.
- @BleepingComputer: added 29 December 2026. Security news articles swept from 7 October 2015 to 29 December 2026, with deals, promotions, advertisements, and how-tos excluded. The oldest BleepingComputer incident in this export is dated 13 October 2015. The sweep added 10,853 incidents not already in the archive, after deduplication against the other two sources.
- @TheHackersNews: added 31 December 2026, after the ZeroTier breach was missed by the existing sources. The Hacker News articles (thehackernews.com) are the source of record, with the X handle as a discovery route. A full historical sweep completed on 31 December 2026, with sponsored and expert-insight pieces excluded and borderline vulnerability items parked undecided rather than imported. Since the previous export, 8,216 new incidents carry @TheHackersNews as their source, and further Hacker News reports merged into existing records.

## Files

- `index.html`: the dashboard. It fetches `data/manifest.json` and `data/sources.json`, then the base and delta files the manifest lists, merges them by incident `id` with the later record winning, and sorts by `reportedAt`, then `id`. If the manifest cannot be loaded it falls back to the nine base parts, so a partial deploy never breaks the page. It needs no change when counts or deltas change.
- `data/manifest.json`: the layout index. It lists `baseFiles` in order, then `deltaFiles` in order, with the baseline date and counts, the current merged counts, and the export date.
- `data/incidents-0001.jsonl` to `data/incidents-0009.jsonl`: the frozen base. Every incident as of the baseline date, 1 January 2027, one JSON object per line, sorted by `reportedAt` ascending, then `id` ascending, split into nine parts for GitHub push size limits. 33,556 lines in total. Routine syncs do not rewrite these files.
- `data/deltas/delta-YYYYMMDD-HHMM.jsonl` (IST): one delta file per routine sync, holding the full records for incidents new or updated since the previous sync, sorted by `reportedAt` ascending, then `id` ascending. A delta record with an `id` already in the base replaces the base record when merged. There are no delta files yet; the first routine sync after 1 January 2027 adds the first one.
- `data/incidents-india.jsonl`: the base snapshot subset with `indiaRelated` set to true as of the baseline date, in the same order. 725 lines. Delta syncs do not update it; it regenerates at compaction.
- `data/incidents-major-0001.jsonl` to `data/incidents-major-0003.jsonl`: the base snapshot subset with `major` set to true as of the baseline date, in the same order, split into three parts for GitHub push size limits. 8,896 lines in total. Delta syncs do not update it; it regenerates at compaction. This replaced the single `data/incidents-major.jsonl` file from the first export, which no longer fits in one push.
- `data/sources.json`: the four tracked sources, current merged archive counts, and the export date.
- `scripts/validate_archive.py`: dependency-free checks for the merged base plus delta records, source counts, manifest counts, and the base snapshot subsets. GitHub Actions runs it on pushes and pull requests.

To rebuild the full current dataset, read the base files in manifest order, then the delta files in manifest order, keep the last record seen for each `id`, and sort by `reportedAt`, then `id`. The merged records are the source of truth; the subset files describe the baseline only.

### Sync and compaction

Each routine sync is one commit: one new delta file plus updated `data/manifest.json`, `data/sources.json`, and the counts in this README. The delta and the small files together stay far under the GitHub push size limit, so a routine sync needs a single push.

When deltas accumulate, a compaction folds them back into fresh base parts, regenerates the major and India subsets, resets the baseline date and counts in the manifest, and clears the delta list. Compaction rewrites large files, so it needs several pushes, and it runs only when the repository owner explicitly approves it. Intermediate compaction commits carry `[skip ci]` in the commit message so validation does not run against a half-written export, and only the final compaction push runs validation. The validation workflow also cancels a superseded run on the same branch, so an intermediate state never reports as a failure. The suggested threshold is 30 delta files or about 4 MB of delta data in total, whichever comes first.
- `docs/coverage-report.md`: how the historical backfill was built, route by route, with its limits. It covers the @DarkWebInformer and @haveibeenpwned backfill; the BleepingComputer sweep is summarised under Coverage above.
- `docs/historical-india-list.md`: the historical India related incidents as a readable list, from the backfill before BleepingComputer was added.

## Validation

Run `python3 scripts/validate_archive.py` to check the merged base plus delta records, source and archive counts against the merged records, manifest and baseline counts, record ordering and IDs, and the major and India base snapshot subsets against the base records. A delta sync leaves the check green. The same check runs in GitHub Actions for pushes and pull requests.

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
- The Hacker News sweep excluded sponsored and expert-insight pieces, and borderline vulnerability items were parked undecided rather than imported, so some security relevant items can be missing. Deduplication across sources can also merge distinct reports of the same incident into one record.
- Some records have no captured post URL. Their `sourcePostUrl` is null rather than guessed.
- Bundled posts naming several victims were split into separate records where victims were named. Where victims were unnamed, the bundle is one record, and identically named unnamed bundles in the same month can merge into a single row during deduplication, so distinct unnamed posts can collapse.
- India flagging depends on an India signal in the public text. An Indian organisation with no such signal in the post can be missed.
- Paid DarkWebInformer feeds and its API were not imported, older Telegram channels were not bulk fetched, and no paywall was bypassed. Nothing was bought, no leak forum was logged in to, and no leaked data or samples were downloaded.

See `docs/coverage-report.md` for the full backfill method, per-route counts, and caveats.
