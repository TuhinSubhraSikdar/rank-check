# Celery Guide

Confirmation requests immediate dispatch. Celery beat also periodically
dispatches pending checks to a worker, which records attempts and usage. A
check stays PENDING until a dispatcher and worker run. If the broker cannot be
reached, confirmation displays a warning and leaves the checks pending.

For local development without Redis, `run_pending_checks` processes only
already confirmed pending checks. It sends real billable requests. The command
defaults to 25 checks and a two-second delay between requests. Use
`--project ID`, `--limit N`, or `--delay SECONDS` when needed. Cancellation
applies before each pending check is claimed. Worker concurrency and rate are
bounded by deployment configuration; ambiguous billable failures are not
retried automatically.

URL index batches use `dispatch_pending_index_checks` and `run_index_check`.
The task selects either the Serper site-search adapter or Search Console URL
Inspection from the immutable batch method. In development, confirming a URL
batch starts a separate local subprocess to process that batch without Redis.
Local subprocesses serialize on a lock and pace requests two seconds apart.
The report refreshes while work is pending. Production still requires the
Celery worker and beat. The `run_pending_index_checks --batch ID` command is
retained for recovery if a worker could not start; it checks provider
configuration before processing a pending attempt.
