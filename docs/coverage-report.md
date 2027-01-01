# Cybersecurity Incident Archive: backfill coverage report

Date: 29 December 2026. This report preserves the successive backfill
checkpoints from that day; the initial overnight public-route checkpoint below
is historical, not the current repository export. At the end of that run the
archive had 9,115 incidents, 2,124 major, 212 India related, and 2 sources
(@DarkWebInformer 8,063 rows including cross-source merges, @haveibeenpwned
1,067). Before the DarkWebInformer stages the archive stood at 1,071
incidents, 543 major, 38 India related.

## What was imported, per route

| Route | Period | Records considered | Incidents imported | Duplicates or merges | Exclusions |
|---|---|---|---|---|---|
| Have I Been Pwned catalog (Stage 1) | Added 2013-11-30 to 2026-12-28, breach dates to 2007 | 1,067 | 1,062 net new | 5 baseline deduplicated | 0, flags labelled not dropped |
| DarkWebInformer blog, Ghost content API census | 2024-01-06 to 2026-12-28, incidents from 2024-07-12 | 6,027 posts | 4,236 created | 24 deduplicated, including 14 prepared HIBP merges | 1,730 non-incidents, 37 internal duplicates |
| DarkWebInformer Mastodon mirror | 2024-04-20 to 2026-11-22 | 11,911 posts | 3,672 created | 4,540 duplicates of blog, 10 action deduplications | 3,362 no incident signal, 230 replies, 67 reposts, 5 roundups, 25 internal duplicates |
| DarkWebInformer Bluesky mirror | 2024-11-15 to October 2025 | 4,302 posts without replies | 136 created | 2,364 duplicates of blog, 326 duplicates of Mastodon, 313 action deduplications | 1,157 no incident signal, 6 roundups |

Blog exclusions by type: roundup pointers 689 (Daily Dose, Threat Attack
Daily, Ransomware Attack Update), non-incident tags 505 (tools, OSINT,
learning, guides and similar), no incident signal 258, vulnerability
advisories 180, article or IOC posts 54, malware offerings 44.

India related: 212 in the archive. Payload rows were 216 (Have I Been Pwned
38, blog 103, mirrors 75); cross-source deduplication accounts for the
difference. Full list: historical-india-list.md. Spot checks verified in the
archive include Careers360, Angel One, Vijay Sales, State Bank of India and
Uttar Pradesh Metro Rail Corporation, each flagged with a reason. Oldest
DarkWebInformer row: 2024-04-20, from the Mastodon mirror.

## What remained unreachable after the overnight public-route run, and why

Superseded in part on 29 December 2026: the first two bullets below were
closed by the signed-in X work in the final section of this report. They are
kept as the overnight record.

- X history itself. @DarkWebInformer had about 38,668 X posts at the
  28 December 2026 snapshot. Logged out, X returns a login shell with no post
  history. Search needs sign-in, the official full-archive API is paid, and
  no credentials were asked for and nothing was bought, per instructions.
  Nitter instances were not scraped.
- August 2023 to April 2024, the first roughly nine months of the handle,
  has no public index: the blog starts in January 2024 with general articles
  and incident posts from July 2024, Mastodon starts 20 April 2024, Bluesky
  in November 2024. Incidents posted only on X in that window are not in the
  archive. This is the largest known gap.
- X posts after April 2024 that were never blogged or mirrored are also
  missing. The mirrors are subsets: Mastodon has gaps in August to September
  2024 and March to May 2026 and stops at 22 November 2026; Bluesky stops in
  October 2025. The blog is a curated subset, and 3,834 of its 6,027 posts
  are subscriber-only, so those records carry title, tags and date only, with
  the limit stated on each record. Completeness against the 38,668 X posts
  is therefore bounded, not proven: 22,240 posts and articles were considered
  across blog and mirrors, with overlaps, against that X total.
- Telegram: the current Part 3 channel only starts in February 2026, inside
  blog and Mastodon coverage, so it was sampled and not bulk fetched. The
  older channels expose no readable public history.
- Paid datasets were not imported: DarkWebInformer Threat Feed, Ransomware
  Feed and the paid API, with their claimed counts and start dates recorded
  in backfill-research.md.
- Have I Been Pwned X enrichment (post links and the percentage already in
  HIBP) was not done; the catalog itself is complete at 1,067 entries.
  HIBP understates India: Aadhaar and CoWIN are reported as not indexed, so
  absence from the catalog is not evidence an incident did not happen.

## Classification limits, stated plainly

- Incident, major and India flags for DarkWebInformer records come from
  titles, tags and public text by rule-based classification, with status
  preserved exactly as claim, alleged or unverified and never upgraded.
  Organisation names are extracted where a pattern matches and otherwise fall
  back to the headline, so some organisation fields are long.
