from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {
        "id": 2,
        "code": "API101",
        "name": "FastAPI Basic",
        "duration": 24,
        "fee": 2500000,
    },
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000},
]


class Course(BaseModel):
    code: str
    name: str = Field(min_length=1)
    duration: int = Field(gt=0)
    fee: float = Field(ge=0)


@app.post("/courses")
def add_course(course: Course):
    for c in courses:
        if c["code"].lower() == course.code.lower():
            raise HTTPException(status_code=400, detail="Course code already exists")

    new_course = {
        "id": max(c["id"] for c in courses) + 1 if courses else 1,
        "code": course.code,
        "name": course.name,
        "duration": course.duration,
        "fee": course.fee,
    }

    courses.append(new_course)
    return {"message": "Course added successfully", "course": new_course}


@app.get("/courses")
def get_courses(
    keyword: str | None = None,
    min_fee: float | None = None,
    max_fee: float | None = None,
):
    result = courses

    if keyword:
        keyword = keyword.lower()
        result = [
            course
            for course in result
            if keyword in course["name"].lower() or keyword in course["code"].lower()
        ]

    if min_fee is not None:
        result = [course for course in result if course["fee"] >= min_fee]

    if max_fee is not None:
        result = [course for course in result if course["fee"] <= max_fee]

    return result


@app.get("/courses/{course_id}")
def get_course(course_id: int):
    for course in courses:
        if course["id"] == course_id:
            return course

    raise HTTPException(status_code=404, detail="Course not found")


@app.put("/courses/{course_id}")
def update_course(course_id: int, updated_course: Course):
    for index, course in enumerate(courses):
        if course["id"] == course_id:

            for c in courses:
                if (
                    c["id"] != course_id
                    and c["code"].lower() == updated_course.code.lower()
                ):
                    raise HTTPException(
                        status_code=400, detail="Course code already exists"
                    )

            courses[index] = {
                "id": course_id,
                "code": updated_course.code,
                "name": updated_course.name,
                "duration": updated_course.duration,
                "fee": updated_course.fee,
            }

            return {"message": "Course updated successfully", "course": courses[index]}

    raise HTTPException(status_code=404, detail="Course not found")


@app.delete("/courses/{course_id}")
def delete_course(course_id: int):
    for index, course in enumerate(courses):
        if course["id"] == course_id:
            deleted_course = courses.pop(index)
            return {"message": "Course deleted successfully", "course": deleted_course}

    raise HTTPException(status_code=404, detail="Course not found")
