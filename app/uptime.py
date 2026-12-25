def uptime_percent(ok: int, total: int) -> float:
    """Share of successful checks in percent; a window without checks counts as 0."""
    return round(ok / total * 100, 2) if total else 0.0
