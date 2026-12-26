"""Reproducible demonstration for CASE 02. Rule-based prototype, not a commercial AI agent."""
import json,re,time,hashlib
from pathlib import Path
source=Path('source-snapshot.json')
page=json.loads(source.read_text())
source_text=' '.join(v for h,v in page['body'])
src='https://tomdlabs.com/'+page['slug']+'/'
claims=[
 {'id':'E1','text':'In the synthetic unfamiliar-transition condition, completion increased from 49% to 77% with an imagination mechanism.','numbers':['49','77']},
 {'id':'E2','text':'With misleading cues, synthetic completion fell from 70% to 42%.','numbers':['70','42']},
 {'id':'E3','text':'The research asks if a decision system can detect changes in cue reliability early enough to adapt.','numbers':[]}
]
for c in claims:
  assert all(re.search(r'(?<!\d)'+n+r'%',source_text) for n in c['numbers'])
byid={c['id']:c for c in claims}
# one original editorial transformation, small no-code-look output with provenance.
outputs=[
 {'type':'Short video brief','title':'When imagination becomes a trap','body':'A synthetic decision task rose from 49% to 77% in one condition. Misleading cues flipped the result: 70% to 42%. What changed?','cite':['E1','E2']},
 {'type':'Carousel outline','title':'One hypothesis. Two environments.','body':'Slide 1: could a new plan outperform feedback? Slide 2: unfamiliar transition, 49% → 77%. Slide 3: misleading cue, 70% → 42%. Slide 4: what would reliable evidence look like?','cite':['E1','E2','E3']},
 {'type':'Source card','title':'A number is not a guarantee','body':'These are synthetic completion rates from the project. The experiment does not measure income, general AI intelligence, or commercial model performance.','cite':['E1','E2']},
 {'type':'Research post','title':'Why an AI should be able to revise its assumptions','body':'The research question is whether a system can adjust when cues become misleading. Explore the original method before making claims about real deployment.','cite':['E3']},
 {'type':'Audience question','title':'What evidence would make you change your plan?','body':'If the same approach improves one synthetic condition and fails another, how should a decision system decide when to trust a cue?','cite':['E1','E2','E3']}
]
def verify(o):
    # A narrow provenance check, not general fact checking. Every percentage must be
    # in evidence specifically referenced by that draft; all citation IDs must resolve.
    legal=set(n for c in o['cite'] for n in byid.get(c,{}).get('numbers',[]))
    pct=set(re.findall(r'(?<!\d)(\d+)%',o['body']))
    return bool(o['cite']) and all(c in byid for c in o['cite']) and pct.issubset(legal) and bool(src)
start=time.perf_counter()
checks=[dict(tool=o['type'],passed=verify(o)) for o in outputs]
bad=dict(type='Rejected draft',title='Invented claim',body='This system guarantees 100% completion.',cite=['E1'])
bad_rejected=not verify(bad)
assert all(c['passed'] for c in checks) and bad_rejected
res={'source':src,'source_title':page['title'],'claims':claims,'outputs':outputs,'checks':checks,'bad':bad,'bad_rejected':bad_rejected,'hash':hashlib.sha256(source_text.encode()).hexdigest()[:12]}
Path('proofkit.json').write_text(json.dumps(res,indent=2))
print('PASS:',sum(c['passed'] for c in checks),'of',len(checks),'artifact provenance checks;',len(claims),'evidence records; deliberate false claim rejected:',bad_rejected)
print('Source:',src)
