from datetime import datetime

from .dtomodels import DTODaySchedule, DTOPresence, DTOSchool, DTOStudent
from .models import DaySchedule, School, Student
from .repos import ReposSchool, ReposStudent

DAYS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]


class ServiceSchool:

    @classmethod
    def __student_to_dto(cls, student: Student) -> DTOStudent:
        dto_student = DTOStudent(student.id, student.lastname, student.firstname, student.school_id)
        for day_schedule in student.schedule:
            dto_student.schedule.append(
                DTODaySchedule(DAYS[day_schedule.day], day_schedule.arrival, day_schedule.departure))
        return dto_student

    @classmethod
    def __check_schedule(cls, schedule) -> list[DaySchedule]:
        """Transforme la liste reçue (7 jours) en objets DaySchedule.
        Lève une ValueError si la liste n'est pas correcte."""
        if not isinstance(schedule, list) or len(schedule) != 7:
            raise ValueError("schedule doit être une liste de 7 jours (du lundi au dimanche)")

        result = []
        for day, item in enumerate(schedule):
            # null = l'étudiant ne vient pas ce jour là
            if item is None:
                continue
            if not isinstance(item, dict) or "arrival" not in item or "departure" not in item:
                raise ValueError(f"{DAYS[day]} : 'arrival' et 'departure' sont obligatoires")
            try:
                arrival = DaySchedule.to_time(item["arrival"])
                departure = DaySchedule.to_time(item["departure"])
            except (ValueError, TypeError):
                raise ValueError(f"{DAYS[day]} : format d'heure invalide (attendu HH:MM)")
            if arrival >= departure:
                raise ValueError(f"{DAYS[day]} : l'arrivée doit être avant le départ")
            result.append(DaySchedule(day, item["arrival"], item["departure"]))
        return result

    @classmethod
    def create_school(cls, name) -> DTOSchool:
        school_id = ReposSchool.create_school(name)
        school = School(id=school_id, name=name)
        return DTOSchool(school.id, school.name)

    @classmethod
    def create_student(cls, school_id, lastname, firstname, schedule) -> DTOStudent | None:
        school = ReposSchool.get_by_id(school_id)
        if school is None:
            return None
        days = cls.__check_schedule(schedule)
        student_id = ReposStudent.create_student(lastname, firstname, school_id, days)
        student = Student(student_id, lastname, firstname, school_id)
        for day_schedule in days:
            student.add_day(day_schedule)
        school.add_student(student)
        return cls.__student_to_dto(student)

    @classmethod
    def get_presence(cls, school_id, moment: datetime, at_school: bool) -> DTOPresence | None:
        school = ReposSchool.get_by_id(school_id)
        if school is None:
            return None
        if at_school:
            students = school.students_in(moment)
        else:
            students = school.students_out(moment)
        presence = DTOPresence(school.id, moment.strftime("%Y-%m-%d %H:%M"), DAYS[moment.weekday()], len(students))
        for student in students:
            presence.students.append(cls.__student_to_dto(student))
        return presence
