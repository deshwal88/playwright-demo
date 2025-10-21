Playwright Robot (Required Core) + Small API (Optional Challenge 2)

Prereqs:
 - Python 3.8+ (3.10 recommended)
 - pip

Setup:
1) Create & activate a virtualenv (recommended)
   python -m venv .venv
   source .venv/bin/activate   # mac/linux
   .venv\Scripts\activate      # windows

2) Install dependencies:
   pip install -r requirements.txt

3) Install Playwright browser binaries:
   playwright install

Configuration:
 - Credentials and product can be set via env vars or .env:
   SAUCE_USERNAME (default: standard_user)
   SAUCE_PASSWORD (default: secret_sauce)
   PRODUCT_TO_FIND (default: "Sauce Labs Backpack")
   HEADLESS (0 or 1; default 1)
   RETRY_COUNT, RETRY_DELAY

Run Required Core (CLI):
   python main.py

Run the optional API server:
   uvicorn api:app --reload

Then POST to:
  http://127.0.0.1:8000/run
  with JSON body:
    {"product": "Sauce Labs Backpack", "headless": true}

Files of interest:
 - main.py    (required core)
 - api.py     (optional challenge 2)
 - requirements.txt
 - README.md
