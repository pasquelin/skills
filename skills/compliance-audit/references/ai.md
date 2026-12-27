# Artificial intelligence

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| AI-1 | Prompts, files, RAG, embeddings, chat history sent to a model API | Personal data processing: purpose, basis, information, processor contract, transfer, retention. Check that the supplier does not train on it, or that this is authorised | MUST; art. 5, 6, 13, 28, 44; [G][C-GEN] |
| AI-2 | Raw data in a prompt | Minimise, mask or pseudonymise first. Prefer on-premise or controlled hosting for customer, staff or confidential data | MUST (minimise) / SHOULD; [C-GEN] |
| AI-3 | Decision by software alone with legal or similar effect (credit, hiring, ban, price, benefits) | Forbidden in principle. Allowed only for contract necessity, law, or explicit consent; then human intervention, right to express a view and to contest. Special categories: only art. 9(2)(a) or (g) | MUST; art. 22; [G] |
| AI-4 | Score sent to another party that relies on it strongly | The score itself can be the automated decision (CJEU C-634/21, 7/12/2023) | MUST; [J-SCH] |
| AI-5 | Explanation | Give the procedure and principles really used, in clear words. A formula or "trade secret" is not enough (CJEU C-203/22, 27/2/2025) | MUST; art. 15(1)(h); [J-DUN] |
| AI-6 | Training on user data or conversations | Legitimate interest is possible with strong safeguards: notice, objection without reason, pseudonymised or anonymised data. Not automatic | SHOULD; [C-AILI][E-AI] |
| AI-7 | Model trained on personal data called "anonymous" | Not by default. Extraction and output of personal data must be insignificant. Document it, with attack tests | SHOULD, strong; [E-AI][C-AIM] |
| AI-8 | Rights on a model | Same time limits. Best: retrain (can be periodic). Else output filters. Plan this at design | MUST (rights) / SHOULD (means); [C-AIR] |
| AI-9 | Third-party model | Check that it was not built with unlawfully processed data; keep the proof | SHOULD; [E-AI] |
| AI-10 | Scraping | Personal data stay protected when public. Exclude sensitive sources, respect robots.txt and CAPTCHA, minimise, inform | MUST (GDPR applies) / measures SHOULD, EDPB text is DRAFT (July 2026); [E-SCR] |
| AI-11 | Agents with memory and connected tools | Limit sources, rights and memory; show and delete memory; log actions. The CNIL note of 20/7/2026 is exploratory, not a rule | PRACTICE; [C-AGT] |
| AI-12 | EU AI Act duties | A separate law, with its own dates: `eu-ai-act.md` | info |
