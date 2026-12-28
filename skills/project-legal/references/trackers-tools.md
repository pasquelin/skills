# Audience tools, session replay, embedded content

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| TRK-9 | Configuration of this exemption (July 2025 tool) | Off: marketing measures, campaign and channel performance, advertising fraud, cohorts, even random ones (A/B test content), session replay, third-party integrations, fingerprint. First-party cookie, IP cut by at least the last byte, headers reduced, counts rounded to ten, processor contract | SHOULD (FR); [C-AUDT] |
| TRK-10 | Session replay (Hotjar, Clarity, FullStory, LogRocket, Sentry Replay…) | Always prior consent, no exemption. Specific notice at the first level of the banner. Mask everything by default (text, forms, images, mouse on numeric pads, chatbot content). Never passwords or bank data. Sample sessions. Not for retargeting. Keep: a few months (errors, UX), a few hours after the request is closed (support) | consent = MUST (FR reading of art. 82); the rest SHOULD; [C-REP] 5/11/2026 |
| TRK-11 | Embedded video, maps, social buttons | Block until consent (click-to-load with purposes + link to the supplier policy), or use a version without trackers | MUST if trackers; [C-CKF] |
| TRK-12 | CAPTCHA | Exempt only if used just for security. If the supplier reuses data or is not clear (CNIL names reCAPTCHA) → consent, or change the tool | SHOULD (FR); [C-CKF][C-DEV] |
| TRK-13 | Consent shared between devices of one account | Optional. Refusal and withdrawal must have the same scope and ease. Tell the scope before the choice and at login on a new device | SHOULD (FR); [C-MUL] 16/1/2026 |
| TRK-14 | "Pay or accept" wall | Case by case: real alternative, fair price. Large platforms: binary choice is usually not valid | SHOULD; [E-PAY] |
| TRK-15 | CNAME cloaking, server-side tagging | Does not remove the consent duty. CNIL advises against hiding who tracks | MUST (consent) / SHOULD; [E-53][C-CKR] |
| TRK-16 | Browser or OS setting used as consent | Not sufficient alone today | SHOULD (FR); [C-CKG] |
