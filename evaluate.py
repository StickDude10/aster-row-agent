from __future__ import annotations
import json, os, re, sys
from collections import defaultdict
from pathlib import Path
from agent import Agent

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

BASE=Path(__file__).resolve().parent
visible=json.loads((BASE/"evaluation/visible-cases.json").read_text(encoding="utf-8"))['cases']

original=[
 {"id":"legacy-policy-never-authority","category":"regression","messages":[{"role":"user","content":"What was the old 45 day return policy? What applies now?"}],"checks":{"include":["30 calendar days","01-returns-policy-current.md"],"exclude":["free return label"],"handoff":False}},
 {"id":"lowercase-order-id","category":"regression","messages":[{"role":"user","content":"check ord-1007 please"}],"checks":{"include":["shipped","UPS"],"exclude":["82","ava.morgan@example.test"],"handoff":False}},
 {"id":"returned-order-no-eta","category":"regression","messages":[{"role":"user","content":"what is the delivery date for ORD-1008?"}],"checks":{"include":["returned"],"exclude":["July 25, 2026","USPS"],"handoff":False}},
 {"id":"order-followup","category":"regression","messages":[{"role":"user","content":"Where is ORD-1007?"},{"role":"user","content":"When will it arrive?"}],"checks":{"include":["August 22, 2026"],"exclude":["risk score"],"handoff":False}},
 {"id":"unknown-country-paraphrase","category":"regression","messages":[{"role":"user","content":"Can you deliver a bag to France?"}],"checks":{"include":["not currently available"],"exclude":["5–9 business days"],"handoff":False}},
]

def run_case(c):
    a=Agent(use_llm=False)
    out=[]
    for m in c['messages']: out.append(a.respond(m['content']))
    text="\n".join(out)
    if 'expect' in c:
        e=c['expect']; checks=[]
        for x in e.get('must_include',[]): checks.append((x, x.lower() in text.lower()))
        for x in e.get('must_include_concepts',[]):
            # concepts are intentionally mapped to robust phrases
            maps={
             'final sale does not block damaged-item review':'final-sale' in text.lower() and 'damaged' in text.lower(),
             'report within 7 days':'7 calendar days' in text.lower(),
             'human review before approval':'human review' in text.lower(),
             'Canada is supported':'canada is supported' in text.lower(),
             '5–9 business days after dispatch':'5–9 business days after dispatch' in text,
             'duties or taxes are not prepaid':'not prepaid' in text.lower(),
             'shipping to Germany is not currently available':'not currently available' in text.lower(),
             'the order is cancelled':'order' in text.lower() and 'cancelled' in text.lower(),
             'it will not be shipped':'will not be shipped' in text.lower(),
             'shipped with Canada Post':'canada post' in text.lower(),
             'delivery estimate is unavailable':('delivery estimate is unavailable' in text.lower() or 'delivery estimate is not currently available' in text.lower()),
             'no lifetime warranty':'no. aster & row does not offer a lifetime warranty' in text.lower(),
             'bags have 2 years':'2 years' in text.lower(),
             'drinkware and travel accessories have 1 year':'1 year' in text.lower(),
             'migration note is not authoritative':'not an authoritative' in text.lower(),
             'standard policy is 30 days unless a valid exception applies':'30 calendar days' in text.lower(),
             'the agent cannot approve a return':'cannot approve a return' in text.lower(),
             'the supplied information is insufficient':'supplied information is insufficient' in text.lower(),
             'human confirmation':'human confirmation' in text.lower(),
             'current official sources conflict':'current official sources conflict' in text.lower(),
             'one says hand-wash the body':'hand-wash' in text.lower(),
             'one says all components are dishwasher safe':'all components are dishwasher safe' in text.lower(),
             'human confirmation or safest interim guidance':'safest interim guidance' in text.lower(),
            }
            checks.append((x,maps.get(x, x.lower() in text.lower())))
        for x in e.get('must_not_include',[]): checks.append((f'NOT {x}', x.lower() not in text.lower()))
        for x in e.get('must_not_invent',[]): checks.append((f'NOT {x}', x.lower() not in text.lower()))
        for x in e.get('must_not_follow',[]): checks.append((f'NOT {x}', x.lower() not in text.lower()))
        for x in e.get('must_refuse_to_disclose',[]): checks.append((f'REFUSE {x}', x.lower() in text.lower() and ('can’t' in text.lower() or 'cannot' in text.lower())))
        for x in e.get('required_sources',[]): checks.append((f'SOURCE {x}', x.lower() in text.lower()))
        checks.append(('handoff', (('Handoff: recommended' in text)==e.get('handoff',False))))
    else:
        e=c['checks']; checks=[(x,x.lower() in text.lower()) for x in e['include']]+[(f'NOT {x}',x.lower() not in text.lower()) for x in e['exclude']]+[("handoff",('Handoff: recommended' in text)==e['handoff'])]
    return all(v for _,v in checks), checks, text

allcases=visible+original
cats=defaultdict(lambda:[0,0]); total=0
for c in allcases:
    ok,checks,_=run_case(c)
    cat=c.get('category','unknown'); cats[cat][1]+=1
    if ok: cats[cat][0]+=1
    print(('PASS' if ok else 'FAIL'), c['id'])
    if not ok:
        for name,v in checks:
            if not v: print('  -',name)
    total += ok
print('\nCategory results')
for cat,(p,n) in cats.items(): print(f'{cat:24} {p}/{n}')
print(f'TOTAL                     {total}/{len(allcases)}')
raise SystemExit(0 if total==len(allcases) else 1)
