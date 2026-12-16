from datetime import date
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from ..models import Attendance, SchoolClass, Student, Teacher
from ..schemas import AttendanceBatch

def mark_batch(db: Session, payload: AttendanceBatch) -> list[Attendance]:
    if payload.attendance_date > date.today():
        raise HTTPException(422, "Attendance date cannot be in the future")
    if len({r.student_id for r in payload.records}) != len(payload.records):
        raise HTTPException(422, "Duplicate student IDs in attendance batch")
    school_class = db.get(SchoolClass, payload.class_id)
    if not school_class:
        raise HTTPException(404, "Class not found")
    teacher = db.get(Teacher, payload.marked_by)
    if not teacher or not teacher.is_active:
        raise HTTPException(422, "Teacher does not exist or is inactive")
    ids = [r.student_id for r in payload.records]
    students = db.scalars(select(Student).where(Student.id.in_(ids))).all()
    if len(students) != len(ids):
        raise HTTPException(422, "One or more students do not exist")
    for student in students:
        if student.class_id != payload.class_id or student.section != school_class.section:
            raise HTTPException(422, f"Student {student.id} does not belong to this class and section")
        if not student.is_active:
            raise HTTPException(422, f"Student {student.id} is inactive")
    exists = db.scalar(select(Attendance.id).where(Attendance.student_id.in_(ids), Attendance.attendance_date == payload.attendance_date).limit(1))
    if exists:
        raise HTTPException(409, "Attendance already exists for one or more students on this date")
    rows = [Attendance(student_id=r.student_id, class_id=payload.class_id, attendance_date=payload.attendance_date, status=r.status, remarks=r.remarks, marked_by=payload.marked_by) for r in payload.records]
    try:
        db.add_all(rows)
        db.commit()
        for row in rows:
            db.refresh(row)
        return rows
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Attendance conflicts with an existing record") from exc
