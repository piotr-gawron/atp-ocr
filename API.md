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

**Response body:**
```json
{
  "number": "string",
  "vin": "string",
  "assigned_by": "string",
  "insulated_box": "string",
  "insulated_box_production_date": "string",  // format: MM.YYYY
  "issuing_authority": "string",
  "class": "string",
  "k_coefficient": "string",
  "valid_until": "string",  // format: MM.YYYY
  "date": "string",         // format: DD.MM.YYYY
  "document_type": "TUV" | "DNV" | "LT" | "KRA",
  "tests": [
    {
      "testing_station": "string",
      "report_number": "string"
    }
  ],
  "refrigeration_unit": {
    "type": "string",
    "serial_number": "string",
    "power": [
      {
        "temperature": "string",
        "power": "string"
      }
    ]
  }
}
```

**Errors:**
- `400` — File does not match any template
- `401` — Invalid or missing API key
- `500` — Processing failed (error detail included)
