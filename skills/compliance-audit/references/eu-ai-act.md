# EU AI Act: scope, prohibited uses, transparency

Applies when: the product calls or contains a model (LLM API, image or voice generation, trained classifier), and people in the EU use it or its output.

High-risk uses and general-purpose models: `eu-ai-act-high-risk.md`. State of the law: 27/12/2026.

## Scope and role

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| AIA-1 | Model SDK, weights, `predict()`; or only fixed rules, SQL, averages | AI system = it infers its output from input. Rules written only by people: out | MUST; art. 3(1), recital 12; [AIA-G]. Examples SHOULD; [AIA-D] |
| AIA-2 | Who builds, whose name is on it | **Provider**: develops it, or has it developed, and supplies it or uses it under its own name, even free. An own chatbot on a model API counts. **Deployer**: uses it at work | MUST; art. 3(3)(4); [AIA-G][AIA-T] |
| AIA-3 | Company outside the EU | Covered if it supplies the EU market, or if the output is used in the EU | MUST; art. 2(1); [AIA-G] |
| AIA-4 | Open-source licence, private use, research | Open source stays covered for art. 5, art. 50 and high risk. Private use frees the user, not the provider. Pure research, tests before release: out | MUST; art. 2(6)(8)(10)(12); [AIA-G] |

## Prohibited (art. 5)

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| AIA-5 | Emotion from face, voice or typing, of staff, candidates, students | Forbidden, except medical or safety reasons. Text-only sentiment is not biometric | MUST; art. 5(1)(f); [AIA-G][AIA-P] |
| AIA-6 | Face scraping; face or voice used to infer race, religion, politics, union, sexuality | Forbidden: untargeted scraping for a face database; this inference | MUST; art. 5(1)(e)(g); [AIA-G] |
| AIA-7 | Prompts or scores that deceive, target age, disability or poverty; social score | Forbidden if it distorts behaviour with likely significant harm; or if the score causes unrelated or disproportionate bad treatment | MUST; art. 5(1)(a)(b)(c); [AIA-G] |
| AIA-8 | Image, video, voice generator: undress, face swap, open prompt | Forbidden: realistic intimate content of an identifiable person without explicit consent; child abuse material. Also when foreseeable and without adequate safeguards | MUST since 2/12/2026; art. 5(1)(ba)(bb), 5(1a); [AIA-G]. Guide: draft [AIA-N] |
| AIA-9 | Crime prediction; live face search for police | Forbidden if based only on profiling; live search: narrow exceptions | MUST; art. 5(1)(d)(h); [AIA-G] |

## Transparency (art. 50) and literacy

| Rule | Look at | Requirement | Status, article, source |
|---|---|---|---|
| AIA-10 | Chat, voice bot, agent that writes to people | Provider: say it is an AI at the first interaction, unless obvious. Terms of use alone are not enough | MUST since 2/8/2026; art. 50(1)(5); [AIA-G][AIA-T] |
| AIA-11 | Export of generated image, audio, video, text | Provider: machine-readable mark **and** a way to detect it. Out: standard editing, no substantial change; source code | MUST; since 2/12/2026 also for systems marketed before 2/8/2026; art. 50(2), 111(4); [AIA-G][AIA-T] |
| AIA-12 | Metadata stripped at upload or resize | Two layers (metadata + watermark); keep existing marks | PRACTICE, voluntary code; [AIA-C] |
| AIA-13 | Published deepfake; AI text on public matters | Deployer: visible label. Text: none if real human review and editorial responsibility | MUST since 2/8/2026; art. 50(4); [AIA-G] |
| AIA-14 | Emotion or biometric category (age, gender) by camera | Deployer: inform the people exposed | MUST since 2/8/2026; art. 50(3); [AIA-G] |
| AIA-15 | Staff who use or build AI | Take measures to support AI literacy. No level, no certificate required | MUST; art. 4; [AIA-G][AIA-L] |
| AIA-16 | Risk | Fines up to €35M or 7% (art. 5), €15M or 3% (art. 50): the higher; SMEs: the lower | MUST; art. 99; [AIA-G] |
