# Languages and countries

Last check: 2026-12-27. Source: https://developers.google.com/search/docs/specialty/international/localized-versions

- Give one address to each language. Do not change the language at the same address.
- Each version lists all the versions, and itself. Each link has a return link, or Google can ignore the pair.
- Give complete addresses, with `https://`, in the canonical form.
- The code is a language, then an optional region: `en`, `en-GB`, `pt-BR`, `zh-Hant`. `en-UK` and `EU` have no effect.
- `x-default` is for the page of the visitors without a match. It is recommended. Its absence is not an error.
- The canonical of a translation names itself, not the original.
- Use one place only: the HTML head, the HTTP header or the sitemap. Two places become different.
- Do not redirect by IP address or by browser language without a visible way back. Robots often come from one country.
- Translate the title, the description, the alt texts, the structured data, the share image and the address too.
- Put `lang` on `<html>`, and on a quote that stays in another language. Remove it when the quote is translated.
- Search with the words of the country. A literal translation of a query is often not the query that people type.
