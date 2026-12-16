from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import SchoolClass, Student
from ..schemas import StudentCreate, StudentRead, StudentUpdate

router = APIRouter(prefix="/students", tags=["students"])
def get_student(db: Session, student_id: int) -> Student:
    obj = db.get(Student, student_id)
    if not obj: raise HTTPException(404, "Student not found")
    return obj
@router.post("", response_model=StudentRead, status_code=201)
def create(payload: StudentCreate, db: Session = Depends(get_db)):
    cls = db.get(SchoolClass, payload.class_id)
    if not cls or cls.section != payload.section: raise HTTPException(422, "Class and section do not match")
    obj = Student(**payload.model_dump()); db.add(obj)
    try: db.commit(); db.refresh(obj)
    except IntegrityError as exc: db.rollback(); raise HTTPException(409, "Student code or email already exists") from exc
    return obj
@router.get("", response_model=list[StudentRead])
def list_students(class_id: int | None = None, section: str | None = None, is_active: bool | None = None, skip: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=500), db: Session = Depends(get_db)):
    q = select(Student)
    if class_id is not None: q = q.where(Student.class_id == class_id)
    if section is not None: q = q.where(Student.section == section)
    if is_active is not None: q = q.where(Student.is_active == is_active)
    return list(db.scalars(q.offset(skip).limit(limit)).all())
@router.get("/{student_id}", response_model=StudentRead)
def read(student_id: int, db: Session = Depends(get_db)): return get_student(db, student_id)
@router.put("/{student_id}", response_model=StudentRead)
def update(student_id: int, payload: StudentUpdate, db: Session = Depends(get_db)):
    obj = get_student(db, student_id); data = payload.model_dump(exclude_unset=True)
    if "class_id" in data or "section" in data:
        cid = data.get("class_id", obj.class_id); sec = data.get("section", obj.section); cls = db.get(SchoolClass, cid)
        if not cls or cls.section != sec: raise HTTPException(422, "Class and section do not match")
    for k,v in data.items(): setattr(obj,k,v)
    try: db.commit(); db.refresh(obj)
    except IntegrityError as exc: db.rollback(); raise HTTPException(409, "Student code or email already exists") from exc
    return obj
@router.delete("/{student_id}", response_model=StudentRead)
def delete(student_id: int, db: Session = Depends(get_db)):
    obj = get_student(db, student_id); obj.is_active = False; db.commit(); db.refresh(obj); return obj
