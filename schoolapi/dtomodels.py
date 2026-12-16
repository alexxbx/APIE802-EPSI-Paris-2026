from dataclasses import dataclass, field


# DTO
# Include resources to transfer to client
@dataclass
class DTODaySchedule:
    day: str
    arrival: str
    departure: str

@dataclass
class DTOStudent:
    student_id: int
    lastname: str
    firstname: str
    school_id: int
    schedule: list[DTODaySchedule] = field(default_factory=list)

@dataclass
class DTOSchool:
    school_id: int
    name: str

@dataclass
class DTOPresence:
    school_id: int
    date: str
    day: str
    count: int
    students: list[DTOStudent] = field(default_factory=list)
