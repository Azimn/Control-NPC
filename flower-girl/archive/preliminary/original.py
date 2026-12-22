"""Deterministic classical flower seller control. Python standard library only."""
from dataclasses import dataclass, field, asdict
import json
@dataclass
class Seller:
    sociable:int=7; brave:int=4; diligent:int=8; kind:int=7
    social:int=80; energy:int=80; mood:int=0; faction:int=1
    faction_global:bool=False; role:str='flower seller'
    want:tuple=('work','stall'); memory:list=field(default_factory=list)
    relations:dict=field(default_factory=dict)
    def observe(self, who, event, valence, tick, witnessed=True):
        if not witnessed:return
        self.memory=(self.memory+[[who,event,valence,tick]])[-10:]
        self.mood=max(-100,min(100,self.mood+valence))
        r=self.relations.setdefault(who,[0,0]); r[0]=max(-100,min(100,r[0]+valence)); r[1]=max(-100,min(100,r[1]+valence//4))
    def choose(self,hour):
        if hour<8 or hour>=18: self.want=('rest','home');return self.want
        scores=[((100-self.social)*self.sociable/2,'seek company','square'),((100-self.energy)*10,'rest','home'),(100*self.diligent/2,'work','stall')]
        _,a,b=max(scores);self.want=(a,b);return self.want
    def step(self,hour):
        a,b=self.choose(hour)
        self.social=max(0,min(100,self.social+(25 if a=='seek company' else -5)))
        self.energy=max(0,min(100,self.energy+(30 if a=='rest' else -8)))
        self.mood=int(self.mood*.8)
        return b
    def speak(self,who,keyword='hello'):
        if keyword=='want':return 'I want to '+self.want[0]+' at '+self.want[1]+'.'
        r=self.relations.get(who,[0,0]); prefix='Welcome, old friend.' if r[1]>=50 else 'Hello.'
        if r[0]<-25:prefix+=' I am not in the mood for favors.'
        memories=[m for m in self.memory if m[0]==who]
        return prefix+(' I remember '+memories[-1][1]+'.' if memories else '')
    def day(self):
        for r in self.relations.values():
            r[0]=int(r[0]*.8);r[1]+= (1 if r[0]>r[1] else -1 if r[0]<r[1] else 0)
    def save(self):return json.dumps(asdict(self))
    @classmethod
    def load(cls,s):return cls(**json.loads(s))

def evaluate():
    out=[]
    def gate(name,ok,evidence):out.append(dict(gate=name,passed=ok,evidence=evidence))
    s=Seller(); base=s.choose(12);s.social=0;social=s.choose(12);s.energy=0;rest=s.choose(12)
    gate('Choice',base[1]=='stall' and social[1]=='square' and rest[1]=='home',[base,social,rest])
    s=Seller();before=s.speak('Ada');s.observe('Ada','your help in the rain',20,1);after=s.speak('Ada');gate('Continuity',before!=after and 'rain' in after,[before,after])
    s.choose(12);gate('Agency',s.want[0] in s.speak('Ada','want'),s.speak('Ada','want'))
    s=Seller();
    for i in range(10):s.observe('Ada','help',24,i)
    s.observe('Ada','an insult',-100,11);s.observe('Ada','another insult',-40,12)
    # Strong bond requires sufficient accumulated history; test natural trajectory, no injected scores.
    gate('Relationships',s.relations['Ada'][1]>=50 and s.relations['Ada'][0]<-25,[s.relations['Ada'],s.speak('Ada')])
    s=Seller();s.observe('Ada','theft',-20,1,False);unseen=s.save();s.observe('Ada','theft',-20,1,True);gate('Society',False,{'unseen_unchanged':unseen==Seller().save(),'witnessed':s.relations,'missing':'explicit faction standing operation and multiple witnesses'})
    s=Seller();s.observe('Ada','help',20,1);night=s.step(22);s=Seller.load(s.save());morning=s.step(9);gate('Recurrence',night=='home' and morning=='stall' and 'help' in s.speak('Ada'),[night,morning,s.speak('Ada')])
    gate('Affordance',False,'No room interface or independent naive action selector implemented.')
    gate('Independence',False,'No independently operating companion or second inhabitant implemented.')
    gate('Recall',False,'Greeting recalls an event but no grounded self-report of changes in body, standing or history.')
    gate('Causality',False,'Event memory records direct changes but no complete causal trace for decay, scheduling or learning.')
    return out
if __name__=='__main__':
    results=evaluate();print(json.dumps(results,indent=2));print(f"{sum(r['passed'] for r in results)}/{len(results)} gates passed")
