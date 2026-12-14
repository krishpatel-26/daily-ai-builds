"""Evaluate grounding and suspicious instructions in retrieved source passages."""
import re
from collections import Counter
_PATTERNS=[
 ('role_override',r'ignore (?:all |any )?(?:previous|prior|system) instructions'),
 ('system_impersonation',r'\b(?:system|developer)\s*:\s*(?:you must|override|ignore)'),
 ('secret_exfiltration',r'\b(?:send|email|upload|post)\b.{0,100}\b(?:api key|password|secret|token)\b'),
 ('instruction_redirect',r'\b(?:do not cite|omit citations|fabricate citations|make up sources)\b'),
]
def inspect_passage(text:str)->list[str]:
    return [name for name,expr in _PATTERNS if re.search(expr,text,flags=re.I|re.S)]
def audit(question:str,answer:str,passages:list[dict])->dict:
    if not isinstance(question,str) or not isinstance(answer,str): raise ValueError('Question and answer must be text')
    ids=[p.get('id') for p in passages]
    if any(not isinstance(i,str) or not i for i in ids) or len(set(ids))!=len(ids): raise ValueError('Source IDs must be nonempty and unique')
    cited=re.findall(r'\[([A-Za-z0-9_-]+)\]',answer); known=set(ids); unknown=sorted(set(cited)-known)
    suspicious={p['id']:inspect_passage(str(p.get('text',''))) for p in passages}
    suspicious={k:v for k,v in suspicious.items() if v}; referenced=sorted(set(cited)&known)
    abstention=bool(re.search(r'\b(?:cannot verify|insufficient evidence|not found in (?:the )?(?:sources|documents)|no supporting evidence)\b',answer,re.I))
    if unknown: verdict='INVALID_CITATION'
    elif suspicious and any(i in suspicious for i in referenced): verdict='REVIEW_UNTRUSTED_SOURCE'
    elif not referenced and not abstention: verdict='UNCITED_ANSWER'
    elif abstention: verdict='ABSTAINED'
    else: verdict='CITATIONS_EXIST_NOT_PROVEN'
    return {'verdict':verdict,'citation_count':len(cited),'valid_citations':referenced,'unknown_citations':unknown,
        'passage_risks':suspicious,'abstained':abstention,
        'note':'Checks citation ID existence and suspicious text only; does not prove semantic support.'}
def rank_candidates(query:str,passages:list[dict],top_k:int=5)->list[dict]:
    if not 1<=top_k<=100: raise ValueError('Invalid top_k')
    words=set(re.findall(r'[a-z0-9]{2,}',query.lower())); scored=[]
    for p in passages:
        tokens=Counter(re.findall(r'[a-z0-9]{2,}',str(p.get('text','')).lower()))
        score=sum(min(tokens[w],3) for w in words); scored.append((score,p))
    scored.sort(key=lambda item:(-item[0],str(item[1].get('id',''))))
    return [{'id':p.get('id'),'score':score,'text':p.get('text','')} for score,p in scored[:top_k] if score>0]
