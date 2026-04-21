# Frontend

The frontend is a Streamlit app for uploading PDFs, selecting local documents, reading summaries, and asking questions.

Run it after the backend is available at `http://127.0.0.1:8000`:

```powershell
streamlit run frontend/app.py --server.address 127.0.0.1 --server.port 8501
```

The frontend reads the backend URL from `FRONTEND_API_URL` and falls back to:

```text
http://127.0.0.1:8000
```
