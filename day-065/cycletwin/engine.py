"""Deterministic CNC/robot production cycle model. Educational simulation only."""
from dataclasses import dataclass
@dataclass(frozen=True)
class Station:
    name: str
    machining_s: float
    exchange_s: float
    cycles: int = 100
    defects: int = 0
    blocked_s: float = 0

def evaluate(station: Station) -> dict:
    if station.machining_s <= 0 or station.exchange_s < 0 or station.cycles < 0:
        raise ValueError('Invalid cycle parameters')
    if station.defects < 0 or station.defects > station.cycles or station.blocked_s < 0:
        raise ValueError('Invalid quality or blocked-time parameters')
    cycle_s = station.machining_s + station.exchange_s
    elapsed = station.cycles * cycle_s + station.blocked_s
    good = station.cycles - station.defects
    return {
        'station': station.name, 'cycle_s': round(cycle_s, 3),
        'elapsed_s': round(elapsed, 3), 'parts': station.cycles,
        'good_parts': good, 'good_parts_per_hour': round(good * 3600 / elapsed, 3) if elapsed else 0,
        'machining_utilization': round(station.cycles * station.machining_s / elapsed, 4) if elapsed else 0,
        'unproductive_time_s': round(station.cycles * station.exchange_s + station.blocked_s, 3),
        'time_breakdown': {'machining': station.cycles * station.machining_s,
                           'exchange': station.cycles * station.exchange_s,
                           'blocked': station.blocked_s},
    }

def compare(station: Station, target_exchange_s: float) -> dict:
    if target_exchange_s < 0: raise ValueError('Exchange cannot be negative')
    baseline = evaluate(station)
    optimized = evaluate(Station(station.name, station.machining_s, target_exchange_s,
                                 station.cycles, station.defects, station.blocked_s))
    return {'baseline': baseline, 'scenario': optimized,
            'additional_good_parts_per_hour': round(optimized['good_parts_per_hour'] - baseline['good_parts_per_hour'], 3),
            'cycle_time_saved_s': round(baseline['cycle_s']-optimized['cycle_s'], 3)}

def handshake(signals: dict) -> dict:
    """Process-readiness gate only. Never a safety-rated command interface."""
    required = ['cycle_done', 'spindle_stopped', 'tool_clear', 'exchange_position', 'door_open', 'outfeed_available', 'robot_link_fresh']
    missing = [key for key in required if signals.get(key) is not True]
    return {'transfer_permitted_in_simulation': not missing, 'missing': missing,
            'note': 'Simulation of normal-process readiness; not safety-rated logic.'}
