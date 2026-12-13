# Лабораторная работа №10: UML-моделирование — «Университетская информационная система»

Репозиторий содержит выполненную лабораторную работу по дисциплине **«Моделирование и проектирование информационных систем» (ВГУ, ФКН)** на тему UML-моделирования, генерации объектно-ориентированного кода и обратного инжиниринга.

> Все UML-диаграммы, модели (`.xmi` для импорта в Visual Paradigm, `.puml`) и исходный код на C# полностью согласованы между собой: каждый объект на диаграммах последовательностей является экземпляром класса с диаграммы классов, а каждое сообщение — реально существующим методом этого класса.

---

## Структура проекта

```text
├── src/                                  # Исходный код на C# (.NET Framework)
│   ├── Employee.cs                       # Абстрактный класс Employee (+ counter)
│   ├── AdministrativeEmployee.cs         # Административный персонал
│   ├── ResearchAssociate.cs              # Научный сотрудник
│   ├── Lecturer.cs                       # Преподаватель (наследуется от ResearchAssociate)
│   ├── University.cs                     # Университет (содержит факультеты)
│   ├── Faculty.cs                        # Факультет (декан + композиция кафедр)
│   ├── Institute.cs                      # Кафедра (агрегация научных сотрудников)
│   ├── Project.cs                        # Научный проект + ProjectStatus
│   ├── Participation.cs                  # Класс-ассоциация участия в проекте (hours)
│   ├── Course.cs                         # Учебный курс
│   └── Program.cs                        # Консольное приложение (ввод/вывод и --demo)
├── models/                               # Модели для Visual Paradigm и PlantUML
│   ├── university_model.xmi              # UML 2.1 XMI модель (импорт в Visual Paradigm)
│   ├── reverse_engineered_summary.json   # AST/структура, извлеченная из src/*.cs
│   └── *.puml                            # Исходники диаграмм в формате PlantUML
├── diagrams/                             # Экспортированные диаграммы (PNG + SVG)
│   ├── 01_class_diagram_domain.png
│   ├── 02_class_diagram_reverse_engineered.png
│   ├── 03_use_case_diagram.png
│   ├── 04_sequence_diagram_project.png
│   ├── 05_sequence_diagram_course.png
│   ├── 06_state_machine_project.png
│   └── 07_activity_diagram.png
├── screenshots/
│   └── compile_and_run.png               # Скриншот компиляции и выполнения кода
├── tools/
│   ├── reverse_engineer.py               # Скрипт обратного инжиниринга C# -> XMI / PUML
│   └── render_diagrams.py                # Генерация диаграмм высокого разрешения
├── build_and_run.bat                     # Скрипт сборки и запуска под Windows
└── Отчет_Лабораторная_работа_10_Абабко_В_В.pdf
```

---

## Шаги 1–4. Текстовый анализ предметной области

### Шаг 1. Идентификация классов (существительные — кандидаты)

Из описания предметной области выделены следующие классы:

| Класс | Обоснование |
| :--- | :--- |
| **`University`** | Корневая сущность системы («Университет состоит из множества факультетов») |
| **`Faculty`** | Факультет («состоит из множества факультетов, разделенных на кафедры») |
| **`Institute`** | Кафедра («разделены на кафедры») |
| **`Employee`** *(abstract)* | Абстрактный базовый класс сотрудника («декан является сотрудником», «общее число сотрудников») |
| **`AdministrativeEmployee`** | Административный персонал |
| **`ResearchAssociate`** | Научный сотрудник («прикреплен к кафедре», «вовлечен в проекты») |
| **`Lecturer`** | Преподаватель («научные сотрудники, которые могут вести учебные курсы») |
| **`Project`** | Научный проект |
| **`Participation`** | Класс-ассоциация связи научного сотрудника с проектом |
| **`Course`** | Учебный курс |

### Шаг 2. Идентификация атрибутов

| Класс | Атрибуты |
| :--- | :--- |
| `University` | `name: string` |
| `Faculty` | `name: string`, `dean: Employee` |
| `Institute` | `name: string`, `address: string` |
| `Employee` | `ssNo: int`, `name: string`, `email: string`, `counter: int` *(static)* |
| `ResearchAssociate` | `fieldOfStudy: string` |
| `Project` | `name: string`, `start: DateTime`, `end: DateTime`, `status: ProjectStatus` |
| `Participation` | `hours: int` |
| `Course` | `id: int`, `name: string`, `hours: float` |

### Шаг 3. Идентификация отношений

1. **«Университет (university) состоит из множества факультетов (faculty), которые в свою очередь разделены на кафедры (institute).»**  
   → **Композиция (Composition)**: `University (1) ◆── (1..*) Faculty` и `Faculty (1) ◆── (1..*) Institute` (кафедры не существуют отдельно от факультета, факультеты — от университета).
