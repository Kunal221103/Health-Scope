# Health Scope

A full-stack medical report review prototype. Upload a PDF or image to extract text and display an AI-generated summary and reported parameters.

## Architecture

- React and TypeScript frontend
- Express backend that forwards uploads to the analysis service
- FastAPI service using PyMuPDF and Tesseract OCR for text extraction
- Gemini API for generating structured summaries

## Setup

Requirements include Node.js, Python 3.10+, and Tesseract OCR for scanned reports.

1. In `python-service`, create a Python virtual environment and install `requirements.txt`. Copy `.env.example` to `.env` and set `GEMINI_API_KEY` for AI summaries. Set `TESSERACT_CMD` if Tesseract is not on your PATH.
2. Start the analysis service from `python-service` with `uvicorn main:app --host 127.0.0.1 --port 5000`.
3. In `backend`, run `npm ci` and `npm run dev`. The API listens on port 3000.
4. In `frontend`, run `npm ci` and `npm run dev`. Open http://localhost:5173.

Without a Gemini key, the service returns a manual-review fallback. Scanned reports require a working Tesseract installation.

## Privacy and limitations

The analysis service sends extracted report text to Google's Gemini API when configured. Obtain appropriate consent and review the provider's data handling before using any sensitive information. Use synthetic reports for development. This prototype is intended for informational review and does not provide a medical diagnosis. Clinical decisions require a qualified professional.

Do not commit API keys, patient reports or environment files. The repository excludes these files by default. The local services are intended for development and need authentication, security review and appropriate privacy controls before deployment.
