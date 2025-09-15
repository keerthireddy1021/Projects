from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
import datetime

app = Flask(__name__)
app.secret_key = "college123"

# Database config
app.config['SQLALCHEMY_DATABASE_URI'] = "mysql+mysqlconnector://root:Keerthi123@localhost:3306/management"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

# ---------- MODELS ----------
class Student(db.Model):
    __tablename__ = 'students'
    __table_args__ = {'schema': 'management'}

    student_id = db.Column(db.Integer, primary_key=True)
    roll_number = db.Column(db.String(50), unique=True)
    student_name = db.Column(db.String(100), nullable=False)
    student_email = db.Column(db.String(100), unique=True, nullable=False)
    student_phone = db.Column(db.String(15))
    student_dob = db.Column(db.Date)
    student_gender = db.Column(db.Enum('Male','Female','Other'))
    student_address = db.Column(db.Text)
    course_id = db.Column(db.Integer, db.ForeignKey('management.courses.course_id'))
    user = db.relationship("MasterUser", backref="student", uselist=False)


class Faculty(db.Model):
    __tablename__ = 'faculty'
    __table_args__ = {'schema': 'management'}

    faculty_id = db.Column(db.Integer, primary_key=True)
    faculty_code = db.Column(db.String(50), unique=True)
    faculty_name = db.Column(db.String(100), nullable=False)
    faculty_email = db.Column(db.String(100), unique=True, nullable=False)
    faculty_phone = db.Column(db.String(15))
    faculty_department = db.Column(db.String(100))
    faculty_specialization = db.Column(db.String(100))
    course_id = db.Column(db.Integer, db.ForeignKey('management.courses.course_id'))
    designation = db.Column(db.String(100))
    date_of_joining = db.Column(db.Date)
    status = db.Column(db.Enum('Active','Resigned','On Leave'), default='Active')


class MasterUser(db.Model):
    __tablename__ = 'master_users'
    __table_args__ = {'schema': 'management'}

    user_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('management.students.student_id'))
    faculty_id = db.Column(db.Integer, db.ForeignKey('management.faculty.faculty_id'))
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum('Student','Faculty','Admin'), default='Student')
    status = db.Column(db.Enum('Active','Blocked'), default='Active')


class Course(db.Model):
    __tablename__ = "courses"
    __table_args__ = {'schema': 'management'}

    course_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    course_code = db.Column(db.String(20), nullable=False, unique=True)
    course_name = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(50), nullable=False)
    duration_years = db.Column(db.Integer, nullable=False)
    semester_count = db.Column(db.Integer, nullable=False)
    course_description = db.Column(db.Text, nullable=True)
    fees = db.Column(db.Float, nullable=False)
    students = db.relationship("Student", backref="course", lazy=True)


class Enrollment(db.Model):
    __tablename__ = "enrollments"
    __table_args__ = {'schema': 'management'}

    enrollment_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id = db.Column(db.Integer, db.ForeignKey("management.students.student_id"))
    subject_id = db.Column(db.Integer, db.ForeignKey("management.subjects.subject_id"))
    enrollment_date = db.Column(db.Date, default=db.func.current_date())
    semester = db.Column(db.Integer)
    academic_year = db.Column(db.String(20))
    status = db.Column(db.Enum('Enrolled', 'Completed', 'Dropped'), default='Enrolled')

    # Relationships
    subject = db.relationship("Subject", backref="enrollments")
    student = db.relationship("Student", backref="enrollments")


class Subject(db.Model):
    __tablename__ = 'subjects'
    __table_args__ = {'schema': 'management'}

    subject_id = db.Column(db.Integer, primary_key=True)
    subject_code = db.Column(db.String(50), unique=True)
    subject_name = db.Column(db.String(100), nullable=False)
    credits = db.Column(db.Integer)
    semester = db.Column(db.Integer)
    course_id = db.Column(db.Integer, db.ForeignKey('management.courses.course_id'))

    course = db.relationship("Course", backref="subjects")


class Mark(db.Model):
    __tablename__ = 'marks'
    __table_args__ = {'schema': 'management'}

    mark_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('management.students.student_id'))
    subject_id = db.Column(db.Integer, db.ForeignKey('management.subjects.subject_id'))
    marks_obtained = db.Column(db.Integer)
    exam_date = db.Column(db.Date)
    exam_type = db.Column(db.Enum('Midterm','Final','Assignment','Practical'))
    max_marks = db.Column(db.Integer)
    grade = db.Column(db.String(2))


class Fee(db.Model):
    __tablename__ = "fees"
    __table_args__ = {'schema': 'management'}

    fee_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id = db.Column(db.Integer, db.ForeignKey("management.students.student_id"))
    amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.Enum("Paid", "Pending", "Overdue"), default="Pending")
    due_date = db.Column(db.Date)


# ---------- ROUTES ----------
@app.route('/')
def home():
    #return "Home is working! Go to /student_dashboard"

    return render_template("index.html")


