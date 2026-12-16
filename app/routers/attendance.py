from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Attendance
from ..schemas import AttendanceBatch, AttendanceBatchResult, AttendanceRead, AttendanceUpdate
from ..services.attendance_service import mark_batch

router=APIRouter(prefix="/attendance",tags=["attendance"])
@router.post("/mark",response_model=AttendanceBatchResult,status_code=201)
def mark(p:AttendanceBatch,db:Session=Depends(get_db)):
    rows=mark_batch(db,p);return {"class_id":p.class_id,"attendance_date":p.attendance_date,"recorded_count":len(rows),"records":rows}
@router.get("",response_model=list[AttendanceRead])
def listing(attendance_date:date|None=None,start_date:date|None=None,end_date:date|None=None,student_id:int|None=None,class_id:int|None=None,status:str|None=None,skip:int=Query(0,ge=0),limit:int=Query(100,ge=1,le=1000),db:Session=Depends(get_db)):
    if start_date and end_date and start_date>end_date:raise HTTPException(422,"start_date must be on or before end_date")
    q=select(Attendance)
    if attendance_date:q=q.where(Attendance.attendance_date==attendance_date)
    if start_date:q=q.where(Attendance.attendance_date>=start_date)
    if end_date:q=q.where(Attendance.attendance_date<=end_date)
    if student_id:q=q.where(Attendance.student_id==student_id)
    if class_id:q=q.where(Attendance.class_id==class_id)
    if status:
        from ..models import AttendanceStatus
        try:st=AttendanceStatus(status.upper())
        except ValueError:raise HTTPException(422,"Invalid attendance status")
        q=q.where(Attendance.status==st)
    return list(db.scalars(q.offset(skip).limit(limit)).all())
def get_row(db,id):
    o=db.get(Attendance,id)
    if not o:raise HTTPException(404,"Attendance record not found")
    return o
@router.get("/{attendance_id}",response_model=AttendanceRead)
def read(attendance_id:int,db:Session=Depends(get_db)):return get_row(db,attendance_id)
@router.get("/student/{student_id}",response_model=list[AttendanceRead])
def by_student(student_id:int,db:Session=Depends(get_db)):return list(db.scalars(select(Attendance).where(Attendance.student_id==student_id)).all())
@router.get("/class/{class_id}",response_model=list[AttendanceRead])
def by_class(class_id:int,db:Session=Depends(get_db)):return list(db.scalars(select(Attendance).where(Attendance.class_id==class_id)).all())
@router.put("/{attendance_id}",response_model=AttendanceRead)
def update(attendance_id:int,p:AttendanceUpdate,db:Session=Depends(get_db)):
    o=get_row(db,attendance_id)
    for k,v in p.model_dump(exclude_unset=True).items():setattr(o,k,v)
    db.commit();db.refresh(o);return o
@router.delete("/{attendance_id}",status_code=204)
def delete(attendance_id:int,db:Session=Depends(get_db)):
    o=get_row(db,attendance_id)
    try:db.delete(o);db.commit()
    except IntegrityError as exc:db.rollback();raise HTTPException(409,"Attendance record cannot be deleted") from exc
