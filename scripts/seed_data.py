"""Add deterministic fictional demo rows. Existing rows are preserved."""
import random
from datetime import date, timedelta
from sqlalchemy import select
from app.database import SessionLocal
from app.models import Attendance, AttendanceStatus, SchoolClass, Student, Teacher
random.seed(2026)
statuses=[AttendanceStatus.PRESENT]*7+[AttendanceStatus.ABSENT,AttendanceStatus.LATE,AttendanceStatus.HALF_DAY]
def seed():
    db=SessionLocal()
    try:
        teachers=[]
        for i,(first,last) in enumerate([("Asha","Sharma"),("Rahul","Verma"),("Meera","Patel"),("Arjun","Nair")],1):
            t=db.scalar(select(Teacher).where(Teacher.teacher_code==f"TCH{i:03}"))
            if not t:t=Teacher(teacher_code=f"TCH{i:03}",first_name=first,last_name=last,email=f"teacher{i}@smartattend.example",phone=f"+9198000000{i:02}");db.add(t);db.flush()
            teachers.append(t)
        classes=[]
        for i,(label,section) in enumerate([("Class 9","A"),("Class 9","B"),("Class 10","A"),("Class 10","B")]):
            c=db.scalar(select(SchoolClass).where(SchoolClass.class_name==label,SchoolClass.section==section,SchoolClass.academic_year=="2026-2027"))
            if not c:c=SchoolClass(class_name=label,section=section,academic_year="2026-2027",teacher_id=teachers[i].id);db.add(c);db.flush()
            classes.append(c)
        students=[];firsts=["Aarav","Ananya","Vivaan","Diya","Aditya","Isha","Kabir","Saanvi","Rohan","Myra"];lasts=["Sharma","Patel","Nair","Reddy","Kumar","Singh","Mehta","Das","Iyer","Joshi"]
        for i in range(40):
            code=f"STU{i+1:03}";s=db.scalar(select(Student).where(Student.student_code==code));c=classes[i//10]
            if not s:s=Student(student_code=code,first_name=firsts[i%10],last_name=lasts[(i*3)%10],email=f"student{i+1}@smartattend.example",phone=f"+9197000000{i+1:02}",date_of_birth=date(2011 if i<20 else 2010,1+(i%12),1+(i%27)),admission_date=date(2024,4,1),class_id=c.id,section=c.section);db.add(s);db.flush()
            students.append(s)
        db.commit();today=date.today()
        for i,s in enumerate(students):
            for day_offset in range(30,0,-1):
                attendance_date=today-timedelta(days=day_offset)
                if db.scalar(select(Attendance.id).where(Attendance.student_id==s.id,Attendance.attendance_date==attendance_date)):continue
                status=(AttendanceStatus.PRESENT if day_offset%20 else AttendanceStatus.LATE) if i%4==0 else (statuses[(day_offset+i)%len(statuses)] if i%4 in (1,2) else (AttendanceStatus.PRESENT if day_offset%3 else AttendanceStatus.ABSENT))
                db.add(Attendance(student_id=s.id,class_id=s.class_id,attendance_date=attendance_date,status=status,marked_by=classes[i//10].teacher_id))
        db.commit()
    finally:db.close()
if __name__=="__main__":seed()
