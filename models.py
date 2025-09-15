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
