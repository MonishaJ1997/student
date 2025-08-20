from flask import Flask, request, jsonify
from flask_restful import Api, Resource

app = Flask(__name__)
api = Api(app)

# In-memory database (for testing purpose)
students = {}
student_id_counter = 1

VALID_GRADES = {"A", "B", "C", "D"}

# Add some default student data
def add_default_students():
    global student_id_counter
    default_students = [
        {"name": "Alice", "roll": "101", "grade": "A"},
        {"name": "Bob", "roll": "102", "grade": "B"},
        {"name": "Charlie", "roll": "103", "grade": "C"},
    ]
    for s in default_students:
        students[student_id_counter] = {"id": student_id_counter, **s}
        student_id_counter += 1

add_default_students()


def validate_grade(grade):
    return grade in VALID_GRADES


# Default route
@app.route("/")
def index():
    return {
        "message": "Welcome to the Student API",
        "info": "Use /students to GET all students, POST a new student, or manage students by ID",
        "example_endpoints": {
            "list_students": "/students",
            "get_student_by_id": "/students/1",
            "update_student": "/students/1 (PUT)",
            "delete_student": "/students/1 (DELETE)"
        },
        "default_students": students
    }


class StudentList(Resource):
    def get(self):
        """Get all students"""
        return jsonify({"status": "success", "students": students})

    def post(self):
        """Create a new student"""
        global student_id_counter
        data = request.get_json()

        name = data.get("name")
        roll = data.get("roll")
        grade = data.get("grade")

        if not name or not roll or not grade:
            return {"status": "error", "message": "All fields (name, roll, grade) are required"}, 400

        if not validate_grade(grade):
            return {"status": "error", "message": "Grade must be A, B, C, or D"}, 400

        students[student_id_counter] = {
            "id": student_id_counter,
            "name": name,
            "roll": roll,
            "grade": grade
        }
        student_id_counter += 1

        return {"status": "success", "student": students[student_id_counter - 1]}, 201


class Student(Resource):
    def put(self, student_id):
        """Update student details"""
        if student_id not in students:
            return {"status": "error", "message": "Student not found"}, 404

        data = request.get_json()
        name = data.get("name", students[student_id]["name"])
        roll = data.get("roll", students[student_id]["roll"])
        grade = data.get("grade", students[student_id]["grade"])

        if grade and not validate_grade(grade):
            return {"status": "error", "message": "Grade must be A, B, C, or D"}, 400

        students[student_id].update({"name": name, "roll": roll, "grade": grade})
        return {"status": "success", "student": students[student_id]}, 200

    def delete(self, student_id):
        """Delete a student"""
        if student_id not in students:
            return {"status": "error", "message": "Student not found"}, 404

        deleted_student = students.pop(student_id)
        return {"status": "success", "deleted": deleted_student}, 200


# Register routes
api.add_resource(StudentList, "/students")
api.add_resource(Student, "/students/<int:student_id>")


if __name__ == "__main__":
    app.run(debug=False)
