import os

MODELS_DIR = r"D:\projects\vuz\mispis\10lab\models"

PUML_FILES = {
    "01_class_diagram_domain.puml": """@startuml
title Domain Class Diagram - University Information System (Steps 1-4)
skinparam classAttributeIconSize 0
skinparam shadowing false

abstract class Employee {
  + {static} counter : int
  + ssNo : int
  + name : string
  + email : string
  # Employee(ssNo: int, name: string, email: string)
  + {static} GetTotalEmployeesCount() : int
  + GetInfo() : string
  + {abstract} GetRole() : string
}

class AdministrativeEmployee {
  + AdministrativeEmployee(ssNo: int, name: string, email: string)
  + GetRole() : string
  + PerformAdminDuty(task: string) : void
}

class ResearchAssociate {
  + fieldOfStudy : string
  + ResearchAssociate(ssNo: int, name: string, email: string, fieldOfStudy: string)
  + GetRole() : string
  + AttachToInstitute(institute: Institute) : void
  + JoinProject(project: Project, hours: int) : Participation
  + GetTotalProjectHours() : int
}

class Lecturer {
  + Lecturer(ssNo: int, name: string, email: string, fieldOfStudy: string)
  + GetRole() : string
  + AssignCourse(course: Course) : void
  + RemoveCourse(course: Course) : void
  + GetTeachingLoadHours() : float
}

class University {
  + name : string
  + University(name: string)
  + AddFaculty(faculty: Faculty) : void
  + FindFaculty(facultyName: string) : Faculty
  + PrintStructure() : void
}

class Faculty {
  + name : string
  + Faculty(name: string, dean: Employee)
  + SetDean(newDean: Employee) : void
  + CreateInstitute(instituteName: string, address: string) : Institute
  + PrintFacultyReport() : void
}

class Institute {
  + name : string
  + address : string
  + Institute(name: string, address: string)
  + AddResearchAssociate(associate: ResearchAssociate) : void
  + FindAssociateBySsNo(ssNo: int) : ResearchAssociate
}

class Project {
  + name : string
  + start : Date
  + end : Date
  + status : ProjectStatus
  + Project(name: string, start: Date, end: Date)
  + AddParticipation(participation: Participation) : void
  + StartProject() : void
  + CompleteProject() : void
  + CancelProject() : void
}

class Participation {
  + hours : int
  + Participation(associate: ResearchAssociate, project: Project, hours: int)
  + UpdateHours(newHours: int) : void
}

class Course {
  + id : int
  + name : string
  + hours : float
  + Course(id: int, name: string, hours: float)
  + AddLecturer(lecturer: Lecturer) : void
  + GetLecturers() : List<Lecturer>
}

Employee <|-- AdministrativeEmployee
Employee <|-- ResearchAssociate
ResearchAssociate <|-- Lecturer

University "1" *-- "1..*" Faculty
Employee "1" -- "0..1" Faculty : +dean leads >
Faculty "1" *-- "1..*" Institute
Institute "1..*" o-- "1..*" ResearchAssociate
ResearchAssociate "1..*" -- "0..*" Project
(ResearchAssociate, Project) .. Participation
Lecturer "1..*" -- "1..*" Course : teaches >
@enduml
""",

    "03_use_case_diagram.puml": """@startuml
left to right direction
title Use Case Diagram - Университетская информационная система
actor "Администратор (Деканат)" as Admin
actor "Декан факультета" as Dean
actor "Научный сотрудник" as RA
actor "Преподаватель" as Lect
RA <|-- Lect

rectangle "Университетская информационная система" {
  usecase "UC1: Управление структурой\\nуниверситета (факультеты, кафедры)" as UC1
  usecase "UC2: Учет научно-педагогических\\nсотрудников" as UC2
  usecase "UC3: Прикрепление научного\\nсотрудника к кафедре" as UC3
  usecase "UC4: Управление жизненным\\nциклом научного проекта" as UC4
  usecase "UC5: Назначение научного\\nсотрудника на проект" as UC5
  usecase "UC6: Назначение преподавателя\\nна учебный курс" as UC6
  usecase "UC7: Формирование отчета по\\nкафедре, проектам и нагрузке" as UC7
}

Admin --> UC1
Admin --> UC2
Admin --> UC3
Admin --> UC4
Dean --> UC3
Dean --> UC5
Dean --> UC6
Dean --> UC7
RA --> UC5
RA --> UC7
Lect --> UC6
@enduml
""",

    "04_sequence_diagram_project.puml": """@startuml
title Sequence Diagram - UC5: Назначение научного сотрудника на проект
autonumber
actor "Admin: AdministrativeEmployee" as Admin
participant "u: University" as U
participant "f: Faculty" as F
participant "inst: Institute" as I
participant "ra: ResearchAssociate" as RA
participant "proj: Project" as P
participant "part: Participation" as Part

Admin -> U : FindFaculty(facultyName)
activate U
U --> Admin : f
deactivate U

Admin -> F : GetInstitutes()
activate F
F --> Admin : institutes
deactivate F

Admin -> I : FindAssociateBySsNo(ssNo)
activate I
I --> Admin : ra
deactivate I

Admin -> RA : JoinProject(proj, hours)
activate RA
create Part
RA -> Part : Participation(ra, proj, hours)
RA -> P : AddParticipation(part)
activate P
P --> RA : void
deactivate P
RA --> Admin : part
deactivate RA

Admin -> P : StartProject()
activate P
P --> Admin : void
deactivate P

Admin -> RA : GetTotalProjectHours()
activate RA
RA --> Admin : totalHours
deactivate RA
@enduml
""",

    "05_sequence_diagram_course.puml": """@startuml
title Sequence Diagram - UC6 & UC7: Назначение преподавателя на учебный курс
autonumber
actor "dean: Employee" as Dean
participant "f: Faculty" as F
participant "lect: Lecturer" as L
participant "course: Course" as C

Dean -> L : AssignCourse(course)
activate L
L -> C : AddLecturer(lect)
activate C
C --> L : void
deactivate C
L --> Dean : void
deactivate L

Dean -> L : GetTeachingLoadHours()
activate L
L --> Dean : weeklyHours
deactivate L

Dean -> F : PrintFacultyReport()
activate F
F --> Dean : report output
deactivate F
@enduml
""",

    "06_state_machine_project.puml": """@startuml
title State Machine Diagram - UC4: Жизненный цикл научного проекта (Project)
[*] --> Planned : Project(name, start, end)
Planned --> Active : StartProject() [participations.Count > 0]
Active --> Active : JoinProject(proj, hours) / AddParticipation(part)
Active --> Completed : CompleteProject()
Planned --> Cancelled : CancelProject()
Active --> Cancelled : CancelProject()
Completed --> [*]
Cancelled --> [*]
@enduml
""",

    "07_activity_diagram.puml": """@startuml
title Activity Diagram - UC3 & UC5: Регистрация НПС и распределение нагрузки
|Администратор (Деканат)|
start
:Ввод данных сотрудника (ssNo, name, email, fieldOfStudy);
if (Является преподавателем?) then (да)
  |Университетская ИС|
  :Создать объект Lecturer;
else (нет)
  :Создать объект ResearchAssociate;
endif
:Прикрепить к кафедре AttachToInstitute(institute);
if (Назначить учебный курс?) then (да)
  |Администратор (Деканат)|
  :Выбрать курс Course;
  |Университетская ИС|
  :Назначить курс AssignCourse(course);
endif
|Администратор (Деканат)|
:Выбрать проект Project и часы участия;
|Университетская ИС|
:Создать связь Participation через JoinProject(project, hours);
:Активировать проект StartProject();
:Сформировать отчет PrintStructure();
stop
@enduml
"""
}

for fname, content in PUML_FILES.items():
    with open(os.path.join(MODELS_DIR, fname), "w", encoding="utf-8") as f:
        f.write(content)
print(f"Wrote {len(PUML_FILES)} PUML files.")
