# Api Usage

APIUsage records each provider request UUID, tenant, project, provider, status,
HTTP status, requested results, actual contiguous coverage and duration. Secrets,
query text and provider bodies are excluded. The ranking engine writes usage in
the same completion transaction as its attempt/result. The owner-only usage page
lists total requests, requests by project and recent attempts. The account's
monthly Serper request number is a warning reference, not a queue limit. The
rank-check preview warns when this month's recorded Serper requests, pending
rank and Serper URL checks, and the proposed job exceed that number. Serper URL
forms warn that checks may exceed the reference; a specific warning also appears
after an over-reference batch is queued. Pending Search Console inspections are
excluded from this calculation. The app still records every provider attempt.
Provider-side credit limits and billing remain outside this warning; live
provider behavior needs verification.
Each unique URL in a Serper batch is one
confirmed paid Serper request; the usage row omits query text and the URL.
Google Search Console URL Inspection rows use provider
`google_search_console` and do not count toward the Serper warning. The app also
reserves a best-effort daily inspection allowance per approved property.
Standalone checks retain the account owner and have no project on their usage
row; the usage page labels them **No project**.
ProviderConfiguration exposes non-secret administrative settings. Celery limits
the rank-check task to `RANK_RATE_LIMIT` per worker (default 30/minute). The
provided Compose topology runs one worker with concurrency 1. A shared Redis
rate limiter is still required before scaling to multiple workers; the admin
configuration value does not yet change the task rate at runtime.

On 2026-11-25, five locally confirmed checks were processed against Serper and
five usage rows were recorded. No API key or provider body was stored.
