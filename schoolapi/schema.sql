CREATE TABLE IF NOT EXISTS schools (school_id integer primary key autoincrement, name text not null);

CREATE TABLE IF NOT EXISTS students (student_id integer primary key autoincrement, lastname text not null, firstname text not null, school_id int not null references schools(school_id));

-- day : 0 = lundi ... 6 = dimanche (comme datetime.weekday())
-- pas de ligne pour un jour où l'étudiant ne vient pas
CREATE TABLE IF NOT EXISTS schedules (schedule_id integer primary key autoincrement, student_id int not null references students(student_id), day int not null, arrival text not null, departure text not null);