# ================================
# Student Registration
# ================================
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        roll_number = request.form["roll_number"]
        student_name = request.form["student_name"]
        student_email = request.form["student_email"]
        student_phone = request.form.get("student_phone")
        student_dob = request.form.get("student_dob")
        student_gender = request.form.get("student_gender")
        student_address = request.form.get("student_address")
        course_id = request.form["course_id"]
        password = request.form["password"]

        hashed_pw = bcrypt.generate_password_hash(password).decode("utf-8")

        # 1️⃣ Create new student
        new_student = Student(
            roll_number=roll_number,
            student_name=student_name,
            student_email=student_email,
            student_phone=student_phone,
            student_dob=student_dob if student_dob else None,
            student_gender=student_gender,
            student_address=student_address,
            course_id=course_id
        )
        db.session.add(new_student)
        db.session.commit()
        #welcome
        # 2️⃣ Create login in master_users
        master_user = MasterUser(
            student_id=new_student.student_id,
            username=roll_number,
            password=hashed_pw,
            role="Student",
            status="Active"
        )
        db.session.add(master_user)
        db.session.commit()

        # 3️⃣ Auto-enroll into all subjects of chosen course
        subjects = Subject.query.filter_by(course_id=course_id).all()
        if subjects:   # only if course has subjects
            for subj in subjects:
                enrollment = Enrollment(
                    student_id=new_student.student_id,
                    subject_id=subj.subject_id,
                    semester=subj.semester,
                    academic_year=str(datetime.datetime.now().year),
                    status="Enrolled"
                )
                db.session.add(enrollment)
            db.session.commit()

        flash("Registration successful! Please login.")
        return redirect(url_for("login"))

    # If GET request → show register form
    courses = Course.query.with_entities(Course.course_id, Course.course_code, Course.course_name).all()
    return render_template("register.html", courses=courses)





# ================================
# Login
# ================================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password_entered = request.form['password']

        user = MasterUser.query.filter_by(username=username).first()

        if user and bcrypt.check_password_hash(user.password, password_entered):
            session['user_id'] = user.user_id
            session['username'] = user.username
            session['role'] = user.role

            if user.role == 'Student':
                student = Student.query.get(user.student_id)
                if student:
                    session['student_id'] = student.student_id
                return redirect(url_for('student_dashboard'))

            elif user.role == 'Faculty':
                return redirect(url_for('faculty_dashboard'))

            elif user.role == 'Admin':
                return redirect(url_for('admin_dashboard'))
        else:
            flash("Invalid username or password", "danger")

    return render_template("login.html")

@app.route("/student/<int:student_id>/subjects")
def student_subjects(student_id):
    student = Student.query.get_or_404(student_id)

    # Fetch all subjects the student is enrolled in
    enrollments = (
        db.session.query(Subject.subject_name, Course.course_name)
        .join(Course, Subject.course_id == Course.course_id)
        .join(Enrollment, Enrollment.subject_id == Subject.subject_id)
        .filter(Enrollment.student_id == student_id)
        .all()
    )

    return render_template("courses_subjects.html",
                           student=student,
                           enrollments=enrollments)


# ================================
# Student Dashboard + Links
# ================================
@app.route("/student_dashboard")
def student_dashboard():
    if "user_id" not in session or session.get("role") != "Student":
        flash("Please login as a student first")
        return redirect(url_for("login"))

    student_id = session.get("student_id")
    student = Student.query.get(student_id)

    if not student:
        flash("Student record not found")
        return redirect(url_for("login"))

    return render_template("student_dashboard.html", student=student)



@app.route('/view_profile')
def view_profile():
    if 'student_id' not in session:
        return redirect(url_for('login'))
    student = Student.query.get(session["student_id"])
    return render_template("view_profile.html", student=student)


@app.route("/courses_subjects")
def courses_subjects():
    if "student_id" not in session:
        flash("Please login first", "danger")
        return redirect(url_for("login"))

    student_id = session["student_id"]

    # Fetch student object
    student = Student.query.filter_by(student_id=student_id).first()

    # Fetch enrollments of that student
    enrollments = db.session.query(
        Subject.subject_name, Course.course_name
    ).join(Course, Subject.course_id == Course.course_id) \
     .join(Enrollment, Enrollment.subject_id == Subject.subject_id) \
     .filter(Enrollment.student_id == student_id).all()

    return render_template("courses_subjects.html", student=student, enrollments=enrollments)




@app.route('/view_marks')
def view_marks():
    if 'student_id' not in session:
        return redirect(url_for('login'))

    student_id = session["student_id"]

    # Join marks with subjects to get subject_name
    marks = (
        db.session.query(Mark, Subject.subject_name)
        .join(Subject, Mark.subject_id == Subject.subject_id)
        .filter(Mark.student_id == student_id)
        .all()
    )

    return render_template("view_marks.html", marks=marks)



@app.route("/fee_details/<int:student_id>")
def fee_details(student_id):
    student = Student.query.get(student_id)
    fees = Fee.query.filter_by(student_id=student_id).all()
    return render_template("fee_details.html", student=student, fees=fees)



@app.route('/faculty_info')
def faculty_info():
    if 'student_id' not in session:
        return redirect(url_for('login'))
    faculty = Faculty.query.all()
    return render_template("faculty_info.html", faculty=faculty)


# ================================
# Faculty Dashboard
# ================================
@app.route("/faculty_dashboard")
def faculty_dashboard():
    if "role" not in session or session["role"] != "Faculty":
        return redirect(url_for("login"))
    faculty = Faculty.query.get(session["user_id"])
    return render_template("faculty_dashboard.html", faculty=faculty)


# ================================
# Admin Dashboard
# ================================
@app.route("/admin_dashboard")
def admin_dashboard():
    if "role" not in session or session["role"] != "Admin":
        return redirect(url_for("login"))
    return render_template("admin_dashboard.html")


# ================================
# Logout
# ================================
@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for('home'))


if __name__ == '__main__':
    app.run(debug=True)