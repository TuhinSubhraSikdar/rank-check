# Changelog

## 0.1.0 — 2026-11-24 (in development)

- Changed the monthly Serper account request number to a usage warning; rank
  jobs and Serper URL batches can queue above it. Kept usage accounting and
  provider-credit notices.
- Established architecture, phased roadmap and documentation.
- Added Django foundation, custom user, authentication and responsive layout.
- Added tenant-scoped project CRUD and archive workflow with normalized domains.
- Added keyword CRUD, atomic bounded CSV import and formula-safe CSV export.
- Added country/location management and unique owner-validated tracking configurations.
- Added a capability-gated Serper adapter, immutable rank attempts/results,
  safe domain matching, movement calculation and per-request API usage records.
- Added queued rank jobs, basic history and dashboard, private snapshot reports,
  Celery dispatch tasks and initial container deployment files.
- Added competitor extraction from existing organic results and schedule settings.
- Added owner-only API usage page and project navigation for jobs, reports and competitors.
- Added non-secret provider configuration and constrained tracking forms to verified capabilities.
- Added history date/status filters, a report location summary and Celery task rate limits.
- Added a repeatable starter country catalog so new installations have choices in the Location form.
- Added a local command for confirmed pending checks and clarified worker requirements in the job UI.
- Disabled public signup, restricted admin to superusers, added project-wide location assignment and per-user dark theme.
- Added Docker build exclusions and Git upload guidance.
- Dispatch confirmed jobs to Celery immediately, warn when the broker is unavailable,
  reject duplicate active project jobs, and pace local pending-check processing.
- Added the author's GitHub and LinkedIn links to the shared application footer.
- Added owner-scoped bulk URL index checks with sorted, cleaned input, one paid
  `site:` search per unique URL, queued/local processing, and a per-URL report.
  Missing results and provider errors are labeled inconclusive; no live provider
  request was made for this feature during tests.
- Added Google Search Console URL Inspection as an administrator-approved,
  read-only alternative to Serper site search, with separate indexed-status
  reporting and mocked transport tests.
- Added standalone URL checks without a project. Serper uses an owned location;
  Search Console uses an account-approved property. Usage and reports remain
  owner-scoped, and existing project batches retain their history.
- Added a quick Serper `site:` check requiring only URLs. It uses US/English
  search settings, omits city targeting, and labels absent matches as not found
  in the returned search results.
- Made URL site-search reports show the exact Google query and a direct search
  link. Exact organic matches are labeled as indexing signals; unmatched URLs
  remain unconfirmed. Added regression coverage for bare-domain versus `www`
  results and Google Search Console promotions.
- Recognize an explicit zero-result Serper response when its organic list is
  absent, while keeping other malformed responses inconclusive.
- Add owner-only pause and resume for rank jobs. Pending requests wait while paused;
  in-flight requests may finish, and completed ranking history remains intact.
- Start confirmed URL index batches automatically in a paced local background
  process during development, and refresh pending reports automatically.
- Add a two-column keyword and ranking position CSV download button to reports,
  and show the author's GitHub and LinkedIn profiles with icons in footers.
- Add the RankTracker logo to the application and embedded HTML reports. Offer
  a branded Excel download with the logo and printed attribution alongside CSV.
- Fix the sidebar logo dimensions so it cannot cover dashboard or report content
  when an older stylesheet is cached.
- Refresh the application and authentication screens with responsive neumorphic
  surfaces, clearer form controls and buttons, and visible active navigation.
- Show rank-check job progress on project and job pages, with owner-scoped live
  updates while a job is active.
- Link workspace and project breadcrumbs, blend the original logo with its
  light background, and show a dismissible profile prompt every five minutes
  while the application tab is visible.
- Show the profile prompt as soon as the application opens.
- Move the saved Light and Dark theme controls to the top-right application bar
  and remove Settings from the sidebar navigation.
