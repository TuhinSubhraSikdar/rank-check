# Html Reports

Standalone HTML reports now include an embedded stylesheet, project and company
header, snapshot timestamp, executive counts, location performance, detailed
keyword table and provider disclaimer. Django autoescaping protects report text;
brand color is restricted to six-digit hex before being used in CSS. Downloads
are owner-only. The report embeds the RankTracker logo so downloaded HTML keeps
its branding, and includes CSV and branded Excel download buttons. The author's
GitHub and LinkedIn links use inline icons. No remote assets are loaded.
Historical date comparisons remain planned.

The application sidebar displays a compact logo beside the product name. Its
dimensions are fixed in the HTML so cached styles cannot expand the image over
report or dashboard content.
