import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak, Preformatted
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image as PILImage

BASE_DIR = r"D:\projects\vuz\mispis\10lab"
OUT_PDF = os.path.join(BASE_DIR, "Отчет_Лабораторная_работа_10_Абабко_В_В.pdf")

# Register Windows Segoe UI & Consolas fonts for crisp Cyrillic
pdfmetrics.registerFont(TTFont("SegoeUI", r"C:\Windows\Fonts\segoeui.ttf"))
pdfmetrics.registerFont(TTFont("SegoeUI-Bold", r"C:\Windows\Fonts\segoeuib.ttf"))
pdfmetrics.registerFont(TTFont("SegoeUI-Italic", r"C:\Windows\Fonts\segoeuii.ttf"))
pdfmetrics.registerFont(TTFont("Consolas", r"C:\Windows\Fonts\consola.ttf"))

styles = getSampleStyleSheet()
s_title = ParagraphStyle("TitleRU", fontName="SegoeUI-Bold", fontSize=18, leading=22, alignment=1, spaceAfter=8, textColor=colors.HexColor("#0f172a"))
s_sub = ParagraphStyle("SubRU", fontName="SegoeUI", fontSize=11, leading=15, alignment=1, spaceAfter=6, textColor=colors.HexColor("#334155"))
s_h1 = ParagraphStyle("H1RU", fontName="SegoeUI-Bold", fontSize=14, leading=18, spaceBefore=10, spaceAfter=6, textColor=colors.HexColor("#1e3a8a"))
s_h2 = ParagraphStyle("H2RU", fontName="SegoeUI-Bold", fontSize=11.5, leading=15, spaceBefore=8, spaceAfter=4, textColor=colors.HexColor("#0f172a"))
s_body = ParagraphStyle("BodyRU", fontName="SegoeUI", fontSize=10, leading=14, spaceAfter=4, textColor=colors.HexColor("#1e293b"))
s_code = ParagraphStyle("CodeRU", fontName="Consolas", fontSize=7.8, leading=10.2, textColor=colors.HexColor("#0f172a"), backColor=colors.HexColor("#f8fafc"))

