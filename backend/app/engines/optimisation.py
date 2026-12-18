from datetime import datetime, timedelta


def minutes(value: str) -> int:
    hour, minute = map(int, value.split(":"))
    return hour * 60 + minute


def shifted_for_cheaper_window(appliance, tariff) -> tuple[str, str]:
    if not appliance.is_flexible:
        return appliance.preferred_start_time, appliance.preferred_end_time

    start = tariff.start_time
    end = tariff.end_time
    if minutes(end) <= minutes(start):
        end_minutes = minutes(end) + 24 * 60
    else:
        end_minutes = minutes(end)

    duration = int(appliance.required_duration * 60)
    candidate_start = minutes(start)
    candidate_end = candidate_start + duration
    if candidate_end > end_minutes:
        return appliance.preferred_start_time, appliance.preferred_end_time

    new_start = f"{candidate_start // 60 % 24:02d}:{candidate_start % 60:02d}"
    end_hour = candidate_end % (24 * 60)
    new_end = f"{end_hour // 60:02d}:{end_hour % 60:02d}"
    return new_start, new_end
