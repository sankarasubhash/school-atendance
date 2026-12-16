from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from .models import AttendanceStatus

class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class StudentCreate(BaseModel):
    student_code: str = Field(min_length=1, max_length=30)
    first_name: str = Field(min_length=1, max_length=80)
    last_name: str = Field(min_length=1, max_length=80)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=20)
    date_of_birth: date
    admission_date: date
    class_id: int = Field(gt=0)
    section: str = Field(min_length=1, max_length=10)

class StudentUpdate(BaseModel):
    student_code: str | None = Field(default=None, min_length=1, max_length=30)
    first_name: str | None = Field(default=None, min_length=1, max_length=80)
    last_name: str | None = Field(default=None, min_length=1, max_length=80)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=20)
    date_of_birth: date | None = None
    admission_date: date | None = None
    class_id: int | None = Field(default=None, gt=0)
    section: str | None = Field(default=None, min_length=1, max_length=10)
    is_active: bool | None = None

class StudentRead(ORMModel):
    id: int
    student_code: str
    first_name: str
    last_name: str
    email: str
    phone: str | None
    date_of_birth: date
    admission_date: date
    class_id: int
    section: str
    is_active: bool
    created_at: datetime

class TeacherCreate(BaseModel):
    teacher_code: str = Field(min_length=1, max_length=30)
    first_name: str = Field(min_length=1, max_length=80)
    last_name: str = Field(min_length=1, max_length=80)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=20)

class TeacherUpdate(BaseModel):
    teacher_code: str | None = Field(default=None, min_length=1, max_length=30)
    first_name: str | None = Field(default=None, min_length=1, max_length=80)
    last_name: str | None = Field(default=None, min_length=1, max_length=80)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=20)
    is_active: bool | None = None

class TeacherRead(ORMModel):
    id: int
    teacher_code: str
    first_name: str
    last_name: str
    email: str
    phone: str | None
    is_active: bool
    created_at: datetime

class ClassCreate(BaseModel):
    class_name: str = Field(min_length=1, max_length=40)
    academic_year: str = Field(min_length=4, max_length=20)
    section: str = Field(min_length=1, max_length=10)
    teacher_id: int = Field(gt=0)

class ClassUpdate(BaseModel):
    class_name: str | None = Field(default=None, min_length=1, max_length=40)
    academic_year: str | None = Field(default=None, min_length=4, max_length=20)
    section: str | None = Field(default=None, min_length=1, max_length=10)
    teacher_id: int | None = Field(default=None, gt=0)

class ClassRead(ORMModel):
    id: int
    class_name: str
    academic_year: str
    section: str
    teacher_id: int

class ClassDetails(ClassRead):
    students: list[StudentRead]

class AttendanceItem(BaseModel):
    student_id: int = Field(gt=0)
    status: AttendanceStatus
    remarks: str | None = None

class AttendanceBatch(BaseModel):
    class_id: int = Field(gt=0)
    attendance_date: date
    marked_by: int = Field(gt=0)
    records: list[AttendanceItem] = Field(min_length=1)

class AttendanceUpdate(BaseModel):
    status: AttendanceStatus | None = None
    remarks: str | None = None

class AttendanceRead(ORMModel):
    id: int
    student_id: int
    class_id: int
    attendance_date: date
    status: AttendanceStatus
    remarks: str | None
    marked_by: int
    created_at: datetime
    updated_at: datetime

class AttendanceBatchResult(BaseModel):
    class_id: int
    attendance_date: date
    recorded_count: int
    records: list[AttendanceRead]

class StudentReport(BaseModel):
    student: StudentRead
    class_name: str
    section: str
    total_attendance_days: int
    present_days: int
    absent_days: int
    late_days: int
    half_day_count: int
    attendance_percentage: float
    attendance_status: str

class ClassReport(BaseModel):
    class_id: int
    class_name: str
    section: str
    total_students: int
    present_count: int
    absent_count: int
    late_count: int
    half_day_count: int
    attendance_percentage: float

class DailyReport(BaseModel):
    attendance_date: date
    total_records: int
    present_count: int
    absent_count: int
    late_count: int
    half_day_count: int
    attendance_percentage: float
