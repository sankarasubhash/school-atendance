from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload
from ..database import get_db
from ..models import SchoolClass, Teacher
from ..schemas import ClassCreate, ClassDetails, ClassRead, ClassUpdate

router=APIRouter(prefix="/classes",tags=["classes"])
def check_teacher(db,tid):
    t=db.get(Teacher,tid)
    if not t or not t.is_active:raise HTTPException(422,"Assigned teacher does not exist or is inactive")
def get_class(db,cid):
    c=db.get(SchoolClass,cid)
    if not c:raise HTTPException(404,"Class not found")
    return c
@router.post("",response_model=ClassRead,status_code=201)
def create(p:ClassCreate,db:Session=Depends(get_db)):
    check_teacher(db,p.teacher_id);o=SchoolClass(**p.model_dump());db.add(o)
    try:db.commit();db.refresh(o)
    except IntegrityError as exc:db.rollback();raise HTTPException(409,"Class, section, and academic year already exist") from exc
    return o
@router.get("",response_model=list[ClassRead])
def listing(academic_year:str|None=None,db:Session=Depends(get_db)):
    q=select(SchoolClass)
    if academic_year:q=q.where(SchoolClass.academic_year==academic_year)
    return list(db.scalars(q).all())
@router.get("/{class_id}",response_model=ClassDetails)
def read(class_id:int,db:Session=Depends(get_db)):
    obj=db.scalar(select(SchoolClass).options(selectinload(SchoolClass.students)).where(SchoolClass.id==class_id))
    if not obj:raise HTTPException(404,"Class not found")
    return obj
@router.put("/{class_id}",response_model=ClassRead)
def update(class_id:int,p:ClassUpdate,db:Session=Depends(get_db)):
    o=get_class(db,class_id);data=p.model_dump(exclude_unset=True)
    if "teacher_id" in data:check_teacher(db,data["teacher_id"])
    for k,v in data.items():setattr(o,k,v)
    try:db.commit();db.refresh(o)
    except IntegrityError as exc:db.rollback();raise HTTPException(409,"Class, section, and academic year already exist") from exc
    return o
