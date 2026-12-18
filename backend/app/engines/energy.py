def appliance_daily_kwh(appliance) -> float:
    if appliance.energy_per_cycle:
        return appliance.energy_per_cycle * appliance.quantity
    return appliance.rated_power * appliance.average_operating_hours * appliance.quantity / 1000


def monthly_multiplier(operating_frequency: str) -> float:
    value = operating_frequency.lower()
    if value == "weekly":
        return 52 / 12
    if value == "monthly":
        return 1
    return 30


def appliance_monthly_kwh(appliance) -> float:
    if appliance.operating_frequency.lower() == "daily":
        return appliance_daily_kwh(appliance) * 30
    if appliance.operating_frequency.lower() == "weekly":
        return appliance_daily_kwh(appliance) * 52 / 12
    return appliance_daily_kwh(appliance)