- Bundled listings naming several victims are kept as one record where the
  victims are not individually named in public text, and say so.
- India flagging can miss Indian organisations with no India signal in the
  title or public text, and a small number of flags may be false positives
  where India appears in a bundled victim list. Actor names carrying an India
  signal with a non-Indian victim were specifically filtered out.
- Scale figures are claimed figures from the source, not verified counts.
  Have I Been Pwned scale is HIBP accounts, not people or records.
- One bulk import call timed out after applying; counts were verified before
  continuing and the batch was not retried, so no duplicates were created.
  Import failures across all DarkWebInformer stages: zero.

## X gap closure, 29 December 2026

This section supersedes the two "unreachable" bullets above about X history
itself and August 2023 to April 2024. On 29 December 2026 V authorised work
in his signed-in Brave session on X, and the X history was read there,
read-only, with nothing changed, posted or followed on his account. No rate
limit, lock or captcha was hit. The public-route backfill above (Have I Been
Pwned catalog 1,067 entries, blog, Mastodon mirror, Bluesky mirror) stands
as written. The counts in this section are the X-backfill checkpoint before
BleepingComputer was added later that day; they are not the current repository
totals.

X-backfill checkpoint state, 29 December 2026, through dashboard actions:
14,456 total incidents, 4,121 major, 374 India related, 2 sources
(@DarkWebInformer 13,424 rows, @haveibeenpwned 1,067; the source counts sum
to more than the total because of cross-source merges).

### What the X work found and covered

- August 2023: no posts. The account joined in August 2023, and Latest and
  Top search, reply filtering and weekly splits all returned nothing for
  August; the first indexed posts are dated 6 September 2023, and the oldest
  incident is 7 September 2023, Ayass BioScience.
- September 2023 to April 2024: full extraction from signed-in X date-window
  search on Latest, weekly chunks with boundary overlap, deduplicated by
  post ID, every post classified, exclusions counted by type. This closes
  the earlier largest gap. Archive counts at each month end (total, major,
  India related): September 2023, 9,386, 2,188, 214; October 2023, 9,615,
  2,255, 216; November 2023, 9,861, 2,322, 222; December 2023, 10,073,
  2,384, 224; January 2024, 10,223, 2,426, 226; February 2024, 10,455,
  2,512, 229; March 2024, 10,707, 2,616, 232; April 2024, 10,901, 2,701,
  241 (includes TitleCapture added by the 6 hour check that day).
- May 2024 to 29 December 2026: keyword plus India pass sweep, because the
  blog and mirrors already cover most posts in this period. Keyword set:
  BREACH OR Ransomware OR alleged OR victims, plus a separate India keyword
  pass in every window, merged and deduplicated by post ID where a real ID
  was captured. Half-month windows from mid-June 2024. Exclusion counts
  under the keyword method are approximate, and reply counts are likely
  undercounted. The India pass repeatedly added India items the keyword pass
  missed, often all India items in a chunk. Archive counts at sweep month
  ends (total, major, India related): May 2024, 11,035, 2,765, 246; June
  2024, 11,100, 2,803, 248; July 2024, 11,142, 2,830, 255; August 2024,
  11,182, 2,849, 261; September 2024, 11,230, 2,871, 268; October 2024,
  11,273, 2,886, 273; November 2024, 11,308, 2,901, 278; December 2024,
  11,390, 2,944, 280; January 2025, 11,441, 2,968, 286; February 2025,
  11,486, 2,985, 291; March 2025, 11,682, 3,066, 300; April 2025, 11,888,
  3,136, 310; May 2025, 12,107, 3,203, 314; June 2025, 12,293, 3,268, 318;
  July 2025, 12,427, 3,312, 322; August 2025, 12,622, 3,373, 324; September
  2025, 12,810, 3,435, 328; October 2025, 13,029, 3,503, 330; November
  2025, 13,205, 3,545, 335; December 2025, 13,370, 3,590, 338; January
  2026, 13,552, 3,642, 346; February 2026, 13,731, 3,691, 350; March 2026,
  13,819, 3,739, 352; April 2026, 13,908, 3,793, 353; May 2026, 13,969,
  3,821, 356; June 2026, 14,027, 3,854, 360; July 2026, 14,125, 3,903,
  364; August 2026, 14,178, 3,935, 368; September 2026, 14,266, 3,989,
  370; October 2026, 14,333, 4,032, 372; November 2026, 14,386, 4,070,
  374; 15 December 2026, 14,426, 4,103, 374; 29 December 2026 final,
  14,456, 4,121, 374.

