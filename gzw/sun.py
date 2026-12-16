"""Approximate geometric Sun using NOAA fractional-year declination. No refraction."""

import calendar
from datetime import date
from math import asin, atan2, cos, degrees, radians, sin, tau


def solar_position(hour, minute=0, *, day=date(1932, 11, 15), lat=21.2, lon=110.4):
    """Return elevation, compass azimuth (degrees). Input is apparent local solar time.
    Longitude fixes the meridian, so no second clock-to-solar correction applies.
    """
    if not (-90 <= lat <= 90 and -180 <= lon <= 180 and 0 <= hour < 24 and 0 <= minute < 60):
        raise ValueError("invalid solar time or site")
    t = hour + minute / 60
    g = tau / (365 + calendar.isleap(day.year)) * (day.timetuple().tm_yday - 1 + (t - 12) / 24)
    d = (
        0.006918
        - 0.399912 * cos(g)
        + 0.070257 * sin(g)
        - 0.006758 * cos(2 * g)
        + 0.000907 * sin(2 * g)
        - 0.002697 * cos(3 * g)
        + 0.00148 * sin(3 * g)
    )
    p, h = radians(lat), radians(15 * (t - 12))
    up = sin(p) * sin(d) + cos(p) * cos(d) * cos(h)
    north = cos(p) * sin(d) - sin(p) * cos(d) * cos(h)
    east = -cos(d) * sin(h)
    return degrees(asin(max(-1, min(1, up)))), degrees(atan2(east, north)) % 360
