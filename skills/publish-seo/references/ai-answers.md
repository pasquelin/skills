# Visibility in AI answers

Last check: 2026-12-27. This field changes fast and much of the advice on it is sold without proof. Check again.

## Official facts

- Google: the same rules as search. The page must be indexed and must permit a text extract. No special file, no special
  markup, no small blocks of text. https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
- Search and training use different robots. To block training and stay in the answers, separate them:

| Company | Search and citations | Training |
|---|---|---|
| OpenAI | `OAI-SearchBot` | `GPTBot` |
| Anthropic | `Claude-SearchBot` | `ClaudeBot` |
| Google | `Googlebot` | `Google-Extended` (no effect on search) |

  https://developers.openai.com/api/docs/bots - Anthropic: https://support.claude.com/en/articles/8896518
- The choice to block training belongs to the user. Report it as a fact, not as a defect.

## Measured

- Most AI robots do not run JavaScript (Vercel 2024, searchVIU 2026). Put the content in the served HTML.
- 97 % of the `llms.txt` files had no visit in May 2026 (Ahrefs, 137,000 sites). Google ignores the file. It can help code
  agents with a technical documentation. Its absence is not a defect.
- Structured data did not clearly increase citations (Ahrefs, May 2026).
- Numbers with a source and quotes helped in a laboratory test (GEO study, arXiv 2311.09735). This is an indication only.

## What helps in all cases

A page that states the fact clearly, near its title, with its source, its date and its limits. The same facts everywhere
that the subject is described: site, repository, store, profiles. Correct a wrong fact at its origin.

## Measure

Search Console and Bing Webmaster Tools have reports for AI answers. A question that you ask one time to a chatbot
proves nothing: the answer changes at each run.
