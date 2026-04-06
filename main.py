from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime
from typing import Optional


app = FastAPI(title="My First FastAPI App", description="A simple FastAPI app", version="1.0.0")

# In-memory db for AI model prediction
preditions_db = []
alerts_storage = []
alert_counter = 1

class Alert(BaseModel):
    title: str
    severity: str  # low, medium, high, critical
    source: str
    timestamp: Optional[datetime] = None  # auto-set if not provided
    acknowledged: bool = False


@app.get("/")
def read_root():
    return {"message": "Welcome to my FastAPI app"}

@app.get("/predictions")
def get_all_predictions():
    return {"count": len(preditions_db), "data": preditions_db}

@app.post("/predictions")
def create_predictions(prediction: dict):
    preditions_db.append(prediction)
    return {"message": "Prediction stored", "id": len(preditions_db)-1}

@app.put("/predictions/{prediction_id}")
def update_prediction(prediction_id: int, updated_prediction: dict):
    if prediction_id >= len(preditions_db):
        return {"error": "Prediction not found"}

    updated_prediction['timestamp'] = updated_prediction.timestamp or datetime.now()
    preditions_db[prediction_id] = updated_prediction    
    return {"message": f"Prediction {prediction_id} updated", "id": prediction_id}

@app.delete("/predictions/{prediction_id}")
def delete_prediction(prediction_id: int):
    if prediction_id >= len(preditions_db):
        return {"error": "Prediction not found"}
    removed = preditions_db.pop(prediction_id)
    return {"message": f"Prediction {prediction_id} deleted", "data": removed}

# Path parameter
# http://localhost:8000/alerts/42
""" @app.get("/alerts/{alert_id}")
def get_alert_by_id(alert_id:int):
    # add DB Processing
    return {"alert_id": alert_id, "message": f"Details for alert {alert_id}"} """

# Query parameters
# http://localhost:8000/search?severity=critical&limit=20
@app.get("/search")
def search_alerts(severity: str = "medium", limit: int = 5):
    # add DB Processing
    return {"severity": severity, "limit": limit, "result": []}

# New endpoint using Pydantic Model
@app.post("/alerts")
def create_alert(alert: Alert):
    global alert_counter
    alert_dict = alert.dict()
    alert_dict["id"] = alert_counter
    alert_counter += 1
    alert_dict['timestamp'] = alert.timestamp or datetime.now()
    alerts_storage.append(alert_dict)
    return alert_dict

@app.get("/alerts")
def list_alerts(limit: int = 10, skip: int = 0):
    return {"alerts": alerts_storage[skip:skip+limit], "total": len(alerts_storage)}     

@app.get("/alerts/{alert_id}")
def get_alert_by_id(alert_id:int):
    for alert in alerts_storage:
        if alert["id"] == alert_id:
            return alert
    return {"error": "Alert not found"}, 404

@app.put("/alerts/{alert_id}")
def update_alert(alert_id: int, updated_alert: Alert):
    for idx, alert in enumerate(alerts_storage):
        if alert["id"] == alert_id:
            alerts_storage[idx].update(updated_alert.dict())
            alerts_storage[idx]["id"] = alert_id
            return alerts_storage[idx]
    return {"error": "Alert not found"}, 404

@app.delete("/alerts/{alert_id}")
def delete_alert(alert_id: int):
    for idx, alert in enumerate(alerts_storage):
        if alert["id"] == alert_id:
            removed = alerts_storage.pop(idx)
            return {"message": f"Alert {alert_id} deleted", "alert": removed}
    return {"error": "Alert not found"}, 404

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "alerts_count": len(alerts_storage)
        }   