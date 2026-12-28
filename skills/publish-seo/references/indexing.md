# Indexing and addresses

Last check of the sources: 2026-12-27. Official base: https://developers.google.com/search/docs

## A page is not in the search results

Check in this order. Stop at the first cause.

1. The page answers 200 without a login, and has text in the served HTML.
2. No `noindex`, in the `robots` tag and in the `X-Robots-Tag` header.
3. `robots.txt` does not block it.
4. Its canonical names itself, in the exact form of the sitemap.
5. At least one `<a href>` from another page goes to it.
6. The sitemap announces it.
7. It gives something that another page of the site does not give.
8. Search Console, URL inspection: the reason that Google gives. This is the proof. The rest is a deduction.

## Rules

- `noindex` or a password hides a page. `robots.txt` does not: the address can stay in the results.
  https://developers.google.com/search/docs/crawling-indexing/robots/intro
- Do not block a `noindex` page in `robots.txt`. The robot cannot read the tag.
- A robot obeys one group of `robots.txt`, the most precise. The rules of `*` are not added to it.
- A redirect and a canonical are strong signals. The sitemap is a weak one. Give the same address in all of them.
  https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls
- Select one form (www or not, final slash or not) and redirect the others in one step.
- A deleted page answers 404 or 410. Do not redirect it to the home page. An unknown address must not answer 200.
- Google follows only `<a href>`. Do not remove a `noindex` with JavaScript: Google can stop before it runs.
  https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics
- Google reads the first 2 MB of an HTML file.

## Sitemap

- Only canonical, indexable pages that answer 200. 50,000 addresses and 50 MB for each file.
- `lastmod` is the date of the last real change of the content. If you do not know it, leave it out. The build date is
  a false date, and it makes all the dates useless. A time needs a time zone.
- Google and Bing ignore `priority` and `changefreq`.
  https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap
- Traps seen in real projects: the git date of a template that all pages share; a date in the data that nobody updates.
  With a shallow clone in the CI, all the dates become equal.
- IndexNow (Bing and others): send only the addresses that changed. https://www.indexnow.org/faq
