from flask import Flask, jsonify, request, send_from_directory
from pathlib import Path
from threading import Lock
import subprocess
import copy

ROOT = Path(__file__).resolve().parent
app = Flask(__name__, static_folder=None)
lock = Lock()

def initial():
    roads = []
    for a in range(24):
        for b in ([a+1] if a%6<5 else []) + ([a+6] if a<18 else []):
            km = 1+(a+b)%3
            roads.append(dict(a=a,b=b,km=km,time=km+(a*7+b)%5,mode=1))
    return dict(clock=0, roads=roads, vehicles=[dict(id=i,kind=i%3,node=n,home=n,status='Available',path=[],left=0,call=None) for i,n in enumerate([0,5,18,11,14,2,22,8,16])], calls=[], history=[], undo=[], message='Ready for incoming calls', heap=[])

state=initial()
def travel(s,a,b):
    r=next(r for r in s['roads'] if {r['a'],r['b']}=={a,b})
    return r['time']*r['mode']

def solve(s,calls,vehicles,fifo=False,distance=False):
    rows=[[len(s['roads']),len(vehicles),len(calls),int(fifo),int(distance)]]
    rows += [[r['a'],r['b'],r['time']*r['mode'],r['km']] for r in s['roads']]
    rows += [[v['node'],v['kind']] for v in vehicles]
    rows += [[c['node'],c['kind'],c['severity']] for c in calls]
    result=subprocess.run([str(ROOT/'dispatch.exe')],input='\n'.join(' '.join(map(str,r)) for r in rows),text=True,capture_output=True,check=True,timeout=5)
    heap,decision=result.stdout.splitlines()
    return [calls[int(i)]['id'] for i in heap.split()],list(map(int,decision.split()))

def pending(s):return [c for c in s['calls'] if c['status']=='Waiting']
def available(s):return [v for v in s['vehicles'] if v['status']=='Available']
def add(s,node,kind,severity,description=''):
    if len(s['calls'])>=250 or node not in range(24) or kind not in range(3) or severity not in range(1,5):raise ValueError('Invalid call or scenario capacity reached')
    s['calls'].append(dict(id=len(s['calls'])+1,node=node,kind=kind,severity=severity,status='Waiting',created=s['clock'],description=description))

def advance(s,v):
    target=v['home'] if v['status']=='Returning' else s['calls'][v['call']-1]['node']
    if not v['left']:
        _,d=solve(s,[dict(id=0,node=target,kind=v['kind'],severity=1)],[v])
        v['path']=d[2:]
        if not v['path']:return
        if len(v['path'])>1:v['left']=travel(s,*v['path'][:2])
    if v['left']:
        v['left']-=1
        if v['left']:return
        v['path'].pop(0)
        v['node']=v['path'][0]
    if v['node']==target:
        if v['status']=='Returning':v.update(status='Available',call=None)
        else:
            v['status']='On scene'
            s['calls'][v['call']-1].update(status='On scene',arrived=s['clock'])

def action(s,p):
    a=p['action']
    if a in ('reset','demo'):
        s.clear();s.update(initial())
        if a=='demo':
            add(s,9,0,1);add(s,10,0,4);add(s,19,1,3)
    elif a=='add':add(s,int(p['node']),int(p['kind']),int(p['severity']),str(p.get('description',''))[:200])
    elif a=='dispatch':
        calls,vs=pending(s),available(s)
        _,d=solve(s,calls,vs,p.get('fifo',False),p.get('distance',False))
        if d[0]<0:s['message']='No reachable compatible unit for a waiting call'
        else:
            c,v=calls[d[0]],vs[d[1]]
            v.update(call=c['id'],status='Dispatched',path=d[2:])
            c.update(status='Dispatched',vehicle=v['id'],assigned=s['clock'])
            eta=sum(travel(s,a,b) for a,b in zip(d[2:],d[3:]))
            s['message']=f"Unit {v['id']+1} → call {c['id']} · compatible service · ETA {eta} min"
            if eta==0:advance(s,v)
    elif a=='tick':
        s['clock']+=1;s['undo'].clear()
        for v in s['vehicles']:
            if v['status'] in ('Returning','Dispatched'):advance(s,v)
    elif a=='resolve':
        v=next((v for v in s['vehicles'] if v['call']==p['id'] and v['status']=='On scene'),None)
        if not v:raise ValueError('Unit must arrive first')
        s['calls'][p['id']-1]['status']='Resolved';v.update(status='Returning',path=[])
    elif a=='road':
        i=int(p['road']);m=int(p['mode'])
        if i not in range(len(s['roads'])) or m not in (0,1,3):raise ValueError('Invalid road edit')
        s['undo'].append([i,s['roads'][i]['mode']]);s['roads'][i]['mode']=m
    elif a=='undo' and s['undo']:
        i,m=s['undo'].pop();s['roads'][i]['mode']=m
    else:raise ValueError('Action unavailable')
    s['heap']=solve(s,pending(s),[])[0]
    s['history'].append(f"{s['clock']} min · {a}")

@app.get('/compare')
def compare():
    results=[]
    for fifo in (True, False):
        for distance in (True, False):
            sim=initial()
            sim['vehicles']=sim['vehicles'][:6]
            for n,level in [(7,1),(13,2),(10,4),(15,3),(5,4)]:
                add(sim,n,0,level)
            while sim['clock']<500 and any(c['status']!='Resolved' for c in sim['calls']):
                for unit in sim['vehicles']:
                    if unit['status']=='On scene':
                        action(sim,dict(action='resolve',id=unit['call']))
                while pending(sim) and available(sim):
                    before=len(pending(sim))
                    action(sim,dict(action='dispatch',fifo=fifo,distance=distance))
                    if len(pending(sim))==before:break
                action(sim,dict(action='tick'))
            results.append(dict(policy='FIFO' if fifo else 'Severity',allocation='Distance' if distance else 'Time',
                critical_wait=sum(c['assigned'] for c in sim['calls'] if c['severity']==4)/2,
                mean_response=sum(c['arrived'] for c in sim['calls'])/5))
    return jsonify(results)

@app.get('/')
def home():return send_from_directory(ROOT,'index.html')
@app.get('/api')
def snapshot():
    with lock:return jsonify(state)
@app.post('/api')
def update():
    global state
    with lock:
        candidate=copy.deepcopy(state)
        try:action(candidate,request.get_json())
        except (ValueError,KeyError,TypeError,OSError,subprocess.SubprocessError) as e:return jsonify(error=str(e)),400
        state=candidate
        return jsonify(state)
if __name__=='__main__':app.run(port=5050)
