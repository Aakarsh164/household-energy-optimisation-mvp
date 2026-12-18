from app.engines.energy import appliance_daily_kwh


class Appliance:
    rated_power = 1500
    average_operating_hours = 2
    quantity = 1
    energy_per_cycle = None


def test_energy_formula():
    assert appliance_daily_kwh(Appliance()) == 3.0
