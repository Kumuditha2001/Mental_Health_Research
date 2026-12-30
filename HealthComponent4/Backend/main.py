from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from model_utils import predict_range
from datetime import datetime

app = FastAPI(
    title="Student Stress Forecast API",
    description="Serve labeled (human-readable) student forecasts",
    version="2.0.0"
)

# --------------------------------
# Temporary in-memory storage
# --------------------------------
forecasts = {}


# --------------------------------
# Helpers: move the forecast window so it starts today
# --------------------------------
def _to_dt(value):
    if isinstance(value, str):
        value = datetime.fromisoformat(value.replace("Z", "+00:00"))
    elif hasattr(value, "to_pydatetime"):
        value = value.to_pydatetime()
    if value.tzinfo is not None:
        value = value.replace(tzinfo=None)
    return value


def _shifted_doc(doc):
    """Return a copy of the stored forecast with dates moved to start today."""
    preds = doc["predictions"]
    if not preds:
        return doc

    first = min(_to_dt(p["date"]) for p in preds)
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    offset = today - first

    shifted = []
    for p in preds:
        q = dict(p)
        q["date"] = (_to_dt(p["date"]) + offset).isoformat()
        shifted.append(q)

    out = dict(doc)
    out["predictions"] = shifted
    return out


# --------------------------------
# Request Schema
# --------------------------------
class PredictionRequest(BaseModel):
    student_id: int = Field(..., example=1)
    start_date: str = Field(..., example="2026-03-01")
    end_date: str = Field(..., example="2026-05-29")


# --------------------------------
# POST: Generate Forecast
# --------------------------------
@app.post("/forecast")
def forecast(req: PredictionRequest):

    try:
        df = predict_range(
            student_id=req.student_id,
            start_date=req.start_date,
            end_date=req.end_date
        )

        doc = {
            "student_id": req.student_id,
            "start_date": req.start_date,
            "end_date": req.end_date,
            "prediction_count": len(df),
            "predictions": df.to_dict(orient="records"),
            "created_at": datetime.utcnow().isoformat()
        }

        forecasts[req.student_id] = doc

        return {
            "message": "Forecast generated successfully",
            "data": doc
        }

    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# --------------------------------
# GET: All Forecasts for Student (dates start today)
# --------------------------------
@app.get("/forecast/{student_id}")
def get_forecasts(student_id: int):

    result = forecasts.get(student_id)

    if not result:
        raise HTTPException(
            status_code=404,
            detail="No forecast found"
        )

    return {
        "student_id": student_id,
        "count": 1,
        "results": [_shifted_doc(result)]
    }


# --------------------------------
# GET: Latest Forecast
# --------------------------------
@app.get("/forecast/{student_id}/latest")
def get_latest_forecast(student_id: int):

    result = forecasts.get(student_id)

    if not result:
        raise HTTPException(
            status_code=404,
            detail="No forecast found"
        )

    return _shifted_doc(result)


# --------------------------------
# GET: Forecast by Date Range
# --------------------------------
@app.get("/forecast/{student_id}/range")
def get_forecast_by_range(
    student_id: int,
    start_date: str,
    end_date: str
):

    stored = forecasts.get(student_id)

    if not stored:
        raise HTTPException(
            status_code=404,
            detail="No forecast found"
        )

    doc = _shifted_doc(stored)

    try:
        start_dt = datetime.fromisoformat(start_date)
        end_dt = datetime.fromisoformat(end_date)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid date format. Use YYYY-MM-DD."
        )

    if start_dt > end_dt:
        raise HTTPException(
            status_code=400,
            detail="Start date must be before end date."
        )

    filtered = []

    for p in doc["predictions"]:
        prediction_date = _to_dt(p["date"])

        if start_dt <= prediction_date <= end_dt:
            filtered.append(p)

    if not filtered:
        raise HTTPException(
            status_code=404,
            detail="No predictions available in this date range"
        )

    return {
        "student_id": student_id,
        "start_date": start_date,
        "end_date": end_date,
        "count": len(filtered),
        "predictions": filtered
    }


# --------------------------------
# POST: Bulk Forecast for 10 Students
# --------------------------------
@app.post("/script")
def run_bulk_forecast():

    students = list(range(1, 11))
    results_summary = []

    for student_id in students:

        try:
            df = predict_range(
                student_id=student_id,
                start_date="2026-03-01",
                end_date="2026-05-29"
            )

            doc = {
                "student_id": student_id,
                "forecast_type": "3_month",
                "prediction_count": len(df),
                "predictions": df.to_dict(orient="records"),
                "generated_at": datetime.utcnow().isoformat()
            }

            forecasts[student_id] = doc

            results_summary.append({
                "student_id": student_id,
                "status": "generated"
            })

        except Exception as e:
            results_summary.append({
                "student_id": student_id,
                "status": "failed",
                "error": str(e)
            })

    return {
        "message": "Bulk forecast completed",
        "total_students": len(students),
        "results": results_summary
    }


# --------------------------------
# Auto-generate forecasts when the server starts
# --------------------------------
@app.on_event("startup")
def preload_forecasts():
    try:
        result = run_bulk_forecast()
        failed = [r for r in result["results"] if r["status"] == "failed"]
        print(f"Forecasts preloaded: {len(result['results']) - len(failed)} generated, {len(failed)} failed")
        for r in failed:
            print("  failed:", r["student_id"], r.get("error"))
    except Exception as e:
        print("Preload failed:", e)