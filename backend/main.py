import json
import secrets
from datetime import date, datetime
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app import models
from app.schemas import *
from app.engines.energy import appliance_daily_kwh, appliance_monthly_kwh
from app.engines.optimisation import shifted_for_cheaper_window

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Household Energy Optimisation Platform", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])


def orm_out(obj, schema):
    return schema.model_validate(obj, from_attributes=True)


@app.on_event("startup")
def seed_tariff():
    db = next(get_db())
    try:
        if db.query(models.Tariff).count() == 0:
            db.add(models.Tariff(
                state="Maharashtra", discom="Experimental DISCOM", consumer_category="Residential",
                minimum_sanctioned_load=0, maximum_sanctioned_load=50, smart_meter_required=False,
                tariff_name="Residential ToD sample", base_energy_rate=7.5,
                adjustment_type="percentage", adjustment_percentage=-15,
                start_time="22:00", end_time="06:00", effective_from=date.today(),
                source_reference="MVP demonstration tariff; replace with a verified tariff order"
            ))
            db.commit()
    finally:
        db.close()


@app.post("/api/households", response_model=HouseholdOut, status_code=201)
def create_household(payload: HouseholdIn, db: Session = Depends(get_db)):
    if not payload.consent_given:
        raise HTTPException(status_code=422, detail="Consent is required to save household information")
    code = "HH-" + secrets.token_hex(4).upper()
    household = models.Household(household_code=code, **payload.model_dump())
    db.add(household)
    db.commit()
    db.refresh(household)
    return household


@app.get("/api/households", response_model=list[HouseholdOut])
def list_households(db: Session = Depends(get_db)):
    return db.query(models.Household).order_by(models.Household.id.desc()).all()


@app.get("/api/households/{household_id}", response_model=HouseholdOut)
def get_household(household_id: int, db: Session = Depends(get_db)):
    item = db.get(models.Household, household_id)
    if not item:
        raise HTTPException(404, "Household not found")
    return item


@app.put("/api/households/{household_id}", response_model=HouseholdOut)
def update_household(household_id: int, payload: HouseholdIn, db: Session = Depends(get_db)):
    item = db.get(models.Household, household_id)
    if not item:
        raise HTTPException(404, "Household not found")
    for key, value in payload.model_dump().items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item


@app.delete("/api/households/{household_id}", status_code=204)
def delete_household(household_id: int, db: Session = Depends(get_db)):
    item = db.get(models.Household, household_id)
    if not item:
        raise HTTPException(404, "Household not found")
    db.delete(item)
    db.commit()


