# MediScan AI — Enhanced Roadmap Build

This build keeps the existing React/Vite + Flask/MySQL architecture and adds the roadmap features without changing the existing authentication flow.

## Main features
- Login/Register + JWT
- Prescription scanner: JPG/PNG/PDF
- Medicine scanner: multi-pass EasyOCR + regex parser
- Medicine MFG/EXP extraction with formats preserved (e.g. `08/2025`, `10/2026`, `15/08/2025`)
- Medicine library, details, edit/correction, delete, search
- Expiry status + dashboard/expiry alerts
- Reminders + refill date
- Adherence logging
- Caregiver records with permission field
- Natural-language saved-medicine assistant
- Optional LLM structured medicine extraction (falls back to regex automatically)
- Prescription OCR summary endpoint
- Demo interaction checker (explicitly non-clinical/incomplete)
- Doctor-shareable printable report

## Run backend
```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Make sure MySQL database `mediscan_ai` exists. The default DB URI remains compatible with the original project; use `MEDISCAN_DB_URI` to override it.

## Run frontend
```bash
cd frontend
npm install
npm run dev
```

Optional frontend API override:
```env
VITE_API_BASE_URL=http://127.0.0.1:5000
```

## Optional LLM extraction
Set these backend environment variables. If they are empty, the app works using EasyOCR + regex only.
- `MEDISCAN_LLM_API_KEY`
- `MEDISCAN_LLM_ENDPOINT`
- `MEDISCAN_LLM_MODEL`

## Important medicine-scan note
For MFG/EXP detection, take a close, straight, well-lit photo where the printed `MFG/MFD` and `EXP` text is readable. The parser deliberately does not invent dates. If OCR misses a date, the medicine details page allows manual correction.

## Database
`db.create_all()` creates the new reminder, adherence and caregiver tables automatically. Existing data is not intentionally deleted.


## Latest UI enhancements
- Health Tools now have direct routes:
  - `/tools/expiry`
  - `/tools/reminders`
  - `/tools/adherence`
  - `/tools/caregiver`
  - `/tools/ai-search`
  - `/tools/interaction`
  - `/tools/report`
- Health Tool screens now include loading, error, refresh and empty states instead of silently failing.
- Added UI language selector with English, Hindi and Marathi. Selection is stored in browser localStorage.
- AI Search now supports natural-language retrieval for medicine name, composition, manufacturer, batch, strength, expiry date/month, expired medicines, near-expiry medicines, valid medicines and unknown-expiry records.
- Search page now offers AI Search and Exact Search modes with quick natural-language suggestions.

### AI Search examples
Try:
- `Show expired medicines`
- `Show medicines expiring soon`
- `Find paracetamol`
- `Find batch AB123`
- `Show medicines expiring in 10/2026`
- `Show medicines from XYZ Pharma`

### Important
The AI Search feature is a retrieval/search assistant over records saved in the user's own MediScan account. It does not provide diagnosis, treatment recommendations or a complete clinical drug database.


## LLM / Generative AI setup

The project supports an optional OpenAI-compatible LLM endpoint. The application remains functional with OCR + regex + deterministic search if the LLM is not configured.

1. Copy `backend/.env.example` to `backend/.env`.
2. Set:
   - `MEDISCAN_LLM_API_KEY` = your provider API key
   - `MEDISCAN_LLM_ENDPOINT` = your provider's chat-completions endpoint
   - `MEDISCAN_LLM_MODEL` = the model name supported by your provider
3. Restart the Flask backend.

LLM is used for:
- improving missing medicine-label fields after OCR/regex extraction
- natural-language answers over the user's saved medicine records
- concise record-based AI explanations

The LLM is instructed not to invent medicine records or provide diagnosis/treatment instructions.

## Enhanced interaction checker

`/interaction-check` now returns:
- matched medicines
- severity (`high`, `moderate`, or `none`)
- interaction effect/message
- overall risk screening

It includes a larger offline educational rule set and duplicate/overlapping NSAID screening. It is not a complete clinical interaction database; users should verify combinations with a pharmacist or doctor.

## Dashboard navigation

Dashboard statistics, expiry-alert rows, quick actions, AI search, interaction checker, report, reminders, adherence and caregiver shortcuts now point to real React Router routes.
