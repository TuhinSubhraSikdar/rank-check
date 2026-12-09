# Csv Export

Keyword exports stream ORM rows in chunks and include keyword, target URL,
tags and intent. Report CSV downloads contain exactly two columns: Keyword and
Ranking Position. Each saved report row appears once, so a keyword tracked in
multiple locations or devices may appear more than once. A blank position means
the report snapshot had no recorded ranking position; it does not prove absence
from search results. Both use UTF-8 and neutralize spreadsheet formula prefixes.
Report snapshots currently render CSV in memory; large historical exports and
date range selection remain planned.

CSV is a plain text format and cannot embed images or visual watermarks. The
report also offers a branded Excel workbook with the same keyword and ranking
position data, the RankTracker logo, and "Made by Tuhin" attribution in the
sheet and printed header/footer.