def fit_image(path, max_w=172*mm, max_h=190*mm):
    with PILImage.open(path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    return Image(path, width=iw * ratio, height=ih * ratio)

def build_pdf():
    doc = SimpleDocTemplate(
        OUT_PDF, pagesize=A4,
        leftMargin=18*mm, rightMargin=18*mm, topMargin=16*mm, bottomMargin=16*mm,
        title="Лабораторная работа №10 — UML-моделирование (УИС)"
    )
    story = []

    # Cover / Header
    story.append(Paragraph("ВОРОНЕЖСКИЙ ГОСУДАРСТВЕННЫЙ УНИВЕРСИТЕТ", s_sub))
    story.append(Paragraph("Факультет компьютерных наук", s_sub))
    story.append(Spacer(1, 18*mm))
    story.append(Paragraph("ЛАБОРАТОРНАЯ РАБОТА №10", s_title))
    story.append(Paragraph("UML-моделирование, генерация кода и обратный инжиниринг:<br/>«Университетская информационная система»", s_h1))
    story.append(Spacer(1, 14*mm))
    story.append(Paragraph("Выполнил: студент ФКН Абабко В.В.<br/>Преподаватель: Власов С.В.", s_body))
    story.append(Spacer(1, 12*mm))

    # Steps 1-3 Summary Table
    story.append(Paragraph("1. Текстовый анализ предметной области (Шаги 1–4)", s_h1))
    story.append(Paragraph(
        "По описанию системы «Университетская информационная система» выделены классы-кандидаты, "
        "их атрибуты, методы и четыре типа отношений (ассоциация, обобщение, агрегация, композиция).", s_body))

    tbl_data = [
        [Paragraph("<b>Класс</b>", s_body), Paragraph("<b>Атрибуты</b>", s_body), Paragraph("<b>Ключевые методы</b>", s_body)],
        ["University", "name: string", "AddFaculty(), FindFaculty(), PrintStructure()"],
        ["Faculty", "name: string, dean: Employee", "SetDean(), CreateInstitute(), PrintFacultyReport()"],
        ["Institute", "name: string, address: string", "AddResearchAssociate(), FindAssociateBySsNo()"],
        ["Employee (abstract)", "ssNo: int, name, email, counter (static)", "GetInfo(), GetRole(), GetTotalEmployeesCount()"],
        ["AdministrativeEmployee", "наследует Employee", "GetRole(), PerformAdminDuty()"],
        ["ResearchAssociate", "fieldOfStudy: string", "AttachToInstitute(), JoinProject(), GetTotalProjectHours()"],
        ["Lecturer", "наследует ResearchAssociate", "AssignCourse(), RemoveCourse(), GetTeachingLoadHours()"],
        ["Project", "name, start, end, status", "AddParticipation(), StartProject(), CompleteProject()"],
        ["Participation", "hours: int", "UpdateHours()"],
        ["Course", "id: int, name, hours: float", "AddLecturer(), GetLecturers()"],
    ]
    t = Table(tbl_data, colWidths=[42*mm, 58*mm, 72*mm])
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "SegoeUI"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e2e8f0")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t)
    story.append(Spacer(1, 5*mm))

    story.append(Paragraph("1.1. Диаграмма классов доменной модели (Шаги 1–4)", s_h2))
    story.append(fit_image(os.path.join(BASE_DIR, "diagrams", "01_class_diagram_domain.png"), max_h=115*mm))
    story.append(PageBreak())

    # Step 5-6: Compilation & Execution
    story.append(Paragraph("2. Генерация кода, компиляция и выполнение (Шаги 5–6)", s_h1))
    story.append(Paragraph(
        "Модель реализована на объектно-ориентированном языке C# (.NET Framework, компилятор csc.exe). "
        "Программа поддерживает интерактивный консольный ввод/вывод и демонстрационный сценарий (--demo).", s_body))
    story.append(fit_image(os.path.join(BASE_DIR, "screenshots", "compile_and_run.png"), max_h=125*mm))
    story.append(Spacer(1, 6*mm))

    # Step 7: Reverse Engineering
    story.append(Paragraph("3. Обратный инженеринг (Шаг 7)", s_h1))
    story.append(Paragraph(
        "С помощью анализатора C#-кода (tools/reverse_engineer.py) выполнена генерация UML-модели "
        "(models/university_model.xmi и PlantUML) и диаграммы классов, точно соответствующей исходному коду.", s_body))
    story.append(fit_image(os.path.join(BASE_DIR, "diagrams", "02_class_diagram_reverse_engineered.png"), max_h=115*mm))
    story.append(PageBreak())

    # Step 8: Behavioral Diagrams
    story.append(Paragraph("4. Поведенческие диаграммы и прецеденты (Шаг 8)", s_h1))
    story.append(Paragraph("4.1. Диаграмма прецедентов (Use Case Diagram)", s_h2))
    story.append(fit_image(os.path.join(BASE_DIR, "diagrams", "03_use_case_diagram.png"), max_h=108*mm))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph("4.2. Диаграмма последовательностей — UC5: Назначение научного сотрудника на проект", s_h2))
    story.append(fit_image(os.path.join(BASE_DIR, "diagrams", "04_sequence_diagram_project.png"), max_h=95*mm))
    story.append(PageBreak())

    story.append(Paragraph("4.3. Диаграмма последовательностей — UC6 & UC7: Назначение курса и отчет", s_h2))
    story.append(fit_image(os.path.join(BASE_DIR, "diagrams", "05_sequence_diagram_course.png"), max_h=88*mm))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph("4.4. Диаграмма состояний — UC4: Жизненный цикл объекта Project", s_h2))
    story.append(fit_image(os.path.join(BASE_DIR, "diagrams", "06_state_machine_project.png"), max_h=90*mm))
    story.append(PageBreak())

    story.append(Paragraph("4.5. Диаграмма активностей — UC3 & UC5: Регистрация НПС и назначение нагрузки", s_h2))
    story.append(fit_image(os.path.join(BASE_DIR, "diagrams", "07_activity_diagram.png"), max_h=120*mm))
    story.append(PageBreak())

    # Appendix: Source Code Listings
    story.append(Paragraph("5. Приложение: Исходный код (C#)", s_h1))
    src_dir = os.path.join(BASE_DIR, "src")
    for fname in sorted(os.listdir(src_dir)):
        if not fname.endswith(".cs"):
            continue
        story.append(Paragraph(f"Файл: src/{fname}", s_h2))
        with open(os.path.join(src_dir, fname), "r", encoding="utf-8") as f:
            code_txt = f.read()
        story.append(Preformatted(code_txt, s_code))
        story.append(Spacer(1, 3*mm))

    doc.build(story)
    print(f"Generated PDF report: {OUT_PDF}")

if __name__ == "__main__":
    build_pdf()
