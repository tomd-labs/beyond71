import json,collections
case=json.load(open('fixture.json'))
facts=case['source']['facts']
out=[]
for c in case['claims']:
 actual=facts.get(c['field'])
 result='UNVERIFIED' if actual is None else 'SUPPORTED' if actual==c['value'] else 'CONTRADICTED'
 out.append(dict(id=c['id'],claim=c['text'],source=actual,status=result))
counts=dict(collections.Counter(x['status'] for x in out))
assert counts=={'SUPPORTED':3,'CONTRADICTED':2,'UNVERIFIED':1}
json.dump({'fictional_fixture':True,'mechanism':'deterministic exact field comparison, not an LLM assessment','counts':counts,'records':out},open('audit-results.json','w'),indent=2)
with open('evidence-brief.md','w') as f:
 f.write('# Evidence brief — North Quay Market (fictional)\n\nSynthetic demonstration only. First-party notice S1 is fictional. Only supported claims are included.\n\n')
 for row in out:
  if row['status']=='SUPPORTED':f.write('- '+row['claim']+' [S1]\n')
 f.write('\n## Need review\n')
 for row in out:
  if row['status']!='SUPPORTED':f.write('- '+row['status']+': '+row['claim']+'\n')
print(counts)
