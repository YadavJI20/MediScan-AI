# MediScan AI — Enhancement Notes

## 1. Health Tools
Health Tools are available both as tabs and direct routes so each feature can be opened/bookmarked independently:
- Expiry Alerts: `/tools/expiry`
- Reminders: `/tools/reminders`
- Adherence: `/tools/adherence`
- Caregiver: `/tools/caregiver`
- AI Search: `/tools/ai-search`
- Interaction Check: `/tools/interaction`
- Doctor Report: `/tools/report`

The UI now shows API errors and loading states instead of appearing blank.

## 2. Multi-language UI
Languages:
- English
- Hindi
- Marathi

Use the language selector in the top bar. The selection is stored in `localStorage` as `mediscan_language`.

## 3. Enhanced AI Search
The backend `/assistant` endpoint now performs intent-aware retrieval across:
- medicine name
- composition
- manufacturer
- batch number
- strength
- manufacturing date
- expiry date
- OCR text

Natural-language expiry intents include expired, near expiry, valid and unknown expiry. It also supports expiry month/year patterns such as `10/2026`.

This remains a record-search assistant, not a clinical advice system.

## Latest major-project upgrades
- Fixed optional LLM JSON parsing (`re` import + fenced JSON handling).
- LLM can improve medicine-label extraction and answer natural-language questions over saved medicine records.
- Added an offline interaction screening service with severity, matched medicines and common interaction/category rules.
- Dashboard statistics, alert rows, quick actions and Health Tools shortcuts are now real links/routes.
- Interaction UI now handles validation, backend errors and structured findings.
- LLM remains optional: without API credentials, OCR/regex and deterministic search continue to work.
