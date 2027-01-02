# AgroTech PCD API Contract

Version: 1.1 (draft, awaiting team review)

## 1. General rules

- Base path: `/api/v1`
- Responses are JSON. Field names use `snake_case`.
- Times use ISO 8601 in UTC.
- IDs are text (UUID).
- Farmers do not log in. Expert endpoints require the header `X-Expert-Key`.
- Use HTTPS when deployed. Never put real keys in GitHub.

## 2. Fixed values

Crops: `pepper`, `onion`

Conditions the first model can return (class list still awaiting team and expert approval):

| Crop | Condition codes |
| --- | --- |
| pepper | `healthy`, `bacterial_leaf_spot`, `cercospora_leaf_spot`, `anthracnose`, `leaf_curl`, `nutrition_deficiency`, `powdery_mildew` |
| onion | `healthy`, `alternaria`, `bulb_blight`, `caterpillars`, `fusarium`, `virosis` |

| status | meaning | next_step |
| --- | --- | --- |
| `diagnosed` | confident result | `show_advice` |
| `low_confidence` | model is unsure | `retake_or_refer` |
| `unclear` | poor or unrelated photo | `retake_photo` |

## 3. GET /health

Checks that the server is running.

```json
{ "status": "ok", "model_version": "mock" }
```

## 4. POST /predict

Request: `multipart/form-data`

| Field | Type | Required | Rule |
| --- | --- | --- | --- |
| `image` | file | yes | JPEG or PNG, up to 5 MB |
| `consent` | boolean | yes | may the photo be stored for review and training? |

The farmer does not select the crop. The model detects it from the photo.

Response `200`:

```json
{
  "prediction_id": "7f3c2a10-1b2d-4c5e-9a8f-123456789abc",
  "crop": "onion",
  "status": "diagnosed",
  "condition": "alternaria",
  "condition_name": "Alternaria",
  "confidence": 0.87,
  "advice": ["Sample advice, awaiting expert review"],
  "next_step": "show_advice",
  "model_version": "mock",
  "created_at": "2026-12-26T16:00:00Z"
}
```

- `confidence` is from 0 to 1.
- For `low_confidence` and `unclear`: `condition` and `condition_name` are `null`, and `advice` is `[]`.
- The confidence cut-off is set after model testing.
- `crop` is `pepper` or `onion`, as detected. For `unclear`, `crop` is `null`.
- A photo of another crop or object returns `unclear`. The ML team must test that the model can do this.
- If `consent` is `false`, the photo is deleted after prediction.

## 5. POST /feedback

Request:

```json
{
  "prediction_id": "7f3c2a10-1b2d-4c5e-9a8f-123456789abc",
  "is_correct": false,
  "note": "Optional, up to 500 characters"
}
```

Response `201`:

```json
{ "feedback_id": "a1b2c3d4-0000-4000-8000-000000000001", "review_status": "pending" }
```

Only one feedback is allowed per prediction. A second one returns `409` `feedback_exists`.

## 6. Expert review

### GET /reviews?status=pending

Lists cases marked wrong or with low confidence.

```json
{
  "items": [
    {
      "prediction_id": "7f3c2a10-1b2d-4c5e-9a8f-123456789abc",
      "crop": "onion",
      "image_url": "/api/v1/images/7f3c2a10-1b2d-4c5e-9a8f-123456789abc",
      "predicted_condition": "alternaria",
      "confidence": 0.87,
      "farmer_note": "Optional comment"
    }
  ]
}
```

Only photos with consent can be reviewed. `image_url` also requires `X-Expert-Key`.

### POST /reviews/{prediction_id}

```json
{ "verdict": "corrected", "correct_condition": "fusarium", "comment": "Optional" }
```

`verdict` is `confirmed`, `corrected` or `rejected`. `correct_condition` is required for `corrected`.

Response `200`:

```json
{ "review_status": "completed" }
```

Only `confirmed` and `corrected` cases may join the training data.

## 7. Errors

```json
{ "error": { "code": "invalid_request", "message": "An image and consent are required." } }
```

| HTTP | code |
| --- | --- |
| 400 | `invalid_request` |
| 401 | `unauthorized` |
| 404 | `not_found` |
| 409 | `feedback_exists` |
| 413 | `image_too_large` |
| 415 | `unsupported_image_type` |
| 500 | `server_error` |

## 8. Not in the API

- History is saved on the phone.
- Referral to an extension officer is shown by the app.
- Retraining is done by the team, outside the API.

## 9. Still to decide

- How to detect `unclear` photos. The first model cannot yet, so the server returns `low_confidence` when unsure.
- Which extension officer contact the app shows.
- Whether healthy results show care advice.
