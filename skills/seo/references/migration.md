# New domain, new addresses, new site

Last check: 2026-12-27.
Source: https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes

1. **List all the old addresses before the change.** Use the sitemap, Search Console, analytics, server logs and the pages
   that receive links. What is not in the list will be lost.
2. Give each address one new page of the same subject, in a file `old,new`. If no such page exists, use 404 or 410.
   The home page is not a replacement.
3. Redirect with 301 or 308, in one step. Update the old redirects: they must go directly to the last address.
4. Change the internal links, canonicals, hreflang, sitemap, share images, structured data, profiles and store pages.
5. Do not change the design, the texts and the addresses on the same day, if you have the choice. A drop would have three
   possible causes.
6. Prove it before and after the release:

```
python3 <skill>/scripts/audit.py https://new.example --redirects moves.csv
```

7. For a new domain, use the address change tool of Search Console. Keep the old domain and its redirects for at least one
   year. Longer is better.
8. Remove the `noindex` or the password of the test site. Check it on the live address: this is the most expensive mistake.

Keep the way back ready. Some variation during the first weeks is normal.
