from dataclasses import dataclass, field, asdict
import json

def clamp(x,lo=-100,hi=100): return max(lo,min(hi,x))
@dataclass
class Seller:
    sociable:int=7; brave:int=4; diligent:int=8; kind:int=7
    social:int=80; energy:int=80; mood:int=0; faction:int=1
    faction_global:bool=False; role:str='flower seller'
    want:tuple=('work','stall'); memory:list=field(default_factory=list); relations:dict=field(default_factory=dict)
    def choose(self,hour,disabled='',distance=1,signal=1,threat=False):
        if disabled!='schedule' and (hour<7 or hour>=17): return ('rest','home')
        scores=[(35+5*self.diligent,'work','stall'),(45,'idle','square')]
        if disabled!='needs': scores += [((100-self.social)*(1+self.sociable/5)*signal/distance,'seek company','square'),((100-self.energy)*3,'rest','home')]
        if threat: scores += [(100+10*self.brave,'intervene','square'),(200-10*self.brave,'flee','home')]
        return max(scores)[1:]
    def observe(self,who,event,v,tick,disabled='',major=False):
        self.memory=(self.memory+[[who,event,v,tick]])[-10:]
        if disabled!='mood': self.mood=clamp(self.mood+v)
        r=self.relations.setdefault(who,[0,0]); r[0]=clamp(r[0]+v)
        r[1]=r[0] if disabled=='clocks' else clamp(r[1]+(v if major else int(v/10)))
    def speak(self,who,keyword='hello',disabled=''):
        r=self.relations.get(who,[0,0]); prefix='Old friend.' if r[1]>=50 else 'Hello.'
        if r[0]<-25: prefix+=' I am upset with you today.'
        if keyword=='want': return 'I want to '+self.want[0]+' at '+self.want[1]+'.'
        if keyword=='help': return 'I can help.' if self.kind*5+self.mood>=25 else 'Not today.'
        if keyword=='recall': prefix+= ' I feel '+('upset' if self.mood<0 else 'content' if self.mood>0 else 'calm')+'.'
        m=[m for m in self.memory if m[0]==who]
        if m and disabled!='speech': prefix+=' I remember '+m[-1][1]+'.'
        return prefix
@dataclass
class World:
    seller:Seller=field(default_factory=Seller); tick:int=0; stock:int=0; wallets:dict=field(default_factory=lambda:{'Ada':100,'Ben':100}); flowers:dict=field(default_factory=dict); standing:dict=field(default_factory=dict); trace:list=field(default_factory=list); disabled:str=''
    def record(self,cause,before): self.trace.append({'tick':self.tick,'cause':cause,'before':before,'after':self.state()})
    def state(self): return json.loads(json.dumps(dict(seller=asdict(self.seller),tick=self.tick,stock=self.stock,wallets=self.wallets,flowers=self.flowers,standing=self.standing,disabled=self.disabled)))
    def step(self):
        b=self.state(); s=self.seller; self.tick+=1; s.want=s.choose(self.tick%24,self.disabled); a=s.want[0]
        if a=='work': self.stock+=1
        s.social=clamp(s.social+(30 if a=='seek company' else -5),0,100); s.energy=clamp(s.energy+(35 if a=='rest' else -8),0,100)
        if self.disabled!='mood': s.mood=int(s.mood*.8)
        if self.tick%24==0:
            for r in s.relations.values():
                r[0]=int(r[0]*.8); r[1]=r[0] if self.disabled=='clocks' else r[1]+(1 if r[0]>r[1] else -1 if r[0]<r[1] else 0)
        self.record('clock: '+a,b); return s.want
    def deed(self,who,event,v,witness=True,group=False,major=False):
        b=self.state(); s=self.seller
        if witness or self.disabled=='witness': s.observe(who,event,v,self.tick,self.disabled,major)
        if group and s.faction_global: self.standing[f'{s.faction}:{who}']=clamp(self.standing.get(f'{s.faction}:{who}',0)+v)
        self.record('deed: '+who+' '+event,b)
    def room(self): return {'place':self.seller.want[1],'want':self.seller.speak('','want'),'actions':['ask want','buy flower'] if self.seller.want[1]=='stall' and self.stock else ['ask want'],'exits':['square','home','stall']}
    def act(self,who,verb):
        b=self.state(); s=self.seller; price=max(1,10-s.kind//2-s.mood//25)
        if verb=='buy flower' and verb in self.room()['actions'] and self.wallets[who]>=price and s.mood>=-60:
            self.wallets[who]-=price; self.stock-=1; self.flowers[who]=self.flowers.get(who,0)+1; s.observe(who,'buying a flower',5,self.tick,self.disabled); self.record('purchase: '+who,b); return True
        return False
    def save(self): return json.dumps(self.state(),sort_keys=True)
    @classmethod
    def load(cls,data):
        d=json.loads(data); d['seller']=Seller(**d['seller']); return cls(**d)
