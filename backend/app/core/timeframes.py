TIMEFRAME_SECONDS: dict[str, int] = {
    "M1": 60,
    "M5": 5 * 60,
    "M15": 15 * 60,
    "M30": 30 * 60,
    "H1": 60 * 60,
    "H4": 4 * 60 * 60,
    "D1": 24 * 60 * 60,
}


def timeframe_seconds(timeframe: str) -> int:
    try:
        return TIMEFRAME_SECONDS[timeframe.upper()]
    except KeyError as exc:
        raise ValueError(f"Unknown timeframe: {timeframe}") from exc


def align_to_bucket(unix_seconds: int, timeframe: str) -> int:
    step = timeframe_seconds(timeframe)
    return (unix_seconds // step) * step