### Completeness after the X work: bounded, not proven

- X search indexing and visibility filtering bound everything read through
  search. Completeness against the roughly 38,668 X posts at the
  28 December 2026 snapshot is not proven.
- The May 2024 onward sweep is not exhaustive incident extraction. It can
  miss incidents whose posts contain none of the keywords, and India
  mentions with no India keyword in the post text. September 2023 to
  April 2024 was full extraction and does not carry the keyword limit, but
  still carries the search indexing limit.
- Post ID integrity: only IDs actually read from post URLs were recorded,
  NOID otherwise, never constructed. NOID records carry null source and
  reference URLs; these occur from January 2026 onward and in many later
  2026 chunks, where element reads failed or IDs were not captured.
  December 2025 chunks contained patterned post IDs; their URLs were
  nulled before import (40 records in chunk 1, 55 in chunk 2) and the
  records kept by organisation and date.
- Deduplication caveat: identically named unnamed-victim bundles in the
  same month merge into one row, so distinct unnamed posts can collapse.
  This merged a December 2023 LockBit bundle partly showing a Tiruvotriyur
  victim against an earlier unnamed bundle, so its India flag did not add
  an India row. Named incidents are unaffected.
- India flag caveats kept as extracted: the E and J Gallo Winery flag rests
  on a weak image mention; three January 2025 KINGSMAN INDIA defacements of
  Bangladeshi sites were flagged on the attacker name only, before the rule
  was tightened to Indian victims, data, companies and government bodies;
  a May 2025 D'Decor Exports sighting had no separate post ID and is not a
  record; a June 2025 unnamed Indian telecom company deduplicated against
  an earlier identically named record, so the India count did not rise; the
  July 2025 V-Kool post ID was not captured, so that record has no post URL.
- Header counts in extraction reports sometimes disagreed with record-level
  flags or actual lines; payloads follow the record flags and actual pipe
  records, and no record was invented to match a header. Per-chunk
  accounting is in x-gap-checkpoint.md, payloads in the x-*.jsonl files.
- Still not imported: Telegram older channels, the paid Threat Feed,
  Ransomware Feed and paid API, and Have I Been Pwned X post enrichment.
  Nothing was bought and no paywall was bypassed.
- The live archive is checked about every 6 hours; this repository is synced
  daily. The later same-day BleepingComputer addition and current export state
  are documented below.

## BleepingComputer addition and current export, 29 December 2026

The BleepingComputer security-news sweep covered articles published from
7 October 2015 through 29 December 2026. Deals, promotions, advertisements,
and how-tos were excluded; borderline articles were left undecided rather
than imported. The oldest BleepingComputer incident in this export is dated
13 October 2015. After deduplication against the existing @DarkWebInformer
and @haveibeenpwned records, the sweep added 10,853 incidents.

Current repository export, 31 December 2026: 25,332 incidents, 6,936 major,
440 India related, and 3 sources. The source-record counts are
@DarkWebInformer 13,437, @haveibeenpwned 1,068, and @BleepingComputer 11,005.
The source counts include cross-source merges, so they add to more than the
total; 10,853 BleepingComputer incidents were net new after deduplication.

Coverage is limited to BleepingComputer security-news articles in the stated
period. Excluded and borderline material, as well as deduplication that can
merge distinct reports of the same incident, means the sweep is not a claim
of complete coverage. The README's Coverage and Completeness sections
summarise these limits alongside the other sources.


## The Hacker News addition and current export, 1 January 2027

@TheHackersNews was added as a fourth source on 31 December 2026, after the
ZeroTier breach was not covered by the first three sources. The Hacker News
articles on thehackernews.com are the source of record, with the X handle as a
discovery route. A full historical sweep completed on 31 December 2026, with
sponsored and expert-insight pieces excluded and borderline vulnerability
items parked undecided rather than imported. Deduplication searches by
organisation and compares URL, organisation plus date, and headline, updating
an existing row instead of duplicating it.

Current repository export, 1 January 2027: 33,556 incidents, 8,896 major,
725 India related, and 4 sources. The source-record counts are
@DarkWebInformer 13,439, @haveibeenpwned 1,068, @BleepingComputer 11,008,
and @TheHackersNews 9,283. The source counts include cross-source merges, so
they add to more than the total. Since the previous export, 8,220 incidents
were added (8,216 of them sourced to @TheHackersNews) and 1,065 existing
records were updated, mostly cross-source merges.

Coverage is bounded, not proven. Excluded and borderline material, as well as
deduplication that can merge distinct reports of the same incident, means the
sweep is not a claim of complete coverage. The README's Coverage and
Completeness sections summarise these limits alongside the other sources.
