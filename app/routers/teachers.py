from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Teacher
from ..schemas import TeacherCreate, TeacherRead, TeacherUpdate

router=APIRouter(prefix="/teachers",tags=["teachers"])
def get_teacher(db,id):
    obj=db.get(Teacher,id)
    if not obj: raise HTTPException(404,"Teacher not found")
    return obj
@router.post("",response_model=TeacherRead,status_code=201)
def create(p:TeacherCreate,db:Session=Depends(get_db)):
    obj=Teacher(**p.model_dump()); db.add(obj)
    try: db.commit(); db.refresh(obj)
    except IntegrityError as exc: db.rollback(); raise HTTPException(409,"Teacher code or email already exists") from exc
    return obj
@router.get("",response_model=list[TeacherRead])
def listing(is_active:bool|None=None,skip:int=Query(0,ge=0),limit:int=Query(100,ge=1,le=500),db:Session=Depends(get_db)):
    q=select(Teacher)
    if is_active is not None:q=q.where(Teacher.is_active==is_active)
    return list(db.scalars(q.offset(skip).limit(limit)).all())
@router.get("/{teacher_id}",response_model=TeacherRead)
def read(teacher_id:int,db:Session=Depends(get_db)):return get_teacher(db,teacher_id)
@router.put("/{teacher_id}",response_model=TeacherRead)
def update(teacher_id:int,p:TeacherUpdate,db:Session=Depends(get_db)):
    obj=get_teacher(db,teacher_id)
    for k,v in p.model_dump(exclude_unset=True).items():setattr(obj,k,v)
    try:db.commit();db.refresh(obj)
    except IntegrityError as exc:db.rollback();raise HTTPException(409,"Teacher code or email already exists") from exc
    return obj
@router.delete("/{teacher_id}",response_model=TeacherRead)
def delete(teacher_id:int,db:Session=Depends(get_db)):
    obj=get_teacher(db,teacher_id);obj.is_active=False;db.commit();db.refresh(obj);return obj