2. **«Руководителем каждого факультета является декан (dean), который является сотрудником (employee) университета.»**  
   → **Ассоциация (Association)**: `Employee (1, +dean) ──leads▶ (0..1) Faculty`.
3. **«Существует различие между научным и административным персоналом.»**  
   → **Обобщение (Generalization)**: `Employee ◁── AdministrativeEmployee` и `Employee ◁── ResearchAssociate`.
4. **«Каждый научный сотрудник прикреплён по крайней мере к одной из кафедр.»**  
   → **Агрегация (Aggregation)**: `Institute (1..*) ◇── (1..*) ResearchAssociate`.
5. **«Каждый научный сотрудник может быть вовлечён в проекты (project) на определённое количество часов (hours)...»**  
   → **Ассоциация с классом-ассоциацией**: `ResearchAssociate (1..*) ── (0..*) Project` и класс-ассоциация `Participation (hours)`.
6. **«Некоторые научные сотрудники могут вести учебные курсы (course). Тогда они называются преподавателями (lecturer).»**  
   → **Обобщение (Generalization)**: `ResearchAssociate ◁── Lecturer` и **Ассоциация (Association)**: `Lecturer (1..*) ──teaches▶ (1..*) Course`.

### Шаг 4. Диаграмма классов доменной модели

![Domain Class Diagram](diagrams/01_class_diagram_domain.png)

---

## Шаги 5–6. Реализация, компиляция и выполнение (C#)

Для реализации выбрана объектно-ориентированная архитектура на языке **C#** (компилятор `.NET Framework csc.exe` v4.0.30319). Реализованы два режима:
- `--demo` — автоматический прогон полного сценария (создание факультета/кафедр, найм НПС и преподавателей, прикрепление к кафедре, назначение курса, распределение часов проекта, переходы жизненного цикла проекта, вывод отчета и проверка `Employee.counter`);
- интерактивный режим (без аргументов) — консольное меню для ввода/вывода данных.

### Сборка и запуск

```bat
csc /nologo /utf8output /out:bin\UniversityInfoSystem.exe src\*.cs
.\bin\UniversityInfoSystem.exe --demo
```

### Скриншот компиляции и выполнения

![Compile and Run Screenshot](screenshots/compile_and_run.png)

---

## Шаг 7. Обратный инженеринг кода (Reverse Engineering)

С помощью скрипта [`tools/reverse_engineer.py`](tools/reverse_engineer.py) выполнен автоматический разбор всех файлов `src/*.cs`: извлечены классы, перечисления, модификаторы видимости (`+`, `-`, `#`), статические и абстрактные члены, конструкторы, методы и связи. На основе этих данных сгенерированы:
- UML 2.1 XMI-файл для импорта в Visual Paradigm: [`models/university_model.xmi`](models/university_model.xmi)
- PlantUML-описание: [`models/02_class_diagram_reverse_engineered.puml`](models/02_class_diagram_reverse_engineered.puml)
- Графическая диаграмма классов, в точности соответствующая исходному коду:

![Reverse-Engineered Class Diagram](diagrams/02_class_diagram_reverse_engineered.png)

---

## Шаг 8. Поведенческие диаграммы и матрица согласованности

Моделируется единая система **«Университетская информационная система»**. Прецеденты отражают функциональные требования (без алгоритмической декомпозиции).

| Прецедент (Use Case) | Участвующие классы | Поведенческая диаграмма |
| :--- | :--- | :--- |
| **UC1–UC2**: Управление структурой и учет НПС | `University`, `Faculty`, `Institute`, `Employee` | Use Case Diagram |
| **UC3**: Прикрепление научного сотрудника к кафедре | `ResearchAssociate`, `Institute` | Activity Diagram |
| **UC4**: Управление жизненным циклом проекта | `Project`, `ProjectStatus` | State Machine Diagram |
| **UC5**: Назначение научного сотрудника на проект | `AdministrativeEmployee`, `University`, `Faculty`, `Institute`, `ResearchAssociate`, `Project`, `Participation` | Sequence Diagram 1 + Activity Diagram |
| **UC6–UC7**: Назначение преподавателя на курс и отчет по факультету | `Employee`, `Faculty`, `Lecturer`, `Course` | Sequence Diagram 2 |

### Диаграмма прецедентов (Use Case Diagram)

![Use Case Diagram](diagrams/03_use_case_diagram.png)

### Диаграмма последовательностей 1 — UC5: Назначение научного сотрудника на проект

![Sequence Diagram Project](diagrams/04_sequence_diagram_project.png)

### Диаграмма последовательностей 2 — UC6 & UC7: Назначение курса и отчет факультета

![Sequence Diagram Course](diagrams/05_sequence_diagram_course.png)

### Диаграмма состояний — UC4: Жизненный цикл объекта `Project`

![State Machine Diagram](diagrams/06_state_machine_project.png)

### Диаграмма активностей — UC3 & UC5: Регистрация НПС и распределение нагрузки

![Activity Diagram](diagrams/07_activity_diagram.png)
