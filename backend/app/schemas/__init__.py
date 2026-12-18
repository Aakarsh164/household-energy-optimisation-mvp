from datetime import date
from pydantic import BaseModel, Field


class ApplianceIn(BaseModel):
    appliance_type: str = Field(min_length=1, max_length=100)
    quantity: int = Field(default=1, ge=1, le=20)
    rated_power: float = Field(gt=0, le=50000)
    average_operating_hours: float = Field(gt=0, le=24)
    operating_frequency: str = Field(default="daily", max_length=30)
    required_duration: float = Field(gt=0, le=24)
    preferred_start_time: str = Field(pattern=r"^([01][0-9]|2[0-3]):[0-5][0-9]$")
    preferred_end_time: str = Field(pattern=r"^([01][0-9]|2[0-3]):[0-5][0-9]$")
    is_flexible: bool = False
    is_essential: bool = False
    energy_per_cycle: float | None = Field(default=None, ge=0)


class ApplianceOut(ApplianceIn):
    id: int
    household_id: int


class HouseholdIn(BaseModel):
    state: str = Field(min_length=1, max_length=100)
    city: str = Field(min_length=1, max_length=100)
    discom: str = Field(min_length=1, max_length=100)
    consumer_category: str = Field(min_length=1, max_length=100)
    sanctioned_load: float = Field(gt=0, le=100)
    smart_meter_available: bool = False
    monthly_bill: float = Field(ge=0)
    monthly_consumption: float = Field(ge=0)
    consent_given: bool


class HouseholdOut(HouseholdIn):
    id: int
    household_code: str


class TariffIn(BaseModel):
    state: str
    discom: str
    consumer_category: str
    minimum_sanctioned_load: float = 0
    maximum_sanctioned_load: float | None = None
    smart_meter_required: bool = False
    tariff_name: str
    base_energy_rate: float = Field(gt=0)
    adjustment_type: str = "percentage"
    adjustment_percentage: float = 100
    start_time: str = Field(pattern=r"^([01][0-9]|2[0-3]):[0-5][0-9]$")
    end_time: str = Field(pattern=r"^([01][0-9]|2[0-3]):[0-5][0-9]$")
    effective_from: date
    effective_until: date | None = None
    source_reference: str


class TariffOut(TariffIn):
    id: int


class ReadingIn(BaseModel):
    reading_date: date
    meter_reading_kwh: float = Field(ge=0)
    reading_source: str = "manual"
    notes: str | None = None


class FeedbackIn(BaseModel):
    household_id: int
    recommendation_followed: bool
    actual_meter_reading_before: float | None = None
    actual_meter_reading_after: float | None = None
    user_feedback: str | None = None
    willing_to_pay: bool | None = None
