# Ranking Engine

Implemented core engine creates a RankCheck attempt before provider execution,
then records one immutable RankingResult only when an organic observation is
meaningful. API/transport failures remain on the attempt and do not create or
replace a ranking result. Every dispatched provider response creates an APIUsage
row keyed by its request UUID.

Domain matching parses the result URL hostname. Exact matching is always
supported; optional subdomain matching uses a dot boundary, so
`example.com.fake.test` never matches `example.com`. Multiple matches select the
lowest explicit provider position. Movement equals previous ranked position minus
current position. A previous missing result followed by a position is marked
newly ranked. Complete coverage with no match becomes NOT_FOUND; incomplete
coverage remains INCOMPLETE with no invented position. Queue dispatch, bulk
confirmation and basic history UI are now implemented. Advanced history filters
and retry controls remain Phase 5 work.

For local installations without Redis, `manage.py run_pending_checks` processes
only previously confirmed pending jobs from a separate terminal. It sends real
Serper requests and records usage. The supplied production path still uses
Celery/Redis. If Serper returns nine organic results for a Top 10 request, the
check remains INCOMPLETE, and absence is not reported as NOT_FOUND.

The rank job page offers Pause and Resume. Pausing keeps pending attempts and
completed observations, returns queued attempts to pending, and prevents both
Celery and the local command from starting more requests. A request already
running may finish and consume a provider credit. Resume dispatches remaining
checks when Celery is available; the local command can also process them.
Paused jobs still count toward the monthly usage warning and block a second job
for the same project. Cancel remains permanent for unstarted attempts.

The project detail and rank job pages show the active job's finished checks
against its queued total in a progress bar. While a page is open, it polls an
owner-scoped status endpoint every ten seconds. Failed attempts count as
finished checks; a cancelled job may retain a partially filled bar because
unstarted checks were cancelled. The bar reflects job completion, not ranking
quality or provider coverage.
