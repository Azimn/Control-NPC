from control import *
import time,tracemalloc,resource

def gates(d='',variant=0):
    w=lambda:World(disabled=d); out={}; s=Seller(); h=9+variant%6
    out['Choice']=s.choose(h,d)[1]=='stall' and Seller(social=variant).choose(h,d)[1]=='square' and Seller(energy=variant).choose(h,d)[1]=='home'
    x=w(); before=x.seller.speak('Ada',disabled=d); x.deed('Ada','help in rain',20); out['Continuity']=before!=x.seller.speak('Ada',disabled=d) and 'rain' in x.seller.speak('Ada',disabled=d)
    for i in range(h): x.step()
    out['Agency']=x.seller.want[0] in x.seller.speak('Ada','want',d) and x.stock>0
    x=w(); x.deed('Ada','rescue',70,major=True); x.deed('Ada','insult',-100); out['Relationships']=x.seller.relations['Ada'][1]>=50 and x.seller.relations['Ada'][0]<-25
    x=w(); x.deed('Ada','theft',-30,False); a=not x.seller.relations; x.deed('Ada','theft',-30); b=not x.standing and x.seller.relations['Ada'][0]==-30; x.seller.faction_global=True; x.deed('Ada','group offense',-20,False,True); out['Society']=a and b and x.standing=={'1:Ada':-20}
    x=w(); x.deed('Ada','help',10); [x.step() for _ in range(23)]; y=World.load(x.save()); out['Recurrence']=x.seller.want[1]=='home' and x.save()==y.save() and all(x.step()==y.step() for _ in range(10)) and 'help' in y.seller.speak('Ada',disabled=d)
    x=w(); [x.step() for _ in range(h)]; actions=x.room()['actions']; out['Affordance']=any(x.act('Ada',a) for a in actions) and x.flowers.get('Ada')==1
    x.deed('Ben','insult',-40); out['Independence']=x.seller.relations.get('Ada')!=x.seller.relations['Ben'] and 'buying' in x.seller.speak('Ada',disabled=d) and 'insult' in x.seller.speak('Ben',disabled=d)
    x=w(); x.deed('Ada','insult',-40); out['Recall']='insult' in x.seller.speak('Ada','recall',d) and 'upset' in x.seller.speak('Ada','recall',d)
    x=w(); x.deed('Ada','help',40); x.step(); out['Causality']=all(t['cause'] and t['before']!=t['after'] for t in x.trace) and (x.seller.mood==32) and Seller(brave=0).choose(h,threat=True)!=Seller(brave=10).choose(h,threat=True) and Seller(diligent=0).choose(h)!=Seller(diligent=10).choose(h) and Seller(sociable=0,social=60).choose(h)!=Seller(sociable=10,social=60).choose(h) and Seller(kind=0).speak('Ada','help')!=Seller(kind=10).speak('Ada','help')
    return out
if __name__=='__main__':
    for d in ['', 'needs','speech','clocks','witness','mood','schedule']:
        runs=[gates(d,i) for i in range(12)]; print(d or 'intact',json.dumps({k:sum(r[k] for r in runs) for k in runs[0]}))
    x=World(); start=time.perf_counter(); tracemalloc.start()
    for i in range(24*365):
        x.step(); x.trace.clear()
        assert 0<=x.seller.energy<=100 and 0<=x.seller.social<=100 and len(x.seller.memory)<=10
    print('simulated hours',x.tick,'seconds',time.perf_counter()-start,'traced peak bytes',tracemalloc.get_traced_memory()[1],'process peak RSS KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'checkpoint bytes',len(x.save()))
