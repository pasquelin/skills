# Measure

Last check: 2026-12-27.

## Results

- Search Console gives clicks, impressions, queries and the reason why a page is not indexed. Ask the user for an export or
  an access. Without it, write "effect not measured".
- Compare the same weekdays, and the same season if the subject has one. Note the date of each release.
- A drop: first look if it touches all the pages (technique, penalty, engine update), one folder (template) or one query
  (competition, intent). Then compare the date with https://status.search.google.com and with the releases.
- More impressions and fewer clicks can come from AI answers. The page did not necessarily become worse.

## Speed

Source: https://web.dev/articles/vitals

| Measure | Good | It tells |
|---|---|---|
| LCP | 2.5 s or less | when the largest element shows |
| INP | 200 ms or less | how fast the page reacts |
| CLS | 0.1 or less | how much the page jumps |

- These values apply to real visits, at the 75th percentile, mobile and computer separately.
  PageSpeed Insights shows them if the site has sufficient visits: https://pagespeed.web.dev
- A Lighthouse run is a laboratory test. It finds causes. It does not prove what visitors feel. INP needs real visits.
- Usual causes. LCP: large image, image loaded late, slow server, blocking style or font. CLS: image without size, late
  banner, late font. INP: long scripts, third-party tags.
- Speed is a small factor of ranking. Correct a bad page, do not chase a score of 100.
