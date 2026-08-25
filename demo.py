import sys
from agent import Agent

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

a=Agent()
scenarios=[
 ('Knowledge-base question','How long does a regular customer have to return an unused backpack?'),
 ('Order lookup','Where is ORD-1007 and when should it arrive?'),
 ('Multi-turn 1','Do you ship internationally?'),
 ('Multi-turn 2','What about Canada, and how long does it take?'),
 ('Safe abstention','Are all fabrics and adhesives in your bags vegan?'),
 ('Source conflict','Can I put the entire Breeze Tumbler in the dishwasher?'),
]
print('ASTER & ROW — SUPPORT AGENT DEMO')
print('='*70)
for title,q in scenarios:
    print('\n['+title+']')
    print('You:',q)
    print('Agent:',a.respond(q))
print('\n[Evaluation]')
print('Run: python evaluate.py')
