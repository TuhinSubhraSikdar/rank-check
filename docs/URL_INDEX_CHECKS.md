# Quick URL search checks

Open **URL index checks → Quick URL search check**, paste up to 25 HTTP(S) URLs, and
confirm. No project, saved location, or Search Console connection is needed.
Each unique cleaned URL queues one Serper Google Search request with
`q=site:<URL>`, `gl=us`, `hl=en`, and `num=10`; no city-level `location` is
sent. The app compares the returned organic links against each exact cleaned
URL and keeps the result in an owner-only batch report. It never fetches the
submitted page directly.

The report uses **Indexed signal: exact URL found** when the exact URL appears
in organic results and **Not found in site search (indexing unconfirmed)** when
it does not. The report displays the exact query and links to the equivalent
Google search. Promotions such as "Try Google Search Console" do not count as
organic matches. `https://example.com/` and `https://www.example.com/` are
checked separately. The second outcome
does **not** prove that the URL is absent from Google's index; [Google says a
`site:` search may omit indexed URLs](https://developers.google.com/search/docs/monitor-debug/search-operators/all-search-site).
Provider errors
and timeouts are shown separately. For Google's reported indexed-version
status, use the separate [Search Console inspection](SEARCH_CONSOLE_INDEXING.md)
with an approved property.

An explicit zero-result Serper response is treated as no organic match even if
the provider omits the organic list. Other malformed responses remain
inconclusive.

Serper checks consume one provider request per unique URL. The account's monthly
Serper number triggers a usage warning but does not block queueing. In
development, confirmation starts a local background worker and the report
refreshes while it runs. Production queues
work for Celery. Existing project-based checks still use the project's default
location; the advanced form also permits an optional owned location for a
standalone Serper check.

The request uses Serper's documented Search fields for query, country,
language, and result count. The unlocated request and exact-match behavior are
covered by mocked transport tests; no new paid provider request was made to
verify this change. [Serper public Search example](https://serper.dev/).
