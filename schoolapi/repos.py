from .db import get_db
from .models import DaySchedule, School, Student


class ReposSchool:

    @classmethod
    def create_school(cls, name) -> int:
        db = get_db()
        cursor = db.cursor()
        result = cursor.execute('INSERT INTO schools (name) VALUES (?) RETURNING school_id', (name,))
        raw_id = result.fetchone()
        db.commit()
        return raw_id[0]

    @classmethod
    def get_by_id(cls, school_id) -> School | None:
        db = get_db()
        cursor = db.cursor()
        raw = cursor.execute('SELECT school_id, name FROM schools WHERE school_id = ?', (school_id,)).fetchone()
        if raw is None:
            return None
        school = School(raw[0], raw[1])

        # on charge aussi les étudiants et leurs horaires
        raw_students = cursor.execute(
            'SELECT student_id, lastname, firstname, school_id FROM students WHERE school_id = ?',
            (school_id,)).fetchall()
        for raw_student in raw_students:
            student = Student(raw_student[0], raw_student[1], raw_student[2], raw_student[3])
            raw_days = cursor.execute(
                'SELECT day, arrival, departure FROM schedules WHERE student_id = ? ORDER BY day',
                (student.id,)).fetchall()
            for raw_day in raw_days:
                student.add_day(DaySchedule(raw_day[0], raw_day[1], raw_day[2]))
            school.add_student(student)
        return school


class ReposStudent:

    @classmethod
    def create_student(cls, lastname, firstname, school_id, schedule: list[DaySchedule]) -> int:
        db = get_db()
        cursor = db.cursor()
        result = cursor.execute(
            'INSERT INTO students (lastname, firstname, school_id) VALUES (?,?,?) RETURNING student_id',
            (lastname, firstname, school_id))
        student_id = result.fetchone()[0]
        for day_schedule in schedule:
            cursor.execute(
                'INSERT INTO schedules (student_id, day, arrival, departure) VALUES (?,?,?,?)',
                (student_id, day_schedule.day, day_schedule.arrival, day_schedule.departure))
        db.commit()
        return student_id
