from datetime import timedelta

DEFAULT_PACES = {
    'walking': {'type': 'pace', 'value': 10.0},
    'running': {'type': 'pace', 'value': 6.0},
    'cycling': {'type': 'speed', 'value': 20.0},
}


def calculate_travel_duration(distance_km, mode, preferences):
    """Calculate a route duration in minutes using a user's travel preferences."""
    if not isinstance(distance_km, (int, float)) or isinstance(distance_km, bool):
        raise ValueError('distance_km must be a number.')
    if distance_km < 0:
        raise ValueError('distance_km cannot be negative.')

    if mode not in DEFAULT_PACES:
        raise ValueError('mode must be walking, running, or cycling.')

    if mode in ('walking', 'running'):
        if mode == 'walking':
            pace = getattr(preferences, 'walking_pace_min_per_km', None) if preferences else None
        else:
            pace = getattr(preferences, 'running_pace_min_per_km', None) if preferences else None

        pace = float(pace) if pace is not None else DEFAULT_PACES[mode]['value']
        if pace <= 0:
            raise ValueError(f'{mode} pace must be greater than zero.')

        duration_minutes = distance_km * pace
        pace_or_speed_used = pace
    else:
        speed = getattr(preferences, 'cycling_pace_km_per_hour', None) if preferences else None
        speed = float(speed) if speed is not None else DEFAULT_PACES[mode]['value']
        if speed <= 0:
            raise ValueError('cycling speed must be greater than zero.')

        duration_minutes = (distance_km / speed) * 60
        pace_or_speed_used = speed

    return {
        'duration_minutes': duration_minutes,
        'duration_seconds': int(round(duration_minutes * 60)),
        'pace_or_speed_used': pace_or_speed_used,
    }
