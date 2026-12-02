"""Restricted English compositional semantic parser; no model or API."""
import re

NUMS = dict(zip('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety'.split(), list(range(21))+list(range(30,100,10))))
NUMS.update({'a':1,'an':1,'half':.5,'quarter':.25})
UNITS = {'m':1,'meter':1,'metre':1,'cm':.01,'centimeter':.01,'centimetre':.01,'mm':.001,'millimeter':.001,'millimetre':.001,'degree':1,'second':1,'s':1}
DIRECTIONS={'forward':'forward','ahead':'forward','backward':'backward','back':'backward','left':'left','right':'right','up':'up','down':'down'}

def number(s):
    s=s.strip()
    if s.startswith(('-', '+')): raise ValueError('signed quantity not supported')
    s=re.sub(r'(?<=[a-z])-(?=[a-z])',' ',s)
    try: return float(s)
    except ValueError: pass
    s=s.replace('half a','half').replace('a half','half').replace('a quarter','quarter')
    words=s.split()
    if len(words)==1 and words[0] in NUMS: return float(NUMS[words[0]])
    if len(words)==2 and words[0] in NUMS and NUMS[words[0]]>=20 and NUMS[words[0]]%10==0 and words[1] in NUMS and 0<NUMS[words[1]]<10: return float(NUMS[words[0]]+NUMS[words[1]])
    raise ValueError('unsupported number: '+s)

def quantity(s, kind):
    m=re.fullmatch(r'(.+?)\s*(millimet(?:er|re)s?|centimet(?:er|re)s?|met(?:er|re)s?|degrees?|seconds?|cm|mm|m|s)',s.strip())
    if not m: raise ValueError('missing or unsupported unit')
    n,u=m.groups(); u=u.rstrip('s') if u!='s' else u
    allowed={'distance':set(UNITS)-{'degree','second','s'},'angle':{'degree'},'time':{'second','s'}}[kind]
    if u not in allowed: raise ValueError('wrong unit type')
    v=round(number(n)*UNITS[u],8)
    limits={'distance':(0.1,3),'angle':(1,360),'time':(.1,20)}
    lo,hi=limits[kind]
    if not lo<=v<=hi: raise ValueError('quantity outside pilot limits')
    return v

def action(op, **kw): return {'op':op,**kw}

def parse(text, method='semantic'):
    s=' '.join(text.lower().strip().split()).rstrip('.!?')
    if not s: raise ValueError('empty command')
    if method=='regex': return baseline(s)
    if method!='semantic': raise ValueError('unknown parser')
    # Protect the conjunction in a supported approach-distance phrase.
    s=re.sub(r'\bapproach (it|(?:the |a )?chair) and stop (.+?) away\b',r'approach \1 to \2',s)
    parts=re.split(r'\s*(?:;|,\s*(?:and\s+|then\s+)?|\band then\b|\bthen\b|\band\b)\s*',s)
    result=[]; context=None
    def obj(o):
        nonlocal context
        o=re.sub(r'^(?:a|the) ','',o)
        if o=='it':
            if context is None: raise ValueError('unresolved reference')
            return context
        if o!='chair': raise ValueError('unsupported object class in pilot')
        context=o; return o
    for p in parts:
        if p in ('take off','takeoff','launch'): a=action('takeoff',height=0.7)
        elif p in ('land','touch down','land slowly'): a=action('land')
        elif p in ('return home','return to the starting point','return to the starting position'): a=action('home')
        elif (m:=re.fullmatch(r'(?:take off|takeoff) (?:to|at) (.+)',p)): a=action('takeoff',height=quantity(m[1],'distance'))
        elif (m:=re.fullmatch(r'(?:rise|ascend|climb|descend) (?:by )?(.+)',p)):
            a=action('move',direction='down' if p.startswith('descend') else 'up',distance=quantity(m[1],'distance'))
        elif (m:=re.fullmatch(r'(?:move|fly|shift|translate|go) (forward|ahead|backward|back|left|right|up|down) (?:by )?(.+)',p)):
            a=action('move',direction=DIRECTIONS[m[1]],distance=quantity(m[2],'distance'))
        elif (m:=re.fullmatch(r'(?:move|fly|shift|translate|go) (.+?) (?:to the )?(forward|ahead|backward|back|left|right|up|down)',p)):
            a=action('move',direction=DIRECTIONS[m[2]],distance=quantity(m[1],'distance'))
        elif (m:=re.fullmatch(r'(?:turn|rotate) (left|right|clockwise|counterclockwise) (?:by )?(.+)',p)):
            a=action('rotate',degrees=quantity(m[2],'angle')*(1 if m[1] in ('left','counterclockwise') else -1))
        elif (m:=re.fullmatch(r'(?:turn|rotate) (.+?) (left|right|clockwise|counterclockwise)',p)):
            a=action('rotate',degrees=quantity(m[1],'angle')*(1 if m[2] in ('left','counterclockwise') else -1))
        elif (m:=re.fullmatch(r'(?:hover|wait) (?:for )?(.+)',p)): a=action('hover',seconds=quantity(m[1],'time'))
        elif (m:=re.fullmatch(r'(?:find|search for|locate) (.+)',p)): a=action('search',object=obj(m[1]))
        elif (m:=re.fullmatch(r'approach (.+?) (?:to|within) (.+)',p)): a=action('approach',object=obj(m[1]),distance=quantity(m[2],'distance'))
        elif (m:=re.fullmatch(r'stop (.+?) (?:away )?from (.+)',p)): a=action('approach',object=obj(m[2]),distance=quantity(m[1],'distance'))
        else: raise ValueError('unsupported clause: '+p)
        result.append(a)
    if len(result)>12: raise ValueError('too many actions')
    return result

def baseline(s):
    """Explicit narrow regex baseline, not a state-of-the-art competitor."""
    if s=='take off': return [action('takeoff',height=.7)]
    if s=='land': return [action('land')]
    if m:=re.fullmatch(r'move (forward|backward|left|right|up|down) (\d+(?:\.\d+)?) (meters?|centimeters?)',s): return [action('move',direction=m[1],distance=quantity(m[2]+' '+m[3],'distance'))]
    if m:=re.fullmatch(r'rotate (left|right) (\d+(?:\.\d+)?) degrees?',s): return [action('rotate',degrees=quantity(m[2]+' degrees','angle')*(1 if m[1]=='left' else -1))]
    if m:=re.fullmatch(r'hover for (\d+(?:\.\d+)?) seconds?',s): return [action('hover',seconds=quantity(m[1]+' seconds','time'))]
    if s=='find a chair': return [action('search',object='chair')]
    if m:=re.fullmatch(r'approach the chair to (\d+(?:\.\d+)?) meters?',s): return [action('approach',object='chair',distance=quantity(m[1]+' meters','distance'))]
    if s=='return home': return [action('home')]
    raise ValueError('unsupported baseline command')
