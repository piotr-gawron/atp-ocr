# API Reference

## Running

```bash
python api.py
```

Server starts on `http://0.0.0.0:8000`.

## Authentication

All endpoints require a Bearer token set in `.env`:

```
API_KEY=your-secret-key-here
```

Pass it in the `Authorization` header:

```
Authorization: Bearer your-secret-key-here
```

## Endpoints

### POST /ocr/api/certificate

Parse an ATP certificate from a PDF file.

**Request:**
- Content-Type: `multipart/form-data`
- Body: `file` — PDF file

**Response:** JSON with extracted certificate data.

**Example:**
```bash
curl -X POST http://localhost:8000/ocr/api/certificate \
  -H "Authorization: Bearer your-secret-key-here" \
  -F "file=@certificate.pdf"
```

**Errors:**
- `401` — Invalid or missing API key
