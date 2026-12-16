from datetime import date, timedelta
def test_students_soft_delete_unique_and_update(setup_class):
    c,_,_,student=setup_class;s=student().json();assert s["id"]
    assert student().status_code==409;assert student("S2","s1@example.com").status_code==409
    assert c.put(f"/api/v1/students/{s['id']}",json={"first_name":"Rhea"}).json()["first_name"]=="Rhea"
    assert c.delete(f"/api/v1/students/{s['id']}").json()["is_active"] is False
def test_teachers_classes(setup_class):
    c,t,cl,_=setup_class
    assert c.get(f"/api/v1/teachers/{t['id']}").status_code==200
    assert c.post("/api/v1/classes",json={"class_name":"Class 10","section":"A","academic_year":"2026-2027","teacher_id":t["id"]}).status_code==409
    assert c.post("/api/v1/classes",json={"class_name":"X","section":"A","academic_year":"2026-2027","teacher_id":999}).status_code==422
    assert c.get(f"/api/v1/classes/{cl['id']}").json()["students"]==[]
def test_attendance_batch_rules_filters_and_report(setup_class):
    c,t,cl,student=setup_class;s1=student().json();s2=student("S2","s2@example.com").json();day=(date.today()-timedelta(days=1)).isoformat()
    payload={"class_id":cl["id"],"attendance_date":day,"marked_by":t["id"],"records":[{"student_id":s1["id"],"status":"PRESENT"},{"student_id":s2["id"],"status":"HALF_DAY"}]}
    assert c.post("/api/v1/attendance/mark",json=payload).json()["recorded_count"]==2
    assert c.post("/api/v1/attendance/mark",json=payload).status_code==409
    duplicate={**payload,"attendance_date":(date.today()-timedelta(days=2)).isoformat(),"records":[payload["records"][0]]*2}
    assert c.post("/api/v1/attendance/mark",json=duplicate).status_code==422
    assert c.post("/api/v1/attendance/mark",json={**payload,"attendance_date":(date.today()+timedelta(days=1)).isoformat()}).status_code==422
    assert c.get(f"/api/v1/reports/student/{s1['id']}").json()["attendance_percentage"]==100
    assert c.get("/api/v1/reports/low-attendance?threshold=75").status_code==200
    assert c.get(f"/api/v1/attendance?attendance_date={day}&status=PRESENT").json()[0]["student_id"]==s1["id"]
    assert c.get(f"/api/v1/reports/student/{s2['id']}").json()["attendance_percentage"]==50
def test_batch_rollback_and_zero_records(setup_class):
    c,t,cl,student=setup_class;s=student().json()
    payload={"class_id":cl["id"],"attendance_date":(date.today()-timedelta(days=1)).isoformat(),"marked_by":t["id"],"records":[{"student_id":s["id"],"status":"PRESENT"},{"student_id":999,"status":"ABSENT"}]}
    assert c.post("/api/v1/attendance/mark",json=payload).status_code==422
    assert c.get(f"/api/v1/attendance?student_id={s['id']}").json()==[]
    assert c.get(f"/api/v1/reports/student/{s['id']}").json()["total_attendance_days"]==0
def test_attendance_inactive_cross_class_update_and_reports(setup_class):
    c,t,cl,student=setup_class;s=student().json()
    t2=c.post("/api/v1/teachers",json={"teacher_code":"T2","first_name":"Mira","last_name":"Sen","email":"mira@example.com"}).json()
    other=c.post("/api/v1/classes",json={"class_name":"Class 10","section":"B","academic_year":"2026-2027","teacher_id":t2["id"]}).json()
    wrong=student("S2","wrong@example.com",other["id"],"B").json()
    target=(date.today()-timedelta(days=3)).isoformat()
    payload={"class_id":cl["id"],"attendance_date":target,"marked_by":t["id"],"records":[{"student_id":wrong["id"],"status":"PRESENT"}]}
    assert c.post("/api/v1/attendance/mark",json=payload).status_code==422
    c.delete(f"/api/v1/students/{s['id']}")
    payload["records"]=[{"student_id":s["id"],"status":"PRESENT"}]
    assert c.post("/api/v1/attendance/mark",json=payload).status_code==422
    c.put(f"/api/v1/students/{s['id']}",json={"is_active":True})
    payload["attendance_date"]=(date.today()-timedelta(days=2)).isoformat()
    record=c.post("/api/v1/attendance/mark",json=payload).json()["records"][0]
    assert c.put(f"/api/v1/attendance/{record['id']}",json={"status":"LATE"}).json()["status"]=="LATE"
    class_report=c.get(f"/api/v1/reports/class/{cl['id']}?start_date={payload['attendance_date']}&end_date={payload['attendance_date']}").json()
    assert class_report["present_count"]==0 and class_report["late_count"]==1
    assert class_report["total_students"]==1
    daily=c.get(f"/api/v1/reports/daily?attendance_date={payload['attendance_date']}").json()
    assert daily["late_count"]==1
    assert c.get(f"/api/v1/reports/low-attendance?threshold=101&start_date={payload['attendance_date']}&end_date={payload['attendance_date']}").status_code==422
    lows=c.get(f"/api/v1/reports/low-attendance?threshold=100&start_date={payload['attendance_date']}&end_date={payload['attendance_date']}").json()
    assert any(row["student"]["id"]==wrong["id"] and row["attendance_percentage"]==0 for row in lows)
