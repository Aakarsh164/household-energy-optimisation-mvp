from datetime import datetime, time
from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Household(Base):
    __tablename__ = "households"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    household_code: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    state: Mapped[str] = mapped_column(String(100), index=True)
    city: Mapped[str] = mapped_column(String(100))
    discom: Mapped[str] = mapped_column(String(100), index=True)
    consumer_category: Mapped[str] = mapped_column(String(100), index=True)
    sanctioned_load: Mapped[float] = mapped_column(Float)
    smart_meter_available: Mapped[bool] = mapped_column(Boolean, default=False)
    monthly_bill: Mapped[float] = mapped_column(Float)
    monthly_consumption: Mapped[float] = mapped_column(Float)
    consent_given: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    appliances = relationship("Appliance", back_populates="household", cascade="all, delete-orphan")
    analyses = relationship("AnalysisRun", back_populates="household", cascade="all, delete-orphan")


class Appliance(Base):
    __tablename__ = "appliances"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id", ondelete="CASCADE"), index=True)
    appliance_type: Mapped[str] = mapped_column(String(100), index=True)
    quantity: Mapped[int] = mapped_column(Integer, default=1)
    rated_power: Mapped[float] = mapped_column(Float)
    average_operating_hours: Mapped[float] = mapped_column(Float)
    operating_frequency: Mapped[str] = mapped_column(String(30), default="daily")
    required_duration: Mapped[float] = mapped_column(Float)
    preferred_start_time: Mapped[str] = mapped_column(String(5))
    preferred_end_time: Mapped[str] = mapped_column(String(5))
    is_flexible: Mapped[bool] = mapped_column(Boolean, default=False)
    is_essential: Mapped[bool] = mapped_column(Boolean, default=False)
    energy_per_cycle: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    household = relationship("Household", back_populates="appliances")


class Tariff(Base):
    __tablename__ = "tariffs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    state: Mapped[str] = mapped_column(String(100), index=True)
    discom: Mapped[str] = mapped_column(String(100), index=True)
    consumer_category: Mapped[str] = mapped_column(String(100), index=True)
    minimum_sanctioned_load: Mapped[float] = mapped_column(Float, default=0)
    maximum_sanctioned_load: Mapped[float | None] = mapped_column(Float, nullable=True)
    smart_meter_required: Mapped[bool] = mapped_column(Boolean, default=False)
    tariff_name: Mapped[str] = mapped_column(String(100))
    base_energy_rate: Mapped[float] = mapped_column(Float)
    adjustment_type: Mapped[str] = mapped_column(String(20), default="percentage")
    adjustment_percentage: Mapped[float] = mapped_column(Float, default=0)
    start_time: Mapped[str] = mapped_column(String(5), default="00:00")
    end_time: Mapped[str] = mapped_column(String(5), default="23:59")
    effective_from: Mapped[Date] = mapped_column(Date)
    effective_until: Mapped[Date | None] = mapped_column(Date, nullable=True)
    source_reference: Mapped[str] = mapped_column(String(500), default="Experimental tariff")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class AnalysisRun(Base):
    __tablename__ = "analysis_runs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id", ondelete="CASCADE"), index=True)
    tariff_id: Mapped[int | None] = mapped_column(ForeignKey("tariffs.id", ondelete="SET NULL"), nullable=True)
    analysis_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    baseline_daily_consumption: Mapped[float] = mapped_column(Float)
    baseline_monthly_consumption: Mapped[float] = mapped_column(Float)
    optimised_daily_consumption: Mapped[float] = mapped_column(Float)
    optimised_monthly_consumption: Mapped[float] = mapped_column(Float)
    baseline_monthly_cost: Mapped[float] = mapped_column(Float)
    optimised_monthly_cost: Mapped[float] = mapped_column(Float)
    estimated_energy_saved: Mapped[float] = mapped_column(Float)
    estimated_cost_saved: Mapped[float] = mapped_column(Float)
    energy_saving_percentage: Mapped[float] = mapped_column(Float)
    cost_saving_percentage: Mapped[float] = mapped_column(Float)
    calculation_assumptions: Mapped[str] = mapped_column(Text)
    appliance_snapshot: Mapped[str] = mapped_column(Text)
    tariff_snapshot: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    household = relationship("Household", back_populates="analyses")
    recommendations = relationship("Recommendation", back_populates="analysis", cascade="all, delete-orphan")


class Recommendation(Base):
    __tablename__ = "recommendations"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    analysis_id: Mapped[int] = mapped_column(ForeignKey("analysis_runs.id", ondelete="CASCADE"), index=True)
    appliance_id: Mapped[int] = mapped_column(ForeignKey("appliances.id", ondelete="CASCADE"), index=True)
    current_start_time: Mapped[str] = mapped_column(String(5))
    current_end_time: Mapped[str] = mapped_column(String(5))
    recommended_start_time: Mapped[str] = mapped_column(String(5))
    recommended_end_time: Mapped[str] = mapped_column(String(5))
    recommendation_type: Mapped[str] = mapped_column(String(100))
    explanation: Mapped[str] = mapped_column(Text)
    estimated_energy_saved: Mapped[float] = mapped_column(Float)
    estimated_cost_saved: Mapped[float] = mapped_column(Float)
    confidence_level: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    analysis = relationship("AnalysisRun", back_populates="recommendations")


class ConsumptionReading(Base):
    __tablename__ = "consumption_readings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id", ondelete="CASCADE"), index=True)
    reading_date: Mapped[Date] = mapped_column(Date)
    meter_reading_kwh: Mapped[float] = mapped_column(Float)
    reading_source: Mapped[str] = mapped_column(String(50), default="manual")
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class HouseholdFeedback(Base):
    __tablename__ = "household_feedback"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id", ondelete="CASCADE"), index=True)
    analysis_id: Mapped[int] = mapped_column(ForeignKey("analysis_runs.id", ondelete="CASCADE"), index=True)
    recommendation_followed: Mapped[bool] = mapped_column(Boolean)
    actual_meter_reading_before: Mapped[float | None] = mapped_column(Float, nullable=True)
    actual_meter_reading_after: Mapped[float | None] = mapped_column(Float, nullable=True)
    user_feedback: Mapped[str | None] = mapped_column(Text, nullable=True)
    willing_to_pay: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
