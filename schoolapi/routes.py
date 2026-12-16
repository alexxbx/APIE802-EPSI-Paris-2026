from dataclasses import asdict
from datetime import datetime

from flask import Blueprint, abort, request

from .dtomodels import DTOSchool, DTOStudent
from .service import ServiceSchool

school = Blueprint('school', __name__, url_prefix='/school')


def get_now() -> datetime:
    # dans une fonction à part pour pouvoir la remplacer dans les tests (monkeypatch)
    return datetime.now()


def build_school_json(dto_school: DTOSchool):
    school_json = asdict(dto_school)
    school_id = dto_school.school_id
    school_json["resources"] = [
        {
            "uri": "student",
            "url": f"/school/{school_id}/student",
            "method": "POST"
        },
        {
            "uri": "in",
            "url": f"/school/{school_id}/in",
            "method": "GET"
        },
        {
            "uri": "out",
            "url": f"/school/{school_id}/out",
            "method": "GET"
        }
    ]
    return school_json


def build_student_json(dto_student: DTOStudent):
    student_json = asdict(dto_student)
    school_id = dto_student.school_id
    student_json["resources"] = [
        {
            "uri": "in",
            "url": f"/school/{school_id}/in",
            "method": "GET"
        }
    ]
    return student_json


def get_json_body():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        abort(400, "corps JSON manquant")
    return body


def get_text_field(body, name):
    value = body.get(name)
    if not isinstance(value, str) or value.strip() == "":
        abort(400, f"le champ '{name}' est obligatoire")
    return value.strip()


@school.post('')
def create_school():
    body = get_json_body()
    name = get_text_field(body, "name")
    dto_school = ServiceSchool.create_school(name)
    return build_school_json(dto_school), 201


@school.post('/<int:school_id>/student')
def create_student(school_id):
    body = get_json_body()
    lastname = get_text_field(body, "lastname")
    firstname = get_text_field(body, "firstname")
    try:
        dto_student = ServiceSchool.create_student(school_id, lastname, firstname, body.get("schedule"))
    except ValueError as error:
        abort(400, str(error))
    if dto_student is None:
        abort(404)
    return build_student_json(dto_student), 201


def presence_response(school_id, at_school):
    # heure de réception de la demande
    moment = get_now()
    dto_presence = ServiceSchool.get_presence(school_id, moment, at_school)
    if dto_presence is None:
        abort(404)
    return asdict(dto_presence)


@school.get('/<int:school_id>/in')
def students_in(school_id):
    return presence_response(school_id, True)


@school.get('/<int:school_id>/out')
def students_out(school_id):
    return presence_response(school_id, False)


@school.errorhandler(400)
def bad_request(error):
    return {"error": error.description}, 400


@school.errorhandler(404)
def resource_not_found(error):
    return {"error": "resource not found"}, 404
