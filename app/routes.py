from datetime import datetime
from io import BytesIO
from flask import render_template, redirect, url_for, flash, request, send_file
from flask_login import login_user, logout_user, login_required, current_user
from openpyxl import Workbook

from . import db
from .models import User, Student, Course, TeacherCourse, Enrollment, Attendance
from .forms import LoginForm, TeacherForm, StudentForm, CourseForm
from .utils import role_required

from flask import current_app as app


@app.route('/')
@login_required
def index():
    if current_user.role == 'admin':
        counts = {
            'teachers': User.query.filter_by(role='teacher').count(),
            'students': Student.query.count(),
            'courses': Course.query.count(),
        }
        return render_template('admin/dashboard.html', counts=counts)
    else:
        # Teacher
        my_courses = db.session.query(Course).join(TeacherCourse, TeacherCourse.course_id == Course.id)            .filter(
            TeacherCourse.teacher_id == current_user.id).all()
        return render_template('teacher/dashboard.html', courses=my_courses)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(
            email=form.email.data.lower().strip()).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash('Welcome back!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid email or password', 'danger')
    return render_template('login.html', form=form)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out.', 'info')
    return redirect(url_for('login'))


# ---------------- Admin: Manage Teachers ----------------
@app.route('/admin/teachers')
@login_required
@role_required('admin')
def admin_teachers():
    teachers = User.query.filter_by(role='teacher').all()
    return render_template('admin/teachers.html', teachers=teachers)


