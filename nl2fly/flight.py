"""Position outer loop; use installed Bitcraze PID inner loop (see setup)."""
import math
from .common import clip,wrap

def body_to_world(x,y,yaw): return (x*math.cos(yaw)-y*math.sin(yaw),x*math.sin(yaw)+y*math.cos(yaw))
def world_to_body(x,y,yaw): return body_to_world(x,y,-yaw)
def target_for(a,p,yaw,home):
    op=a['op']; x,y,z=p; target=list(p); heading=yaw
    if op=='takeoff': target[2]=a['height']
    elif op=='land': target[2]=.025
    elif op=='home': target[:2]=home[:2]
    elif op=='move':
        d=a['distance']; direction=a['direction']; dx,dy,dz={'forward':(d,0,0),'backward':(-d,0,0),'left':(0,d,0),'right':(0,-d,0),'up':(0,0,d),'down':(0,0,-d)}[direction]
        wx,wy=body_to_world(dx,dy,yaw); target=[x+wx,y+wy,z+dz]
    elif op=='rotate': heading=wrap(yaw+math.radians(a['degrees']))
    return target,heading

def validate(a,p,target,airborne):
    op=a['op']
    if op=='takeoff' and airborne: return 'already_airborne'
    if op=='rotate' and abs(a['degrees'])>180: return 'pilot_rotation_limit_180_deg'
    if op=='takeoff' and not .35<=target[2]<=2: return 'altitude_limit'
    if op!='takeoff' and not airborne: return 'not_airborne'
    if op=='approach' and not .35<=a['distance']<=2: return 'standoff_limit'
    if not (-3<=target[0]<=3 and -3<=target[1]<=3 and (op=='land' or .25<=target[2]<=2)): return 'geofence'
    return None
