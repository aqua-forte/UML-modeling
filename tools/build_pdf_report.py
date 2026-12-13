import os
import io
from PIL import Image as PILImage
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak, Preformatted, KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

BASE_DIR = r"D:\projects\vuz\mispis\10lab"
OUT_PDF = os.path.join(BASE_DIR, "Отчет_Лабораторная_работа_10_Абабко_В_В.pdf")

# Classic black-and-white academic fonts (Times New Roman + Courier New)
pdfmetrics.registerFont(TTFont("TimesRU", r"C:\Windows\Fonts\times.ttf"))
pdfmetrics.registerFont(TTFont("TimesRU-Bold", r"C:\Windows\Fonts\timesbd.ttf"))
pdfmetrics.registerFont(TTFont("TimesRU-Italic", r"C:\Windows\Fonts\timesi.ttf"))
pdfmetrics.registerFont(TTFont("CourierRU", r"C:\Windows\Fonts\cour.ttf"))

s_title = ParagraphStyle(
    "TitleBW", fontName="TimesRU-Bold", fontSize=15, leading=19,
    alignment=1, spaceAfter=6, textColor=colors.black
)
s_meta = ParagraphStyle(
    "MetaBW", fontName="TimesRU", fontSize=11, leading=15,
    alignment=1, spaceAfter=10, textColor=colors.black
)
s_h1 = ParagraphStyle(
    "H1BW", fontName="TimesRU-Bold", fontSize=13, leading=16,
    spaceBefore=10, spaceAfter=5, textColor=colors.black
)
s_h2 = ParagraphStyle(
    "H2BW", fontName="TimesRU-Bold", fontSize=11, leading=14,
    spaceBefore=8, spaceAfter=4, textColor=colors.black
)
s_body = ParagraphStyle(
    "BodyBW", fontName="TimesRU", fontSize=10.5, leading=14,
    spaceAfter=4, textColor=colors.black
)
s_tbl = ParagraphStyle(
    "TblBW", fontName="TimesRU", fontSize=9, leading=11.5,
    textColor=colors.black
)
s_tbl_hdr = ParagraphStyle(
    "TblHdrBW", fontName="TimesRU-Bold", fontSize=9, leading=11.5,
    textColor=colors.black
)
s_code = ParagraphStyle(
    "CodeBW", fontName="CourierRU", fontSize=8, leading=10,
    textColor=colors.black
)


def fit_bw_image(path, max_w=170 * mm, max_h=185 * mm, invert_dark=False):
    with PILImage.open(path) as im:
        gray = im.convert("L")
        if invert_dark:
            # Make dark terminal screenshot clean black text on white background for classic B&W print
            from PIL import ImageOps
            gray = ImageOps.invert(gray)
        iw, ih = gray.size
        buf = io.BytesIO()
        gray.save(buf, format="PNG")
        buf.seek(0)
    ratio = min(max_w / iw, max_h / ih)
    return Image(buf, width=iw * ratio, height=ih * ratio)


def draw_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("TimesRU", 9)
    canvas.setFillColor(colors.black)
    canvas.drawCentredString(A4[0] / 2.0, 12 * mm, f"{doc.page}")
    canvas.restoreState()


