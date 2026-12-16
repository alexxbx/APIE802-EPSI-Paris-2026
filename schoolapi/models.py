# Entity business model
# Used to save application state
from datetime import datetime, time


# horaire d'un étudiant pour un jour de la semaine
class DaySchedule:

    def __init__(self, day, arrival, departure):
        self.__day = day                # 0 = lundi ... 6 = dimanche
        self.__arrival = arrival        # "HH:MM"
        self.__departure = departure    # "HH:MM"

    @property
    def day(self):
        return self.__day

    @property
    def arrival(self):
        return self.__arrival

    @property
    def departure(self):
        return self.__departure

    @staticmethod
    def to_time(value) -> time:
        return datetime.strptime(value, "%H:%M").time()

    def contains(self, moment: time) -> bool:
        # déjà arrivé et pas encore parti
        return self.to_time(self.__arrival) <= moment < self.to_time(self.__departure)


# un étudiant avec son emploi du temps (le même toutes les semaines)
class Student:

    def __init__(self, id, lastname, firstname, school_id):
        self.__id = id
        self.__lastname = lastname
        self.__firstname = firstname
        self.__school_id = school_id
        self.__schedule = []

    @property
    def id(self):
        return self.__id

    @property
    def lastname(self):
        return self.__lastname

    @property
    def firstname(self):
        return self.__firstname

    @property
    def school_id(self):
        return self.__school_id

    @property
    def schedule(self):
        return self.__schedule

    def add_day(self, day_schedule: DaySchedule):
        self.__schedule.append(day_schedule)

    def is_at_school(self, moment: datetime) -> bool:
        for day_schedule in self.__schedule:
            if day_schedule.day == moment.weekday():
                return day_schedule.contains(moment.time())
        # pas d'horaire ce jour là => pas à l'école
        return False


# une école et ses étudiants
class School:

    def __init__(self, id, name):
        self.__id = id
        self.__name = name
        self.__students = []

    @property
    def id(self):
        return self.__id

    @property
    def name(self):
        return self.__name

    @property
    def students(self):
        return self.__students

    def add_student(self, student: Student):
        self.__students.append(student)

    def students_in(self, moment: datetime) -> list:
        return [student for student in self.__students if student.is_at_school(moment)]

    def students_out(self, moment: datetime) -> list:
        return [student for student in self.__students if not student.is_at_school(moment)]
