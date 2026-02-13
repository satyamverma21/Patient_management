from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from schemas import Patient
from data import load_data, save_data
from typing import Literal
from pydantic import ValidationError
import uvicorn
from config import PORT
app = FastAPI()


@app.get("/")
def hello():
    return {"message": "Welcome To Patient Management App"}


@app.get("/view")
def view():
    return load_data()


@app.get("/view/{p_id}")
def view_id(p_id: str):
    data = load_data()
    print(p_id)
    if p_id in data:
        return data[p_id]
    raise HTTPException(status_code=404, detail="Patient not found!")


@app.get("/sort")
def sort_patients(
    sort_by: str = Query(..., description="age, height_cm, weight_kg"),
    order: str = Query("asc"),
):
    valid_fields = ["age", "height_cm", "weight_kg"]
    if sort_by not in valid_fields:
        raise HTTPException(
            status_code=400, detail=f"Invalid field. Select from {valid_fields}"
        )

    if order not in ["asc", "desc"]:
        raise HTTPException(
            status_code=400, detail="Invalid order. Select between asc and desc"
        )

    data = load_data()
    sort_order = True if order == "desc" else False
    sorted_data = sorted(
        data.values(), key=lambda x: x.get(sort_by, 0), reverse=sort_order
    )
    return sorted_data


@app.post("/create")
def create_patient(patient: Patient):
    # load existing data
    patients = load_data()

    # check if patient already exists
    if patient.id in patients:
        raise HTTPException(status_code=400, detail="UserId already registered.")

    # create new
    patients[patient.id] = patient.model_dump(exclude=["id"])

    # save
    save_data(patients)

    return JSONResponse(
        status_code=201,
        content={"userID": patient.id, "message": "Patient regiestered successfully."},
    )


# todo : try implementing it another way; by create another pydantic class for updation
@app.put("/update/{id}")
def update_patient(id, data: dict):
    patients = load_data()
    data.pop("id", None)

    if id not in patients:
        raise HTTPException(status_code=400, detail="UserId not registered.")

    patient_data = patients[id] | data
    try:
        patient_data = Patient.model_validate(patient_data)
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=e.errors())

    patients[id] = patient_data.model_dump(exclude=["id"])
    save_data(patients)
    return JSONResponse(status_code=200, content={"body": f"{patients[id]}"})


@app.delete("/delete/{id}")
def delete_patient(id):
    patients = load_data()

    if patients.pop(id, None) is None:
        raise HTTPException(status_code=404, detail="Patient not found")

    save_data(patients)
    return JSONResponse(
        status_code=200, content={"message": "successfully patient deleted "}
    )


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=PORT, reload=True)
