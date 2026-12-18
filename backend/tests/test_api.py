from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_create_appliance_and_analyse():
    household = client.post("/api/households", json={
        "state": "Maharashtra", "city": "Pune", "discom": "Experimental DISCOM",
        "consumer_category": "Residential", "sanctioned_load": 5,
        "smart_meter_available": True, "monthly_bill": 1800,
        "monthly_consumption": 240, "consent_given": True
    })
    assert household.status_code == 201
    household_id = household.json()["id"]

    appliance = client.post(f"/api/households/{household_id}/appliances", json={
        "appliance_type": "Washing machine", "quantity": 1, "rated_power": 500,
        "average_operating_hours": 1.5, "operating_frequency": "weekly",
        "required_duration": 1.5, "preferred_start_time": "18:00",
        "preferred_end_time": "20:00", "is_flexible": True,
        "is_essential": False
    })
    assert appliance.status_code == 201

    result = client.post(f"/api/households/{household_id}/analyse")
    assert result.status_code == 200
    body = result.json()
    assert body["baseline_monthly_consumption"] > 0


def test_household_validation():
    response = client.post("/api/households", json={
        "state": "", "city": "Pune", "discom": "DISCOM",
        "consumer_category": "Residential", "sanctioned_load": 5,
        "smart_meter_available": False, "monthly_bill": 100,
        "monthly_consumption": 100, "consent_given": True
    })
    assert response.status_code == 422
