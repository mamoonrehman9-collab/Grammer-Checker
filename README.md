# GrammarLens

GrammarLens is an English grammar, spelling, and writing-style checker built as an NLP course project. It identifies common writing mistakes, explains detected issues, and provides one-click corrections.

**Live Demo:** https://grammarlens-red.vercel.app/

## Features

### Grammar and Spelling
- Spelling detection using `pyspellchecker` and a custom list of common misspellings.
- 18 grammar rule groups covering:
  - A / an usage by sound
  - Subject-verb agreement
  - Confused words (their / there, its / it's)
  - Verb forms and tenses
  - Double negatives
  - Punctuation and spacing
  - Other common grammar mistakes
- One-click fixes and a Fix All option.

### Writing Style
- Filler word detection
- Wordy phrase suggestions
- Cliché detection
- Passive voice hints
- Flesch readability score

### Web Application
- Highlighted text preview
- Grammar and spelling issue list
- Copy corrected text
- History and analytics
- Browser-based demo sign-in and sign-up screens

### Chrome Extension

The `extension` folder contains a Chrome extension connected to the live GrammarLens API.

Features include:
- Toolbar popup for checking text.
- Right-click context menu option: **Check with GrammarLens**.
- Floating GrammarLens panel on supported text fields and editable areas.
- Suggestions and one-click fixes.
- Fixes powered by the live API.

**Install the extension:**
1. Open `chrome://extensions` in Chrome.
2. Enable Developer mode.
3. Click **Load unpacked**.
4. Select the project's `extension` folder.

## How It Works

GrammarLens uses a rule-based NLP engine.

- `engine.py` — grammar, spelling, and style analysis.
- `main.py` — FastAPI backend and API endpoints.
- `public/index.html` — web application frontend.
- `extension/` — Chrome extension files.
- `test_engine.py` — engine evaluation and regression tests.

The API endpoint used by the application and extension is:

`https://grammarlens-red.vercel.app/api/check`

The backend includes CORS support so the Chrome extension can communicate with the API.

## Evaluation

The engine was evaluated using a custom set of 55 test sentences.

| Metric | Result |
|---|---:|
| True Positives | 47 |
| False Positives | 0 |
| False Negatives | 0 |
| Precision | 1.00 |
| Recall | 1.00 |
| F1 Score | 1.00 |

An additional 10 regression tests cover common verb-form and subject-verb agreement errors.

**Note:** These test sentences were designed around the implemented rules, so the results are optimistic. A more independent evaluation should use an external dataset such as JFLEG or CoNLL-2014.

Run the tests with:

```bash
python test_engine.py
```

## Limitations

- The rule-based engine relies on patterns and does not fully understand context.
- It may not detect a correctly spelled word used in the wrong context, such as `form` instead of `from`.
- Sign-in and sign-up are browser-only demos and do not use a real authentication database.
- Grammar suggestions may occasionally overlap.

## Run Locally

Create and activate a virtual environment:

```bash
python -m venv venv
venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the backend:

```bash
python -m uvicorn main:app --reload
```

Open the application:

`http://127.0.0.1:8000`

API health check:

`http://127.0.0.1:8000/api/health`

## Tech Stack

- Python
- FastAPI
- pyspellchecker
- Regular Expressions
- HTML
- CSS
- JavaScript
- Chrome Extension APIs
- Vercel

## Deployment

The web application and API are deployed on Vercel.

**Live URL:** https://grammarlens-red.vercel.app/