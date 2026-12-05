"""Deterministic examination timetable engine: synthetic data only."""
from dataclasses import dataclass, asdict
import csv, io, random
from collections import Counter, defaultdict

SLOTS=("MON 09:00", "MON 14:00", "TUE 09:00", "TUE 14:00", "WED 09:00", "WED 14:00", "THU 09:00", "THU 14:00")
@dataclass(frozen=True)
class Room:
    name: str
    seats: int
@dataclass(frozen=True)
class Student:
    id: str
    name: str
    courses: tuple[str,...]
    attendance: dict

COURSES=("AI101","DS102","MAT103","PHY104","CSE105","COM106","BUS107","ENG108","SEC109","ROB110","STA111","ECO112")
ROOMS=(Room('A-101',90),Room('A-102',80),Room('B-201',75),Room('B-202',65))
INVIGILATORS=("Faculty A","Faculty B","Faculty C","Faculty D","Faculty E","Faculty F","Faculty G","Faculty H")

def sample(seed=58,n=420):
    if not 12<=n<=2000: raise ValueError('student count must be 12..2000')
    rng=random.Random(seed)
    students=[]
    for i in range(n):
        # Cohorts overlap; scheduling cannot put shared-course students in simultaneous exams.
        base=(i%4)*3
        chosen=tuple(sorted(set(rng.sample(COURSES[base:base+3],2)+rng.sample(COURSES,1))))
        attendance={c:round(rng.uniform(.62,.98),3) for c in chosen}
        students.append(Student(f'MSU{i+1:05}',f'Student {i+1:05}',chosen,attendance))
    return students

def eligible(student, course, minimum=.75):
    if not 0<=minimum<=1: raise ValueError('minimum must be 0..1')
    return course in student.courses and student.attendance[course]>=minimum

def plan(students=None,slots=SLOTS,rooms=ROOMS,invigilators=INVIGILATORS,minimum=.75):
    students=students if students is not None else sample()
    if not slots or not rooms or not invigilators: raise ValueError('slots, rooms and invigilators are required')
    if len(set(slots))!=len(slots) or len({r.name for r in rooms})!=len(rooms):raise ValueError('duplicate resources')
    if not all(r.seats>0 for r in rooms):raise ValueError('room capacity must be positive')
    if len({s.id for s in students})!=len(students):raise ValueError('duplicate student IDs')
    registrations={c:[s for s in students if c in s.courses] for c in COURSES}
    # Eligibility and shortage cases are separated; no automatic final academic decision.
    allowed={c:[s for s in registrations[c] if eligible(s,c,minimum)] for c in COURSES}
    shortages=[{'student_id':s.id,'course':c,'attendance_pct':round(s.attendance[c]*100,1)} for c in COURSES for s in registrations[c] if not eligible(s,c,minimum)]
    # Heuristic: largest eligible cohorts first, then choose best room+slot fit.
    scheduled=[];unassigned=[];room_busy=set();faculty_busy=set();student_busy=set()
    for c in sorted(COURSES,key=lambda x:(-len(allowed[x]),x)):
        ids={s.id for s in allowed[c]}
        candidates=[]
        for slot_i,slot in enumerate(slots):
            if any((sid,slot) in student_busy for sid in ids):continue
            for room in rooms:
                if len(ids)>room.seats or (room.name,slot) in room_busy:continue
                for faculty in invigilators:
                    if (faculty,slot) in faculty_busy:continue
                    waste=room.seats-len(ids)
                    candidates.append((slot_i*2+waste/100,slot_i,waste,room.name,faculty,slot,room))
        if not candidates:
            unassigned.append({'course':c,'eligible_students':len(ids),'reason':'No conflict-free room/slot/faculty combination'})
            continue
        _,_,_,_,faculty,slot,room=min(candidates)
        scheduled.append({'course':c,'slot':slot,'room':room.name,'capacity':room.seats,'invigilator':faculty,'eligible_students':len(ids)})
        room_busy.add((room.name,slot));faculty_busy.add((faculty,slot))
        student_busy.update((sid,slot) for sid in ids)
    scheduled.sort(key=lambda e:(slots.index(e['slot']),e['room']))
    return {'students':students,'schedule':scheduled,'unassigned':unassigned,'shortages':shortages,'allowed':allowed,'registrations':registrations,'minimum':minimum}

def validate(result):
    violations=[];busy_students=set();rooms=set();staff=set()
    for item in result['schedule']:
        c,slot=item['course'],item['slot'];key=(item['room'],slot);fkey=(item['invigilator'],slot)
        if key in rooms:violations.append(f'double-booked room {key}')
        if fkey in staff:violations.append(f'double-booked invigilator {fkey}')
        rooms.add(key);staff.add(fkey)
        if len(result['allowed'][c])>item['capacity']:violations.append(f'room over capacity {c}')
        for s in result['allowed'][c]:
            k=(s.id,slot)
            if k in busy_students:violations.append(f'overlapping exam for {s.id}')
            busy_students.add(k)
    return violations

def csv_file(headers,rows):
    out=io.StringIO(newline='');w=csv.writer(out);w.writerow(headers);w.writerows(rows);return out.getvalue().encode('utf-8-sig')

def downloads(result,kind):
    if kind=='datesheet':return csv_file(['Course','Slot','Room','Invigilator','Eligible students'],[[x[k] for k in ('course','slot','room','invigilator','eligible_students')] for x in result['schedule']])
    if kind=='attendance':
        rows=[]
        for x in result['schedule']:
            for s in result['allowed'][x['course']]:rows.append([x['course'],x['slot'],x['room'],s.id,s.name,''])
        return csv_file(['Course','Slot','Room','Student ID','Name','Present (Y/N)'],rows)
    if kind=='eligibility':return csv_file(['Student ID','Course','Attendance (%)','Status'],[[x['student_id'],x['course'],x['attendance_pct'],'REVIEW REQUIRED'] for x in result['shortages']])
    if kind=='exceptions':return csv_file(['Course','Eligible students','Reason'],[[x['course'],x['eligible_students'],x['reason']] for x in result['unassigned']])
    raise ValueError('unsupported download')

def report(seed=58,n=420,minimum=.75):
    result=plan(sample(seed,n),minimum=minimum)
    return {'project':'ExamPilot','sample':{'seed':seed,'students':n,'courses':len(COURSES),'rooms':len(ROOMS),'slots':len(SLOTS),'faculty':len(INVIGILATORS)},'metrics':{'scheduled_exams':len(result['schedule']),'unassigned_exams':len(result['unassigned']),'eligibility_review_rows':len(result['shortages']),'timetable_violations':len(validate(result))},'schedule':result['schedule'],'unassigned':result['unassigned'],'eligibility_exceptions':result['shortages'][:25], 'disclaimer':'Synthetic university records. Eligibility is a configurable administrative review flag, not an authoritative decision.'}
