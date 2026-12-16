import json, re, importlib
keys=json.load(open('keys.json'))
U={}
for m in 'abcdefg':
    U.update(importlib.import_module('ui_'+m).U)
D={}; bad=[]; skip=set()
for i,(ln,k) in enumerate(keys):
    if i not in U: bad.append(('MISSING',i,k[:60])); continue
    v=U[i]
    if v is None: skip.add(k); continue
    if callable(v): v=v(k)
    nk=k.count('{}'); nv=len(re.findall(r'\{\d*\}',v))
    if nk!=nv: bad.append(('PH',i,nk,nv,k[:60]))
    D[k]=v
print(len(D),'traductions,',len(skip),'ignorées')
for b in bad: print(b)
for k in list(D):
    if 'un Bien de luxe (10 $ + Conscience)' in k: D[k.replace('(10 $ + Conscience)','(15 $ + Conscience)')]=D.pop(k)
json.dump({'D':D,'skip':sorted(skip)},open('ui_dict.json','w'),ensure_ascii=False)