@app.post("/api/households/{household_id}/appliances", response_model=ApplianceOut, status_code=201)
def create_appliance(household_id: int, payload: ApplianceIn, db: Session = Depends(get_db)):
    if not db.get(models.Household, household_id):
        raise HTTPException(404, "Household not found")
    item = models.Appliance(household_id=household_id, **payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@app.get("/api/households/{household_id}/appliances", response_model=list[ApplianceOut])
def list_appliances(household_id: int, db: Session = Depends(get_db)):
    if not db.get(models.Household, household_id):
        raise HTTPException(404, "Household not found")
    return db.query(models.Appliance).filter_by(household_id=household_id).all()


@app.put("/api/appliances/{appliance_id}", response_model=ApplianceOut)
def update_appliance(appliance_id: int, payload: ApplianceIn, db: Session = Depends(get_db)):
    item = db.get(models.Appliance, appliance_id)
    if not item:
        raise HTTPException(404, "Appliance not found")
    for key, value in payload.model_dump().items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item


@app.delete("/api/appliances/{appliance_id}", status_code=204)
def delete_appliance(appliance_id: int, db: Session = Depends(get_db)):
    item = db.get(models.Appliance, appliance_id)
    if not item:
        raise HTTPException(404, "Appliance not found")
    db.delete(item)
    db.commit()


@app.get("/api/tariffs", response_model=list[TariffOut])
def list_tariffs(db: Session = Depends(get_db)):
    return db.query(models.Tariff).all()


@app.get("/api/tariffs/eligible", response_model=list[TariffOut])
def eligible_tariffs(state: str, discom: str, consumer_category: str, sanctioned_load: float,
                     smart_meter_available: bool = False, db: Session = Depends(get_db)):
    query = db.query(models.Tariff).filter(
        models.Tariff.state == state,
        models.Tariff.discom == discom,
        models.Tariff.consumer_category == consumer_category,
        models.Tariff.minimum_sanctioned_load <= sanctioned_load,
        (models.Tariff.maximum_sanctioned_load.is_(None)) | (models.Tariff.maximum_sanctioned_load >= sanctioned_load),
    )
    if not smart_meter_available:
        query = query.filter(models.Tariff.smart_meter_required.is_(False))
    return query.all()


@app.post("/api/tariffs", response_model=TariffOut, status_code=201)
def create_tariff(payload: TariffIn, db: Session = Depends(get_db)):
    if payload.effective_until and payload.effective_until < payload.effective_from:
        raise HTTPException(422, "effective_until cannot precede effective_from")
    item = models.Tariff(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@app.post("/api/households/{household_id}/analyse")
def analyse(household_id: int, db: Session = Depends(get_db)):
    household = db.get(models.Household, household_id)
    if not household:
        raise HTTPException(404, "Household not found")
    appliances = db.query(models.Appliance).filter_by(household_id=household_id).all()
    eligible = db.query(models.Tariff).filter(
        models.Tariff.state == household.state,
        models.Tariff.discom == household.discom,
        models.Tariff.consumer_category == household.consumer_category,
        (models.Tariff.maximum_sanctioned_load.is_(None)) | (models.Tariff.maximum_sanctioned_load >= household.sanctioned_load),
    ).first()

    baseline_daily = sum(appliance_daily_kwh(a) for a in appliances)
    baseline_monthly = sum(appliance_monthly_kwh(a) for a in appliances)
    rate = eligible.base_energy_rate if eligible else 7.5
    baseline_cost = baseline_monthly * rate
    optimised_monthly = baseline_monthly
    optimised_daily = baseline_daily
    recommendations = []

    try:
        db.begin_nested()
        run = models.AnalysisRun(
            household_id=household_id,
            tariff_id=eligible.id if eligible else None,
            analysis_date=datetime.utcnow(),
            baseline_daily_consumption=round(baseline_daily, 3),
            baseline_monthly_consumption=round(baseline_monthly, 3),
            optimised_daily_consumption=round(optimised_daily, 3),
            optimised_monthly_consumption=round(optimised_monthly, 3),
            baseline_monthly_cost=round(baseline_cost, 2),
            optimised_monthly_cost=round(baseline_cost, 2),
            estimated_energy_saved=0,
            estimated_cost_saved=0,
            energy_saving_percentage=0,
            cost_saving_percentage=0,
            calculation_assumptions=json.dumps({"power_unit": "Watts", "hours_basis": "provided average operating hours", "energy_efficiency": False}),
            appliance_snapshot=json.dumps([{
                "id": a.id, "type": a.appliance_type, "quantity": a.quantity, "rated_power": a.rated_power,
                "hours": a.average_operating_hours, "frequency": a.operating_frequency,
                "start": a.preferred_start_time, "end": a.preferred_end_time,
            } for a in appliances]),
            tariff_snapshot=json.dumps({"rate": rate, "source": eligible.source_reference if eligible else "Default MVP rate"}),
        )
        db.add(run)
        db.flush()

        cost_savings = 0
        for appliance in appliances:
            if appliance.is_flexible:
                old_start, old_end = appliance.preferred_start_time, appliance.preferred_end_time
                new_start, new_end = shifted_for_cheaper_window(appliance, eligible) if eligible else (old_start, old_end)
                if (new_start, new_end) != (old_start, old_end):
                    monthly_kwh = appliance_monthly_kwh(appliance)
                    saving = monthly_kwh * rate * abs((eligible.adjustment_percentage or 0) / 100)
                    cost_savings += saving
                    recommendations.append(models.Recommendation(
                        analysis_id=run.id, appliance_id=appliance.id,
                        current_start_time=old_start, current_end_time=old_end,
                        recommended_start_time=new_start, recommended_end_time=new_end,
                        recommendation_type="Tariff shift",
                        explanation=f"Move {appliance.appliance_type} into the lower-cost time window when feasible.",
                        estimated_energy_saved=0, estimated_cost_saved=round(saving, 2),
                        confidence_level="medium",
                    ))
        db.add_all(recommendations)
        optimised_cost = max(0, baseline_cost - cost_savings)
        run.optimised_monthly_cost = round(optimised_cost, 2)
        run.estimated_cost_saved = round(cost_savings, 2)
        run.cost_saving_percentage = round(cost_savings / baseline_cost * 100, 2) if baseline_cost else 0
        db.commit()
        db.refresh(run)
    except Exception:
        db.rollback()
        raise HTTPException(500, "Analysis could not be completed")

    result = {column.name: getattr(run, column.name) for column in run.__table__.columns}
    result["recommendations"] = [{
        "id": r.id, "appliance_id": r.appliance_id, "current_start_time": r.current_start_time,
        "current_end_time": r.current_end_time, "recommended_start_time": r.recommended_start_time,
        "recommended_end_time": r.recommended_end_time, "recommendation_type": r.recommendation_type,
        "explanation": r.explanation, "estimated_energy_saved": r.estimated_energy_saved,
        "estimated_cost_saved": r.estimated_cost_saved, "confidence_level": r.confidence_level,
    } for r in recommendations]
    return result


@app.get("/api/households/{household_id}/analyses")
def list_analyses(household_id: int, db: Session = Depends(get_db)):
    return db.query(models.AnalysisRun).filter_by(household_id=household_id).order_by(models.AnalysisRun.created_at.desc()).all()


@app.get("/api/analyses/{analysis_id}")
def get_analysis(analysis_id: int, db: Session = Depends(get_db)):
    run = db.get(models.AnalysisRun, analysis_id)
    if not run:
        raise HTTPException(404, "Analysis not found")
    return {"id": run.id, "household_id": run.household_id, "tariff_id": run.tariff_id,
            "baseline_daily_consumption": run.baseline_daily_consumption,
            "baseline_monthly_consumption": run.baseline_monthly_consumption,
            "optimised_daily_consumption": run.optimised_daily_consumption,
            "optimised_monthly_consumption": run.optimised_monthly_consumption,
            "baseline_monthly_cost": run.baseline_monthly_cost,
            "optimised_monthly_cost": run.optimised_monthly_cost,
            "estimated_energy_saved": run.estimated_energy_saved,
            "estimated_cost_saved": run.estimated_cost_saved,
            "energy_saving_percentage": run.energy_saving_percentage,
            "cost_saving_percentage": run.cost_saving_percentage,
            "recommendations": [{"id": r.id, "appliance_id": r.appliance_id,
                "recommendation_type": r.recommendation_type, "explanation": r.explanation,
                "recommended_start_time": r.recommended_start_time, "recommended_end_time": r.recommended_end_time,
                "estimated_cost_saved": r.estimated_cost_saved} for r in run.recommendations]}


@app.post("/api/analyses/{analysis_id}/feedback")
def submit_feedback(analysis_id: int, payload: FeedbackIn, db: Session = Depends(get_db)):
    if not db.get(models.AnalysisRun, analysis_id):
        raise HTTPException(404, "Analysis not found")
    item = models.HouseholdFeedback(analysis_id=analysis_id, **payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"id": item.id, "analysis_id": item.analysis_id, "household_id": item.household_id,
            "recommendation_followed": item.recommendation_followed}


@app.post("/api/households/{household_id}/readings")
def submit_reading(household_id: int, payload: ReadingIn, db: Session = Depends(get_db)):
    if not db.get(models.Household, household_id):
        raise HTTPException(404, "Household not found")
    item = models.ConsumptionReading(household_id=household_id, **payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"id": item.id, "household_id": item.household_id, "reading_date": item.reading_date,
            "meter_reading_kwh": item.meter_reading_kwh}


@app.get("/api/households/{household_id}/readings")
def list_readings(household_id: int, db: Session = Depends(get_db)):
    return db.query(models.ConsumptionReading).filter_by(household_id=household_id).order_by(models.ConsumptionReading.reading_date.desc()).all()
