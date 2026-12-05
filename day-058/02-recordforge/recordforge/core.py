"""Synthetic academic records, deterministic reconciliation, human approval gate."""
import random,csv,io,statistics,math
from collections import defaultdict,Counter

SUBJECTS=('AI101','MAT103','BUS107','ENG108')

def sample(seed=58,count=650):
    if not 20<=count<=5000:raise ValueError('student count must be 20..5000')
    rng=random.Random(seed)
    master=[{'student_id':f'MSU{i+1:05}', 'name':f'Student {i+1:05}', 'programme':('BCA','BBA','BSc')[i%3]} for i in range(count)]
    marks=[]
    for i,s in enumerate(master):
        for subject in SUBJECTS:
            if rng.random()<.035:continue
            score=rng.randint(32,99)
            marks.append({'student_id':s['student_id'],'subject':subject,'marks':str(score),'source':f'faculty_{rng.randint(1,8)}.csv'})
    # Deliberately inject operational data-quality defects for demonstration.
    marks += [dict(marks[0]),{'student_id':'MSU99999','subject':'AI101','marks':'85','source':'faculty_extra.csv'},
        {'student_id':master[4]['student_id'],'subject':'UNKNOWN','marks':'70','source':'faculty_extra.csv'},
        {'student_id':master[6]['student_id'],'subject':'ENG108','marks':'115','source':'faculty_extra.csv'},
        {'student_id':master[8]['student_id'],'subject':'AI101','marks':'N/A','source':'faculty_extra.csv'}]
    rng.shuffle(marks)
    return master,marks

def parse_csv(data,fields):
    if isinstance(data,bytes):data=data.decode('utf-8-sig')
    reader=csv.DictReader(io.StringIO(data))
    if not reader.fieldnames or any(f not in reader.fieldnames for f in fields):raise ValueError('missing columns: '+', '.join(fields))
    return [{key:(value or '').strip() for key,value in row.items()} for row in reader]

def csv_bytes(cols,rows):
    output=io.StringIO(newline='');w=csv.DictWriter(output,fieldnames=cols,extrasaction='ignore');w.writeheader();w.writerows(rows);return output.getvalue().encode('utf-8-sig')

def reconcile(master,marks,pass_mark=40):
    if not 0<=pass_mark<=100:raise ValueError('pass mark must be 0..100')
    ids={};issues=[]
    for s in master:
        sid=s.get('student_id','').strip()
        if not sid or sid in ids:issues.append({'type':'DUPLICATE_MASTER_ID','student_id':sid,'subject':'','detail':'Empty or duplicate student ID'})
        else:ids[sid]=s
    accepted={};seen=set()
    for rownum,row in enumerate(marks,1):
        sid=row.get('student_id','').strip();course=row.get('subject','').strip();raw=row.get('marks','').strip();key=(sid,course)
        def flag(code,detail):issues.append({'type':code,'student_id':sid,'subject':course,'detail':detail})
        if not sid or sid not in ids:flag('UNKNOWN_STUDENT','Student ID not found in master data');continue
        if course not in SUBJECTS:flag('INVALID_SUBJECT','Subject not in configured course list');continue
        if key in seen:
            flag('DUPLICATE_MARK','More than one record for student and course')
            # Remove any previously accepted value to avoid silently choosing a conflicting mark.
            accepted.pop(key,None)
            continue
        seen.add(key)
        try:
            score=float(raw)
            if not math.isfinite(score) or score<0 or score>100:raise ValueError('out of range')
        except (ValueError,TypeError):flag('INVALID_MARK','Marks must be numeric in [0,100]');continue
        accepted[key]=score
    # Any duplicate student-course key must remain excluded even if more rows follow.
    duplicates={(x['student_id'],x['subject']) for x in issues if x['type']=='DUPLICATE_MARK'}
    for key in duplicates:accepted.pop(key,None)
    missing=[]
    for sid in ids:
        for course in SUBJECTS:
            if (sid,course) not in accepted:
                missing.append({'student_id':sid,'subject':course,'type':'MISSING_OR_UNRESOLVED_MARK','detail':'No approved, unique valid mark'})
    students=[]
    for sid,s in ids.items():
        grades=[accepted[(sid,c)] for c in SUBJECTS if (sid,c) in accepted]
        complete=len(grades)==len(SUBJECTS)
        status='REVIEW' if not complete else 'PASS' if all(x>=pass_mark for x in grades) else 'FAIL'
        students.append({'student_id':sid,'name':s.get('name',''),'programme':s.get('programme',''),'courses_recorded':len(grades),'average':round(sum(grades)/len(grades),2) if grades else None,'status':status})
    metrics={'students':len(ids),'submitted_marks':len(marks),'valid_unique_marks':len(accepted),'issues':len(issues),'unresolved_course_marks':len(missing),'complete_students':sum(s['status']!='REVIEW' for s in students),'students_requiring_review':sum(s['status']=='REVIEW' for s in students)}
    return {'metrics':metrics,'issues':issues,'missing':missing,'students':students,'accepted':accepted,'master':master,'source_rows':marks}

def validate_publish(result,approved=False):
    if not approved:raise PermissionError('Explicit academic approval required before producing approved results')
    if result['issues'] or result['missing'] or any(s['status']=='REVIEW' for s in result['students']):
        raise ValueError('All errors and missing marks must be resolved before approving final results')
    return True

def preview_export(result):
    fields=['student_id','name','programme','courses_recorded','average','status']
    return csv_bytes(fields,result['students'])

def exception_export(result):
    return csv_bytes(['type','student_id','subject','detail'],result['issues']+result['missing'])

def raw_export(result):
    return csv_bytes(['student_id','subject','marks','source'],result['source_rows'])

def report(seed=58,count=650,pass_mark=40):
    r=reconcile(*sample(seed,count),pass_mark)
    counts=Counter(x['type'] for x in r['issues'])
    return {'project':'RecordForge','sample':{'seed':seed,'student_count':count,'subjects':list(SUBJECTS)},'metrics':r['metrics'],'issue_types':dict(counts),'issues':r['issues'][:30],'student_preview':r['students'][:25], 'approval_status':'BLOCKED — outstanding data-quality exceptions', 'disclaimer':'Synthetic records only. Marks and grades shown are previews and are not approved university results.'}
