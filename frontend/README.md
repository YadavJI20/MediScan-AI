# MediScan AI Frontend

This frontend matches the existing Flask backend routes in the provided backend ZIP.

## Install / run

```bash
npm install
```

Create `.env` from `.env.example`:

```env
VITE_API_BASE_URL=http://127.0.0.1:5000
```

Then:

```bash
npm run dev
```

## Backend API used

- POST `/register`
- POST `/login`
- GET `/profile`
- POST `/upload-document`
- POST `/process-document`
- GET `/my-documents`
- GET `/document/:id`
- POST `/upload-medicine`
- GET `/my-medicines`
- GET `/medicine/:id`
- GET `/search-medicines?q=...`
- DELETE `/medicine/:id`

JWT is stored in `localStorage` as `mediscan_token` and automatically sent as `Authorization: Bearer <token>`.

## Structure

```text
src/
  pages/
    Dashboard.jsx
    Dashboard.css
    DocumentDetails.jsx
    Documents.css
    Documents.jsx
    Login.jsx
    Medicines.css
    Medicines.jsx
    MedicineScanner.css
    MedicineScanner.jsx
    PrescriptionScanner.css
    PrescriptionScanner.jsx
    Profile.css
    Profile.jsx
    Register.jsx
    Search.css
    Search.jsx
  services/
    api.js
  App.css
  App.jsx
  index.css
  main.jsx
```

The page-specific CSS files are intentionally not imported because the complete styling is centralized in `App.css`; the files are included so the requested structure remains compatible with your existing project.
