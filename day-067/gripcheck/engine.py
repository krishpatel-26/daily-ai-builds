"""Robot load and offset screening. Illustrative calculations only."""
from dataclasses import dataclass, asdict
from math import sqrt, isfinite
@dataclass(frozen=True)
class Payload:
    part_kg: float
    gripper_kg: float
    adapter_kg: float = 0.0
    cable_allowance_kg: float = 0.0
    robot_rated_payload_kg: float = 6.0
    working_load_fraction: float = 0.8
    offset_x_m: float = 0.0
    offset_y_m: float = 0.0
    offset_z_m: float = 0.0
    wrist_moment_limit_nm: float | None = None
    assumed_accel_g: float = 1.0

def evaluate(p: Payload) -> dict:
    vals=[p.part_kg,p.gripper_kg,p.adapter_kg,p.cable_allowance_kg,
          p.robot_rated_payload_kg,p.working_load_fraction,
          p.offset_x_m,p.offset_y_m,p.offset_z_m,p.assumed_accel_g]
    if p.wrist_moment_limit_nm is not None: vals.append(p.wrist_moment_limit_nm)
    if any(not isfinite(x) for x in vals): raise ValueError('All quantities must be finite')
    if min(p.part_kg,p.gripper_kg,p.adapter_kg,p.cable_allowance_kg)<0: raise ValueError('Negative mass')
    if p.robot_rated_payload_kg<=0 or not 0<p.working_load_fraction<=1 or p.assumed_accel_g<=0:
        raise ValueError('Invalid robot or scenario parameters')
    if p.wrist_moment_limit_nm is not None and p.wrist_moment_limit_nm<=0:
        raise ValueError('Moment limit must be positive')
    total=sum((p.part_kg,p.gripper_kg,p.adapter_kg,p.cable_allowance_kg))
    design_limit=p.robot_rated_payload_kg*p.working_load_fraction
    distance=sqrt(p.offset_x_m**2+p.offset_y_m**2+p.offset_z_m**2)
    horizontal=sqrt(p.offset_x_m**2+p.offset_y_m**2)
    static_moment=total*9.81*horizontal
    screening_moment=static_moment*p.assumed_accel_g
    payload_pass=total<=design_limit
    moment_pass=(screening_moment<=p.wrist_moment_limit_nm if p.wrist_moment_limit_nm is not None else None)
    flags=[]
    if not payload_pass: flags.append('DESIGN_PAYLOAD_EXCEEDED')
    if moment_pass is False: flags.append('MOMENT_SCREENING_EXCEEDED')
    if moment_pass is None: flags.append('WRIST_MOMENT_LIMIT_NOT_PROVIDED')
    flags.append('VERIFY_OEM_INERTIA_COG_AND_DYNAMIC_LIMITS')
    return {'input':asdict(p),'combined_mass_kg':round(total,4),
        'design_payload_limit_kg':round(design_limit,4),
        'rated_payload_margin_kg':round(p.robot_rated_payload_kg-total,4),
        'design_margin_kg':round(design_limit-total,4),
        'payload_utilization_pct':round(100*total/p.robot_rated_payload_kg,2),
        'offset_distance_m':round(distance,4),'horizontal_offset_m':round(horizontal,4),
        'static_gravity_moment_nm':round(static_moment,4),
        'scenario_moment_nm':round(screening_moment,4),
        'payload_screen_pass':payload_pass,'moment_screen_pass':moment_pass,
        'flags':flags,
        'disclaimer':'Screening only. Not OEM payload/torque/inertia certification or permission to move a robot.'}

def sweep(p: Payload, part_masses: list[float]) -> list[dict]:
    if len(part_masses)>1000: raise ValueError('Too many scenarios')
    return [dict(part_kg=m, **{k:v for k,v in evaluate(Payload(**{**asdict(p),'part_kg':m})).items()
                              if k in ('payload_screen_pass','combined_mass_kg','design_margin_kg','flags')})
            for m in part_masses]