def build_pdf():
    doc = SimpleDocTemplate(
        OUT_PDF,
        pagesize=A4,
        leftMargin=20 * mm,
        rightMargin=15 * mm,
        topMargin=16 * mm,
        bottomMargin=18 * mm,
        title="Лабораторная работа 10. UML моделирование и реинжиниринг."
    )
    story = []

    # Clean classic B&W title header
    story.append(Paragraph("Лабораторная работа 10. UML моделирование и реинжиниринг.", s_title))
    story.append(Paragraph("Выполнил: Абабко В.В.", s_meta))
    story.append(Spacer(1, 4 * mm))

    # 1. Steps 1-4: Textual Analysis & Domain Model
    story.append(Paragraph("1. Текстовый анализ предметной области (Шаги 1–4)", s_h1))
    story.append(Paragraph(
        "Объект моделирования: единая система «Университетская информационная система» "
        "(научно-педагогический состав, структура факультетов и кафедр, проекты и учебные курсы).",
        s_body
    ))

    story.append(Paragraph("Определены следующие отношения между классами:", s_body))
    for item in [
        "1. Композиция: University (1) — (1..*) Faculty; Faculty (1) — (1..*) Institute.",
        "2. Ассоциация: Employee (1, +dean) leads (0..1) Faculty; Lecturer (1..*) teaches (1..*) Course.",
        "3. Агрегация: Institute (1..*) — (1..*) ResearchAssociate.",
        "4. Обобщение: Employee <- AdministrativeEmployee, ResearchAssociate; ResearchAssociate <- Lecturer.",
        "5. Класс-ассоциация: Participation (hours) между ResearchAssociate (1..*) и Project (0..*)."
    ]:
        story.append(Paragraph(item, s_body))
    story.append(Spacer(1, 3 * mm))

    tbl_data = [
        [Paragraph("Класс", s_tbl_hdr), Paragraph("Атрибуты", s_tbl_hdr), Paragraph("Методы", s_tbl_hdr)],
        [Paragraph("University", s_tbl), Paragraph("name: string", s_tbl), Paragraph("AddFaculty(), FindFaculty(), GetFaculties(), PrintStructure()", s_tbl)],
        [Paragraph("Faculty", s_tbl), Paragraph("name: string, dean: Employee", s_tbl), Paragraph("SetDean(), CreateInstitute(), GetInstitutes(), PrintFacultyReport()", s_tbl)],
        [Paragraph("Institute", s_tbl), Paragraph("name: string, address: string", s_tbl), Paragraph("AddResearchAssociate(), FindAssociateBySsNo(), GetResearchAssociates()", s_tbl)],
        [Paragraph("Employee (abstract)", s_tbl), Paragraph("ssNo: int, name: string, email: string, counter: int (static)", s_tbl), Paragraph("GetInfo(), GetRole(), GetTotalEmployeesCount(), ToString()", s_tbl)],
        [Paragraph("AdministrativeEmployee", s_tbl), Paragraph("наследует Employee", s_tbl), Paragraph("GetRole(), PerformAdminDuty()", s_tbl)],
        [Paragraph("ResearchAssociate", s_tbl), Paragraph("fieldOfStudy: string", s_tbl), Paragraph("GetRole(), AttachToInstitute(), JoinProject(), GetTotalProjectHours()", s_tbl)],
        [Paragraph("Lecturer", s_tbl), Paragraph("наследует ResearchAssociate", s_tbl), Paragraph("GetRole(), AssignCourse(), RemoveCourse(), GetTeachingLoadHours()", s_tbl)],
        [Paragraph("Project", s_tbl), Paragraph("name: string, start: DateTime, end: DateTime, status: ProjectStatus", s_tbl), Paragraph("AddParticipation(), StartProject(), CompleteProject(), CancelProject(), GetTotalHours()", s_tbl)],
        [Paragraph("Participation", s_tbl), Paragraph("hours: int, associate, project", s_tbl), Paragraph("UpdateHours()", s_tbl)],
        [Paragraph("Course", s_tbl), Paragraph("id: int, name: string, hours: float", s_tbl), Paragraph("AddLecturer(), GetLecturers()", s_tbl)],
    ]
    t = Table(tbl_data, colWidths=[38 * mm, 56 * mm, 78 * mm], repeatRows=1)
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t)
    story.append(Spacer(1, 5 * mm))

    story.append(KeepTogether([
        Paragraph("Диаграмма классов доменной модели (Шаги 1–4)", s_h2),
        fit_bw_image(os.path.join(BASE_DIR, "diagrams", "01_class_diagram_domain.png"), max_h=110 * mm),
    ]))
    story.append(PageBreak())

    # 2. Reverse Engineering (Step 7)
    story.append(KeepTogether([
        Paragraph("2. Окончательная модель (обратный инжиниринг C#-кода, Шаг 7)", s_h1),
        Paragraph(
            "Диаграмма классов получена путём разбора исходного кода src/*.cs скриптом tools/reverse_engineer.py "
            "(с одновременной генерацией модели models/university_model.xmi и PlantUML).",
            s_body
        ),
        fit_bw_image(os.path.join(BASE_DIR, "diagrams", "02_class_diagram_reverse_engineered.png"), max_h=120 * mm),
    ]))
    story.append(Spacer(1, 5 * mm))

    # 3. Compilation and Execution (Step 5-6)
    story.append(KeepTogether([
        Paragraph("3. Компиляция и выполнение программы (Шаги 5–6)", s_h1),
        Paragraph(
            "Программа написана на C# (.NET Framework, компилятор csc.exe) с поддержкой интерактивного меню ввода/вывода "
            "и демонстрационного сценария (--demo).",
            s_body
        ),
        fit_bw_image(os.path.join(BASE_DIR, "screenshots", "compile_and_run.png"), max_h=115 * mm, invert_dark=False),
    ]))
    story.append(PageBreak())

    # 4. Behavioral Diagrams (Step 8)
    story.append(Paragraph("4. Поведенческие диаграммы (Шаг 8)", s_h1))
    story.append(KeepTogether([
        Paragraph("4.1. Диаграмма прецедентов (Use Case Diagram)", s_h2),
        fit_bw_image(os.path.join(BASE_DIR, "diagrams", "03_use_case_diagram.png"), max_h=105 * mm),
    ]))
    story.append(Spacer(1, 4 * mm))

    story.append(KeepTogether([
        Paragraph("4.2. Диаграмма последовательностей — UC5: Назначение научного сотрудника на проект", s_h2),
        fit_bw_image(os.path.join(BASE_DIR, "diagrams", "04_sequence_diagram_project.png"), max_h=95 * mm),
    ]))
    story.append(PageBreak())

    story.append(KeepTogether([
        Paragraph("4.3. Диаграмма последовательностей — UC6 и UC7: Назначение курса и отчёт факультета", s_h2),
        fit_bw_image(os.path.join(BASE_DIR, "diagrams", "05_sequence_diagram_course.png"), max_h=90 * mm),
    ]))
    story.append(Spacer(1, 4 * mm))

    story.append(KeepTogether([
        Paragraph("4.4. Диаграмма состояний — UC4: Жизненный цикл объекта Project", s_h2),
        fit_bw_image(os.path.join(BASE_DIR, "diagrams", "06_state_machine_project.png"), max_h=92 * mm),
    ]))
    story.append(PageBreak())

    story.append(KeepTogether([
        Paragraph("4.5. Диаграмма активностей — UC3 и UC5: Регистрация НПС и распределение нагрузки", s_h2),
        fit_bw_image(os.path.join(BASE_DIR, "diagrams", "07_activity_diagram.png"), max_h=125 * mm),
    ]))
    story.append(PageBreak())

    # 5. Source Code (Step 5)
    story.append(Paragraph("5. Исходный код (C#)", s_h1))
    src_dir = os.path.join(BASE_DIR, "src")
    for fname in sorted(os.listdir(src_dir)):
        if not fname.endswith(".cs"):
            continue
        story.append(Paragraph(f"Файл: src/{fname}", s_h2))
        with open(os.path.join(src_dir, fname), "r", encoding="utf-8") as f:
            code_txt = f.read()
        story.append(Preformatted(code_txt, s_code))
        story.append(Spacer(1, 2 * mm))

    doc.build(story, onFirstPage=draw_page_number, onLaterPages=draw_page_number)
    print(f"Generated classic B&W PDF report: {OUT_PDF}")


if __name__ == "__main__":
    build_pdf()
