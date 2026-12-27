# Contributing to Trinetra

Thanks for your interest in contributing to Trinetra — a real-time, AI-powered fake news detection and verification platform.

This guide covers how to set the project up locally, run each service, and submit a change that can be reviewed quickly.

## Repository layout

Trinetra is three cooperating services plus a root manifest:

```
trinetra_frontend/   React 18 + Vite SPA — the user-facing dashboard
trinetra_ml/         FastAPI verification microservice + pytest suite in trinetra_ml/tests
trinetra_backend/    Django REST backend (the `news` app)
package.json         root manifest declaring the @realitydefender/realitydefender npm dependency
```

The ML service verifies content against Gemini AI, HuggingFace NLP, Google Fact Check, NewsAPI, and Reality Defender.

## Prerequisites

- Git
- Node.js and npm (the frontend builds with Vite)
- Python 3 and pip

## Setting up and running the ML microservice (`trinetra_ml`)

```bash
python -m venv .venv-ml
source .venv-ml/bin/activate        # Windows: .venv-ml\Scripts\activate
pip install -r trinetra_ml/requirements.txt
pip install pytest                   # test runner used by CI
```

Environment variables: `GEMINI_API_KEY` (required for image OCR and AI analysis) and optional `GEMINI_MODEL` (defaults to `gemini-2.5-flash-lite`). The remaining provider keys (HuggingFace, Google Fact Check, NewsAPI, Reality Defender) are documented in README.md.

Start it from the repository root:

```bash
uvicorn trinetra_ml.main:app --reload
```

The service listens on http://127.0.0.1:8000. CORS is configured with a wildcard origin, so the Vite dev server can reach it from any port.

Public endpoints: `GET /`, `GET /health`, `POST /analyze` (`{"text": ...}` or `{"url": ...}`), and `POST /analyze-image` (multipart upload; JPG/PNG/WebP/GIF up to 8 MB).

Run the test suite from the repository root — CI runs the same suite on every push and pull request:

```bash
python -m pytest trinetra_ml/tests -v
```

Run it from the root so the `trinetra_ml` package resolves for `from trinetra_ml.main import app`.

## Setting up and running the frontend (`trinetra_frontend`)

```bash
cd trinetra_frontend
npm install
npm run dev
```

Google sign-in is wired through `GoogleOAuthProvider` and needs `VITE_GOOGLE_CLIENT_ID` in `trinetra_frontend/.env` (see README.md). Other scripts: `npm run build` (production build) and `npm run preview`. The frontend has no test script; run `npm run build` before submitting to catch compile errors.

## Setting up and running the Django backend (`trinetra_backend`)

```bash
cd trinetra_backend
python -m venv .venv-be
source .venv-be/bin/activate
pip install -r requirements.txt
python manage.py check
python manage.py migrate
python manage.py runserver
```

Environment variables are read with python-decouple; the required values are documented in README.md. Never commit `.env` files or real API keys.

## Running everything together

Start each service in its own terminal. README.md's quick start documents the verified setup and ports.

## Submitting a change

1. Fork the repository and create a branch with a short kebab-case name, e.g. `fix/image-upload-timeout` or `docs/contributing-guide`. One concern per branch.
2. Make your change, keeping it focused — one coherent change per pull request.
3. Commit with conventional commits, matching the existing history: `feat:`, `fix:`, `docs:`, `ci:`, `test:` with an optional scope, e.g. `fix(ml): reject oversized images before OCR`.
4. Before opening the pull request, verify:
   - `python -m pytest trinetra_ml/tests -v` passes from the repository root.
   - `npm run build` succeeds in `trinetra_frontend`.
   - `python manage.py check` passes in `trinetra_backend`.
   - No secrets, `.env` files, or local credentials are committed.
5. Open the pull request against the default branch and describe what changed, why, and how you verified it. GitHub Actions runs the ML pytest suite on push and pull request automatically.

## Code style

- Indentation: 2 spaces in frontend files (JS/JSX/JSON/CSS/HTML), 4 spaces in Python. Match the file you are editing.
- Frontend: React function components; use the Tailwind utility classes and the shared component classes in `trinetra_frontend/src/index.css` (`btn-primary`, `card`, `input-field`, ...) instead of ad-hoc styling.
- ML service: keep the `AnalyzeResponse` response model stable — the frontend depends on its fields. Add new fields as `Optional` with defaults rather than renaming or removing existing ones.
- Backend: follow the existing Django app conventions in `trinetra_backend/news`.

## License

Trinetra is MIT licensed. By submitting a pull request you agree your contributions are licensed under the same terms.
