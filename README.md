# AgriAdvisor AI — Login, User and Admin Edition

## What this version does

- The first screen is a login page with separate **User Login** and **Admin Login** tabs.
- Users can create an account, sign in, use the AI Advisor, upload agricultural documents, and view/clear their own search history.
- Administrators sign in with the configured admin username and password.
- Both users and administrators can upload PDF, DOCX and TXT documents.
- Every successful upload is automatically saved, extracted, chunked and indexed as **active**. It is immediately available to the AI Advisor. There is no review or activation workflow.
- Only administrators can see the full document inventory, download stored originals, and permanently delete documents.
- Agricultural photo backgrounds are applied to the login screen and each application page. A translucent overlay keeps the content readable.
- User accounts, document metadata and search history are stored in SQLite.

## 1. Configure administrator login (Windows PowerShell)

Open PowerShell in the project folder and set your admin credentials before starting Streamlit:

```powershell
$env:AGRIADMIN_USERNAME = "admin"
$env:AGRIADMIN_PASSWORD = "Choose-A-Strong-Unique-Password"
```

Do not share the password or commit it to Git. The admin login is disabled if these credentials are not configured.

For persistent local configuration, create `.streamlit/secrets.toml` (do not commit this file):

```toml
AGRIADMIN_USERNAME = "admin"
AGRIADMIN_PASSWORD = "Choose-A-Strong-Unique-Password"
```

## 2. Install and run

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL shown by Streamlit, normally `http://localhost:8501`.

## 3. User workflow

1. On the opening page, select **User Login**.
2. Create a user account if this is the first visit.
3. Sign in with the username and password.
4. Use **AI Advisor**, **Upload Documents**, **My Search History**, and **Crop Library**.
5. Uploaded documents are indexed and made available to the AI Advisor immediately.

## 4. Administrator workflow

1. On the opening page, select **Admin Login**.
2. Sign in using `AGRIADMIN_USERNAME` and `AGRIADMIN_PASSWORD`.
3. Open **Admin Dashboard**.
4. View all uploaded documents, download originals, or permanently delete documents.
5. Administrators can also upload from **Upload Documents** or the Admin Dashboard.

## 5. Notes

- User history is associated with the signed-in username.
- User-uploaded documents are automatically active. Only an authenticated administrator can view the complete document inventory and delete stored documents.
- Page background photographs are loaded from Unsplash, so the computer running the browser needs an internet connection to display them.
- This is an academic prototype. Before public deployment, add HTTPS, login rate limiting, secure secret management, backups and a production authentication/database setup.
- Scanned PDFs may require OCR, which is not included.
- Verify crop disease, pesticide and fertilizer decisions with qualified local agricultural experts.

## Project files

- `app.py` — Streamlit interface, login, page navigation, uploads and admin dashboard.
- `database.py` — SQLite persistence for accounts, documents, chunks and search history.
- `rag_engine.py` — document extraction, chunking and retrieval.
- `crop_data.py` — crop reference information.
- `data/knowledge_base/` — uploaded documents (created automatically).
- `data/agriadvisor.db` — SQLite database (created automatically).
