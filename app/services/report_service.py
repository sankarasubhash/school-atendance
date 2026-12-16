from collections import Counter
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..models import Attendance, AttendanceStatus, SchoolClass, Student

def summarize(rows: list[Attendance]) -> tuple[Counter, float]:
    counts = Counter(row.status for row in rows)
    marked = len(rows)
    weighted = counts[AttendanceStatus.PRESENT] + counts[AttendanceStatus.LATE] + 0.5 * counts[AttendanceStatus.HALF_DAY]
    return counts, round(weighted / marked * 100, 2) if marked else 0.0

def student_report(db: Session, student: Student, start_date=None, end_date=None) -> dict:
    query = select(Attendance).where(Attendance.student_id == student.id)
    if start_date: query = query.where(Attendance.attendance_date >= start_date)
    if end_date: query = query.where(Attendance.attendance_date <= end_date)
    rows = list(db.scalars(query).all())
    counts, pct = summarize(rows)
    school_class = db.get(SchoolClass, student.class_id)
    return {"student": student, "class_name": school_class.class_name if school_class else "", "section": student.section,
            "total_attendance_days": len(rows), "present_days": counts[AttendanceStatus.PRESENT],
            "absent_days": counts[AttendanceStatus.ABSENT], "late_days": counts[AttendanceStatus.LATE],
            "half_day_count": counts[AttendanceStatus.HALF_DAY], "attendance_percentage": pct,
            "attendance_status": "NO RECORDS" if not rows else ("LOW" if pct < 75 else "SATISFACTORY")}