@app.route('/admin/teachers/new', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def admin_teachers_new():
    form = TeacherForm()
    if form.validate_on_submit():
        t = User(email=form.email.data.lower().strip(),
                 name=form.name.data.strip(), role='teacher')
        if form.password.data:
            t.set_password(form.password.data)
        else:
            t.set_password('ChangeMe123!')
        db.session.add(t)
        db.session.commit()
        flash('Teacher created.', 'success')
        return redirect(url_for('admin_teachers'))
    return render_template('admin/teacher_form.html', form=form, title='New Teacher')


@app.route('/admin/teachers/<int:tid>/edit', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def admin_teachers_edit(tid):
    t = User.query.get_or_404(tid)
    if t.role != 'teacher':
        flash('Not a teacher.', 'warning')
        return redirect(url_for('admin_teachers'))
    form = TeacherForm(obj=t)
    if form.validate_on_submit():
        t.name = form.name.data.strip()
        t.email = form.email.data.lower().strip()
        if form.password.data:
            t.set_password(form.password.data)
        db.session.commit()
        flash('Teacher updated.', 'success')
        return redirect(url_for('admin_teachers'))
    return render_template('admin/teacher_form.html', form=form, title='Edit Teacher')


@app.route('/admin/teachers/<int:tid>/delete', methods=['POST'])
@login_required
@role_required('admin')
def admin_teachers_delete(tid):
    t = User.query.get_or_404(tid)
    if t.role != 'teacher':
        flash('Not a teacher.', 'warning')
    else:
        db.session.delete(t)
        db.session.commit()
        flash('Teacher deleted.', 'info')
    return redirect(url_for('admin_teachers'))


# ---------------- Admin: Manage Students ----------------
@app.route('/admin/students')
@login_required
@role_required('admin')
def admin_students():
    students = Student.query.all()
    return render_template('admin/students.html', students=students)


@app.route('/admin/students/new', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def admin_students_new():
    form = StudentForm()
    if form.validate_on_submit():
        s = Student(name=form.name.data.strip(),
                    class_name=form.class_name.data.strip())
        db.session.add(s)
        db.session.commit()
        flash('Student created.', 'success')
        return redirect(url_for('admin_students'))
    return render_template('admin/student_form.html', form=form, title='New Student')


@app.route('/admin/students/<int:sid>/edit', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def admin_students_edit(sid):
    s = Student.query.get_or_404(sid)
    form = StudentForm(obj=s)
    if form.validate_on_submit():
        s.name = form.name.data.strip()
        s.class_name = form.class_name.data.strip()
        db.session.commit()
        flash('Student updated.', 'success')
        return redirect(url_for('admin_students'))
    return render_template('admin/student_form.html', form=form, title='Edit Student')


@app.route('/admin/students/<int:sid>/delete', methods=['POST'])
@login_required
@role_required('admin')
def admin_students_delete(sid):
    s = Student.query.get_or_404(sid)
    db.session.delete(s)
    db.session.commit()
    flash('Student deleted.', 'info')
    return redirect(url_for('admin_students'))


# ---------------- Admin: Manage Courses ----------------
@app.route('/admin/courses')
@login_required
@role_required('admin')
def admin_courses():
    courses = Course.query.all()
    return render_template('admin/courses.html', courses=courses)


@app.route('/admin/courses/new', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def admin_courses_new():
    form = CourseForm()
    if form.validate_on_submit():
        c = Course(name=form.name.data.strip())
        db.session.add(c)
        db.session.commit()
        flash('Course created.', 'success')
        return redirect(url_for('admin_courses'))
    return render_template('admin/course_form.html', form=form, title='New Course')


@app.route('/admin/courses/<int:cid>/delete', methods=['POST'])
@login_required
@role_required('admin')
def admin_courses_delete(cid):
    c = Course.query.get_or_404(cid)
    db.session.delete(c)
    db.session.commit()
    flash('Course deleted.', 'info')
    return redirect(url_for('admin_courses'))


# ---------------- Admin: Assignments & Enrollments ----------------
@app.route('/admin/assign', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def admin_assign():
    teachers = User.query.filter_by(role='teacher').all()
    courses = Course.query.all()
    students = Student.query.all()

    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'assign_teacher_course':
            teacher_id = int(request.form.get('teacher_id'))
            course_id = int(request.form.get('course_id'))
            exists = TeacherCourse.query.filter_by(
                teacher_id=teacher_id, course_id=course_id).first()
            if not exists:
                db.session.add(TeacherCourse(
                    teacher_id=teacher_id, course_id=course_id))
                db.session.commit()
                flash('Teacher assigned to course.', 'success')
        elif action == 'enroll_student_course':
            student_id = int(request.form.get('student_id'))
            course_id = int(request.form.get('course_id'))
            exists = Enrollment.query.filter_by(
                student_id=student_id, course_id=course_id).first()
            if not exists:
                db.session.add(Enrollment(
                    student_id=student_id, course_id=course_id))
                db.session.commit()
                flash('Student enrolled in course.', 'success')
        return redirect(url_for('admin_assign'))

    # Show current mappings
    mappings = db.session.query(TeacherCourse, User, Course)        .join(
        User, User.id == TeacherCourse.teacher_id)        .join(Course, Course.id == TeacherCourse.course_id).all()

    enrollments = db.session.query(Enrollment, Student, Course)        .join(
        Student, Student.id == Enrollment.student_id)        .join(Course, Course.id == Enrollment.course_id).all()

    return render_template('admin/assign.html', teachers=teachers, courses=courses, students=students,
                           mappings=mappings, enrollments=enrollments)


# ---------------- Teacher: Take Attendance ----------------
@app.route('/teacher/take', methods=['GET', 'POST'])
@login_required
@role_required('teacher')
def teacher_take():
    # Get teacher's courses
    my_courses = db.session.query(Course).join(TeacherCourse, TeacherCourse.course_id == Course.id)        .filter(
        TeacherCourse.teacher_id == current_user.id).all()

    selected_course_id = request.args.get(
        'course_id', type=int) or request.form.get('course_id', type=int)
    semester = request.args.get(
        'semester') or request.form.get('semester') or 'First'

    students = []
    if selected_course_id:
        students = db.session.query(Student).join(Enrollment, Enrollment.student_id == Student.id)            .filter(
            Enrollment.course_id == selected_course_id).order_by(Student.name).all()

    if request.method == 'POST' and selected_course_id:
        for s in students:
            status = request.form.get(f'status_{s.id}', 'Absent')
            att = Attendance(student_id=s.id, course_id=selected_course_id, teacher_id=current_user.id,
                             status=status, semester=semester, timestamp=datetime.utcnow())
            db.session.add(att)
        db.session.commit()
        flash('Attendance saved.', 'success')
        return redirect(url_for('teacher_take', course_id=selected_course_id, semester=semester))

    return render_template('teacher/take.html', courses=my_courses, selected_course_id=selected_course_id,
                           students=students, semester=semester)


# ---------------- Teacher: View Attendance ----------------
@app.route('/teacher/view')
@login_required
@role_required('teacher')
def teacher_view():
    my_courses = db.session.query(Course).join(TeacherCourse, TeacherCourse.course_id == Course.id)        .filter(
        TeacherCourse.teacher_id == current_user.id).all()

    course_id = request.args.get('course_id', type=int)
    semester = request.args.get('semester', 'First')
    records = []
    if course_id:
        q = db.session.query(Attendance, Student, Course)            .join(Student, Student.id == Attendance.student_id)            .join(Course, Course.id == Attendance.course_id)            .filter(Attendance.teacher_id == current_user.id, Attendance.course_id == course_id,
                                                                                                                                                                                                        Attendance.semester == semester)            .order_by(Attendance.timestamp.desc())
        records = q.all()

    return render_template('teacher/view.html', courses=my_courses, course_id=course_id,
                           semester=semester, records=records)


# ---------------- Teacher: Export Attendance to Excel ----------------
@app.route('/teacher/export')
@login_required
@role_required('teacher')
def teacher_export():
    course_id = request.args.get('course_id', type=int)
    if not course_id:
        flash('Select a course to export.', 'warning')
        return redirect(url_for('teacher_view'))
    # Fetch both semesters
    semesters = ['First', 'Second']
    wb = Workbook()
    for i, sem in enumerate(semesters):
        ws = wb.active if i == 0 else wb.create_sheet(title=f"{sem} Semester")
        if i == 0:
            ws.title = f"{sem} Semester"
        ws.append(['Student Name', 'Class', 'Course', 'Status', 'Date', 'Time'])
        q = db.session.query(Attendance, Student, Course)            .join(Student, Student.id == Attendance.student_id)            .join(Course, Course.id == Attendance.course_id)            .filter(Attendance.teacher_id == current_user.id,
                                                                                                                                                                                                        Attendance.course_id == course_id,
                                                                                                                                                                                                        Attendance.semester == sem)            .order_by(Attendance.timestamp.asc())
        for att, student, course in q.all():
            dt = att.timestamp
            ws.append([student.name, student.class_name or '', course.name, att.status,
                       dt.strftime('%Y-%m-%d'), dt.strftime('%H:%M:%S')])

    bio = BytesIO()
    wb.save(bio)
    bio.seek(0)
    course = Course.query.get(course_id)
    filename = f"attendance_{course.name.replace(' ', '_').lower()}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.xlsx"
    return send_file(bio, as_attachment=True, download_name=filename,
                     mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
