import logging
from datetime import time

from dto.song import DEFAULT_DURATION

logger = logging.getLogger(__name__)


def parse_string_to_duration(duration_str: str) -> time:
    if not duration_str:
        return DEFAULT_DURATION
    parts = duration_str.split(":")
    num_parts = len(parts)
    try:
        if num_parts == 1:
            seconds = int(parts[0])
            return time(second=seconds)
        elif num_parts == 2:
            minutes, seconds = int(parts[0]), int(parts[1])
            return time(minute=minutes, second=seconds)
        else:
            hours, minutes, seconds = int(parts[0]), int(parts[1]), int(parts[2])
            return time(hour=hours, minute=minutes, second=seconds)
    except ValueError as e:
        logger.warning("failed to parse string %s into timedelta: %s", duration_str, e)
        return DEFAULT_DURATION
