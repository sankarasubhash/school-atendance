from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Attendance, AttendanceStatus, SchoolClass, Student
from ..schemas import ClassReport, DailyReport, StudentReport
from ..services.report_service import student_report, summarize
from ..settings import settings

router=APIRouter(prefix="/reports",tags=["reports"])
def date_filter(query,start_date,end_date):
    if start_date and end_date and start_date>end_date:raise HTTPException(422,"start_date must be on or before end_date")
    if start_date:query=query.where(Attendance.attendance_date>=start_date)
    if end_date:query=query.where(Attendance.attendance_date<=end_date)
    return query
@router.get("/student/{student_id}",response_model=StudentReport)
def student_summary(student_id:int,start_date:date|None=None,end_date:date|None=None,db:Session=Depends(get_db)):
    s=db.get(Student,student_id)
    if not s:raise HTTPException(404,"Student not found")
    return student_report(db,s,start_date,end_date)
@router.get("/class/{class_id}",response_model=ClassReport)
def class_summary(class_id:int,start_date:date|None=None,end_date:date|None=None,db:Session=Depends(get_db)):
    c=db.get(SchoolClass,class_id)
    if not c:raise HTTPException(404,"Class not found")
    rows=list(db.scalars(date_filter(select(Attendance).where(Attendance.class_id==class_id),start_date,end_date)).all())
    counts,pct=summarize(rows);students=list(db.scalars(select(Student.id).where(Student.class_id==class_id,Student.is_active.is_(True))).all())
    return {"class_id":c.id,"class_name":c.class_name,"section":c.section,"total_students":len(students),"present_count":counts[AttendanceStatus.PRESENT],"absent_count":counts[AttendanceStatus.ABSENT],"late_count":counts[AttendanceStatus.LATE],"half_day_count":counts[AttendanceStatus.HALF_DAY],"attendance_percentage":pct}
@router.get("/daily",response_model=DailyReport)
def daily_summary(attendance_date:date,start_date:date|None=None,end_date:date|None=None,db:Session=Depends(get_db)):
    rows=list(db.scalars(select(Attendance).where(Attendance.attendance_date==attendance_date)).all());counts,pct=summarize(rows)
    return {"attendance_date":attendance_date,"total_records":len(rows),"present_count":counts[AttendanceStatus.PRESENT],"absent_count":counts[AttendanceStatus.ABSENT],"late_count":counts[AttendanceStatus.LATE],"half_day_count":counts[AttendanceStatus.HALF_DAY],"attendance_percentage":pct}
@router.get("/low-attendance")
def low_attendance(threshold:float|None=Query(None,ge=0,le=100),start_date:date|None=None,end_date:date|None=None,db:Session=Depends(get_db)):
    q=select(Student).where(Student.is_active.is_(True))
    cutoff=settings.attendance_threshold if threshold is None else threshold
    summaries=[student_report(db,s,start_date,end_date) for s in db.scalars(q).all()]
    return [summary for summary in summaries if summary["attendance_percentage"]<cutoff]
