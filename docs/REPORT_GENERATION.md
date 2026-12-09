# Report Generation

Implemented Report snapshots are tenant-owned and private. A report freezes
the latest per-configuration observations, summary counts and branding in JSON
at generation time. Owner-only preview and HTML/CSV downloads use that snapshot.
The HTML document embeds CSS without external scripts or stylesheets. CSV cells
neutralize formulas. The CSV download lists keyword and ranking position from
the frozen snapshot, with an empty position when none was recorded. The Excel
download embeds the app logo and prints attribution while preserving the same
two data columns. Date ranges, historical comparison, per-user logo upload and public
sharing are not yet implemented.
