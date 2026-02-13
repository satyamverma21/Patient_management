# base image
FROM python:3.12.10

#workdir
WORKDIR /Patients_management_system
COPY . /Patients_management_system 

RUN pip install uv
RUN uv pip install --system -r requirements.txt


EXPOSE 8000

CMD ["python","./main.py"]
