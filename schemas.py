from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    field_validator,
    model_validator,
    computed_field,
    ConfigDict,
)
from typing import List, Dict, Optional, Annotated, Literal
from datetime import date
from data import load_data


class Patient(BaseModel):
    id: Annotated[Optional[str], Field(examples=["P001"], default=None)]
    name: Annotated[str, Field(description="Name of the patient")]
    age: Annotated[int, Field(description="Age of the patient", gt=0, lt=120)]
    city: Annotated[str, Field(description="Address of the patient")]
    gender: Annotated[
        Literal["Male", "Female", "Other"], Field(description="Gender of the patient")
    ]
    height: Annotated[float, Field(description="Height of the patient in cm", gt=0)]
    weight: Annotated[float, Field(description="Weight of the patient in kg", gt=0)]
    emergency_contact: Annotated[
        Optional["str"],
        Field(
            min_length=10,
            description="Mandatory for patient older than 60",
            default=None,
        ),
    ]
    # model_config = ConfigDict(extra="ignore")

    @field_validator("gender", mode="before")
    @classmethod
    def gender_title_case(cls, value: str) -> str:
        return value.title()

    @computed_field
    @property
    def bmi(self) -> float:
        bmi = round(self.weight / (self.height**2), 2)
        return bmi

    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return "UnderWeight"
        elif self.bmi < 25:
            return "Normal"
        elif self.bmi < 30:
            return "Overweight"
        else:
            return "Obese"

    @model_validator(mode="after")
    def check_emergency_contact_for_old_people(self):
        if self.age > 60 and self.emergency_contact is None:
            raise ValueError("Emergency contact is must for older (60+) patients.")
        return self


class ContactDetails(BaseModel):
    phone: Annotated[str, Field(min_length=10, description="Primary phone number")]
    email: Annotated[Optional[EmailStr], Field(description="Email address")] = None
    emergency_contact: Annotated[
        Optional[str], Field(description="Emergency contact number", min_length=10)
    ] = None

    @field_validator("email")
    @classmethod
    def email_validator(cls, value: str):
        valid_doains = ["gmail.com", "hotmail.com", "amityonline.com", "example.com"]
        domain = value.split("@")[-1]
        if domain not in valid_doains:
            raise ValueError(f"@{domain} Not Allowed.")
        return value

    @model_validator(mode="after")
    def phone_matches_emergency_contact(self):
        if self.phone == self.emergency_contact:
            raise ValueError("Phone and emergency contact can not be same")
        return self


class Detailed_Patient(BaseModel):
    id: Annotated[str, Field(description="Unique Id of patient")]
    name: Annotated[str, Field(min_length=2)]
    gender: Annotated[str, Field(description="Gender of the patient")]
    age: Annotated[int, Field(ge=0, le=120)]
    city: Annotated[str, Field(min_length=2)]
    height_cm: Annotated[float, Field(gt=0)]
    weight_kg: Annotated[float, Field(gt=0)]
    bmi: Annotated[float, Field(gt=0)]
    bmi_category: Annotated[str, Field(description="BMI classification")]
    blood_group: Annotated[Optional[str], Field(description="Blood group")] = None
    verdict: Annotated[Optional[str], Field(description="Medical verdict")] = None
    conditions: Annotated[
        Optional[List[str]], Field(description="Existing medical conditions")
    ] = None
    smoker: Annotated[Optional[bool], Field(description="Smoking status")] = None
    last_checkup: Annotated[date, Field(description="Date of last medical checkup")]
    contact_details: Annotated[ContactDetails, Field(description="Contact information")]

    @field_validator("name", "city")
    @classmethod
    def tranform_to_uppercase(cls, value: str):
        return value.upper()

    @model_validator(mode="after")
    def validate_emergency_contect(self):
        if self.age > 60 and self.contact_details.emergency_contact is None:
            raise ValueError("Patient older than 60 must have emergency contact.")
        return self

    # just for learning
    @computed_field
    @property
    def calculated_bmi(self) -> str:
        return "BMI-> " + str(self.bmi)


if __name__ == "__main__":
    patients = load_data()
    for patient in patients.values():
        patient = Patient(**patient)
        print(f"{patient=}")
