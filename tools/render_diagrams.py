import os
import json
import html
import subprocess
from playwright.sync_api import sync_playwright

BASE_DIR = r"D:\projects\vuz\mispis\10lab"
DIAG_DIR = os.path.join(BASE_DIR, "diagrams")
MODELS_DIR = os.path.join(BASE_DIR, "models")
SCR_DIR = os.path.join(BASE_DIR, "screenshots")

os.makedirs(DIAG_DIR, exist_ok=True)
os.makedirs(SCR_DIR, exist_ok=True)

SVG_DEFS = """
<defs>
  <marker id="arrow-open" markerWidth="12" markerHeight="12" refX="10" refY="6" orient="auto">
    <path d="M2,2 L10,6 L2,10" fill="none" stroke="#1e293b" stroke-width="1.6"/>
  </marker>
  <marker id="arrow-solid" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto">
    <path d="M0,1 L10,5 L0,9 Z" fill="#1e293b"/>
  </marker>
  <marker id="arrow-gen" markerWidth="14" markerHeight="14" refX="12" refY="7" orient="auto">
    <path d="M1,1 L13,7 L1,13 Z" fill="#ffffff" stroke="#1e293b" stroke-width="1.6"/>
  </marker>
  <marker id="comp-start" markerWidth="16" markerHeight="12" refX="1" refY="6" orient="auto">
    <path d="M1,6 L8,1 L15,6 L8,11 Z" fill="#1e293b" stroke="#1e293b" stroke-width="1.2"/>
  </marker>
  <marker id="agg-start" markerWidth="16" markerHeight="12" refX="1" refY="6" orient="auto">
    <path d="M1,6 L8,1 L15,6 L8,11 Z" fill="#ffffff" stroke="#1e293b" stroke-width="1.4"/>
  </marker>
  <filter id="card-shadow" x="-5%" y="-5%" width="110%" height="110%">
    <feDropShadow dx="1" dy="2" stdDeviation="2" flood-color="#0f172a" flood-opacity="0.08"/>
  </filter>
</defs>
"""

def wrap_html(svg_content, width, height):
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: #ffffff;
    font-family: 'Segoe UI', Arial, sans-serif;
    width: {width}px;
    height: {height}px;
    overflow: hidden;
  }}
  svg {{ display: block; }}
  text {{ font-family: 'Segoe UI', Arial, sans-serif; }}
  .mono {{ font-family: 'Consolas', 'Courier New', monospace; }}
</style>
</head>
<body>
{svg_content}
</body>
</html>"""

def draw_class_box(x, y, w, title, stereotype=None, attrs=None, methods=None, header_bg="#eef2f7"):
    attrs = attrs or []
    methods = methods or []
    line_h = 18
    pad_x = 10
    hdr_h = 44 if stereotype else 30
    attr_h = max(14, len(attrs) * line_h + 10) if (attrs or methods) else 16
    meth_h = max(14, len(methods) * line_h + 10) if methods else 0
    total_h = hdr_h + attr_h + meth_h

    parts = [f'<g filter="url(#card-shadow)">']
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{total_h}" rx="3" fill="#ffffff" stroke="#1e293b" stroke-width="1.5"/>')
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{hdr_h}" rx="3" fill="{header_bg}" stroke="#1e293b" stroke-width="1.5"/>')
    if stereotype:
        parts.append(f'<text x="{x + w/2}" y="{y + 16}" text-anchor="middle" font-size="11" font-style="italic" fill="#334155">{html.escape(stereotype)}</text>')
        parts.append(f'<text x="{x + w/2}" y="{y + 34}" text-anchor="middle" font-size="13.5" font-weight="700" fill="#0f172a">{html.escape(title)}</text>')
    else:
        parts.append(f'<text x="{x + w/2}" y="{y + 20}" text-anchor="middle" font-size="13.5" font-weight="700" fill="#0f172a">{html.escape(title)}</text>')

    # Attributes compartment
    cur_y = y + hdr_h
    for i, a in enumerate(attrs):
        ty = cur_y + 16 + i * line_h
        deco = 'text-decoration="underline"' if a.startswith("STATIC:") else ""
        text_val = a.replace("STATIC:", "")
        parts.append(f'<text x="{x + pad_x}" y="{ty}" font-size="11.5" fill="#1e293b" {deco}>{html.escape(text_val)}</text>')

    # Methods compartment
    if methods:
        sep_y = cur_y + attr_h
        parts.append(f'<line x1="{x}" y1="{sep_y}" x2="{x + w}" y2="{sep_y}" stroke="#1e293b" stroke-width="1.2"/>')
        for i, m in enumerate(methods):
            ty = sep_y + 16 + i * line_h
            deco = 'text-decoration="underline"' if m.startswith("STATIC:") else ""
            italic = 'font-style="italic"' if m.startswith("ABS:") else ""
            text_val = m.replace("STATIC:", "").replace("ABS:", "")
            parts.append(f'<text x="{x + pad_x}" y="{ty}" font-size="11.2" fill="#0f172a" {deco} {italic}>{html.escape(text_val)}</text>')

    parts.append('</g>')
    return "\n".join(parts), total_h


def build_domain_class_diagram():
    W, H = 1280, 920
    el = [f'<svg width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg">{SVG_DEFS}']
    el.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
    el.append('<text x="640" y="32" text-anchor="middle" font-size="17" font-weight="700" fill="#0f172a">Диаграмма классов доменной модели — «Университетская информационная система» (Шаги 1–4)</text>')

    # Top row: Employee (x=210, y=65), Faculty (x=660, y=65), University (x=1010, y=65)
    b_emp, h_emp = draw_class_box(
        180, 65, 290, "Employee", "{abstract}",
        ["+ ssNo : int", "+ name : String", "+ email : String", "STATIC:+ counter : int"],
        ["# Employee(ssNo, name, email)", "STATIC:+ GetTotalEmployeesCount() : int", "+ GetInfo() : String", "ABS:+ GetRole() : String"],
        "#e2e8f0"
    )
    b_fac, h_fac = draw_class_box(
        630, 75, 250, "Faculty", None,
        ["+ name : String", "+ dean : Employee"],
        ["+ Faculty(name, dean)", "+ SetDean(newDean) : void", "+ CreateInstitute(name, addr) : Institute", "+ PrintFacultyReport() : void"]
    )
    b_uni, h_uni = draw_class_box(
        980, 75, 255, "University", None,
        ["+ name : String"],
        ["+ University(name)", "+ AddFaculty(faculty) : void", "+ FindFaculty(name) : Faculty", "+ PrintStructure() : void"]
    )

    # Middle row: AdministrativeEmployee (x=30, y=355), ResearchAssociate (x=310, y=340), Institute (x=680, y=340), ProjectStatus (x=1030, y=350)
    b_adm, h_adm = draw_class_box(
        30, 355, 235, "AdministrativeEmployee", None,
        [],
        ["+ AdministrativeEmployee(...)", "+ GetRole() : String", "+ PerformAdminDuty(task) : void"]
    )
    b_ra, h_ra = draw_class_box(
        300, 340, 290, "ResearchAssociate", None,
        ["+ fieldOfStudy : String"],
        ["+ ResearchAssociate(...)", "+ GetRole() : String", "+ AttachToInstitute(inst) : void", "+ JoinProject(proj, hours) : Participation", "+ GetTotalProjectHours() : int"]
    )
    b_inst, h_inst = draw_class_box(
        690, 340, 260, "Institute", None,
        ["+ name : String", "+ address : String"],
        ["+ Institute(name, address)", "+ AddResearchAssociate(ra) : void", "+ FindAssociateBySsNo(ssNo) : RA"]
    )
    b_stat, h_stat = draw_class_box(
        1040, 345, 185, "ProjectStatus", "«enumeration»",
        ["Planned", "Active", "Completed", "Cancelled"],
        [],
        "#fef3c7"
    )

    # Bottom-mid row: Lecturer (x=320, y=600), Participation (x=660, y=580), Project (x=950, y=600)
    b_lect, h_lect = draw_class_box(
        320, 605, 255, "Lecturer", None,
        [],
        ["+ Lecturer(...)", "+ GetRole() : String", "+ AssignCourse(course) : void", "+ RemoveCourse(course) : void", "+ GetTeachingLoadHours() : float"]
    )
    b_part, h_part = draw_class_box(
        650, 565, 235, "Participation", None,
        ["+ hours : int"],
        ["+ Participation(ra, proj, hours)", "+ UpdateHours(newHours) : void"],
        "#f1f5f9"
    )
    b_proj, h_proj = draw_class_box(
        950, 625, 270, "Project", None,
        ["+ name : String", "+ start : Date", "+ end : Date", "+ status : ProjectStatus"],
        ["+ Project(name, start, end)", "+ AddParticipation(p) : void", "+ StartProject() : void", "+ CompleteProject() : void", "+ CancelProject() : void"]
    )

    # Bottom-left: Course (x=30, y=640)
    b_crs, h_crs = draw_class_box(
        30, 635, 220, "Course", None,
        ["+ id : int", "+ name : String", "+ hours : float"],
        ["+ Course(id, name, hours)", "+ AddLecturer(lect) : void", "+ GetLecturers() : List<Lecturer>"]
    )

    # Relations (draw lines BEFORE boxes or after with exact endpoints)
    lines = []
    # Employee 1 -- 0..1 Faculty (leads >)
    lines.append('<line x1="470" y1="145" x2="630" y2="145" stroke="#1e293b" stroke-width="1.6"/>')
    lines.append('<text x="480" y="138" font-size="11.5" fill="#0f172a">1</text>')
    lines.append('<text x="480" y="162" font-size="11.5" fill="#0f172a">+dean</text>')
    lines.append('<text x="530" y="138" font-size="12" font-weight="600" fill="#0f172a">leads ▶</text>')
    lines.append('<text x="600" y="138" font-size="11.5" fill="#0f172a">0..1</text>')

    # University 1 *-- 1..* Faculty
    lines.append('<line x1="980" y1="145" x2="880" y2="145" stroke="#1e293b" stroke-width="1.6" marker-start="url(#comp-start)"/>')
    lines.append('<text x="955" y="136" font-size="11.5" fill="#0f172a">1</text>')
    lines.append('<text x="890" y="136" font-size="11.5" fill="#0f172a">1..*</text>')

    # Faculty 1 *-- 1..* Institute
    lines.append('<line x1="780" y1="227" x2="780" y2="340" stroke="#1e293b" stroke-width="1.6" marker-start="url(#comp-start)"/>')
    lines.append('<text x="792" y="252" font-size="11.5" fill="#0f172a">1</text>')
    lines.append('<text x="792" y="330" font-size="11.5" fill="#0f172a">1..*</text>')

    # Employee <|-- AdministrativeEmployee & ResearchAssociate
    lines.append('<polyline points="145,355 145,295 270,295 270,235" fill="none" stroke="#1e293b" stroke-width="1.6" marker-end="url(#arrow-gen)"/>')
    lines.append('<polyline points="420,340 420,295 370,295 370,235" fill="none" stroke="#1e293b" stroke-width="1.6" marker-end="url(#arrow-gen)"/>')

    # ResearchAssociate <|-- Lecturer
    lines.append('<line x1="445" y1="605" x2="445" y2="516" stroke="#1e293b" stroke-width="1.6" marker-end="url(#arrow-gen)"/>')

    # Institute 1..* o-- 1..* ResearchAssociate
    lines.append('<line x1="690" y1="415" x2="590" y2="415" stroke="#1e293b" stroke-width="1.6" marker-start="url(#agg-start)"/>')
    lines.append('<text x="660" y="405" font-size="11.5" fill="#0f172a">1..*</text>')
    lines.append('<text x="600" y="405" font-size="11.5" fill="#0f172a">1..*</text>')

    # ResearchAssociate 1..* -- 0..* Project + dashed line to Participation
    lines.append('<line x1="590" y1="490" x2="950" y2="710" stroke="#1e293b" stroke-width="1.6"/>')
    lines.append('<text x="603" y="485" font-size="11.5" fill="#0f172a">1..*</text>')
    lines.append('<text x="915" y="685" font-size="11.5" fill="#0f172a">0..*</text>')
    # Midpoint of (590,490)-(950,710) is (770,600) -> connect dashed to Participation bottom or left (770,565+102)
    lines.append('<line x1="770" y1="600" x2="770" y2="667" stroke="#1e293b" stroke-width="1.4" stroke-dasharray="5,4"/>')

    # Project --> ProjectStatus
    lines.append('<line x1="1132" y1="625" x2="1132" y2="471" stroke="#1e293b" stroke-width="1.4" stroke-dasharray="5,4" marker-end="url(#arrow-open)"/>')

    # Lecturer 1..* -- 1..* Course (teaches)
    lines.append('<line x1="320" y1="705" x2="250" y2="705" stroke="#1e293b" stroke-width="1.6"/>')
    lines.append('<text x="292" y="696" font-size="11.5" fill="#0f172a">1..*</text>')
    lines.append('<text x="257" y="696" font-size="11.5" fill="#0f172a">1..*</text>')
    lines.append('<text x="260" y="725" font-size="11.5" font-weight="600" fill="#0f172a">◄ teaches</text>')

    el.extend(lines)
    el.extend([b_emp, b_fac, b_uni, b_adm, b_ra, b_inst, b_stat, b_lect, b_part, b_proj, b_crs])
    el.append('</svg>')
    return wrap_html("\n".join(el), W, H), W, H


def build_reverse_engineered_diagram():
    with open(os.path.join(MODELS_DIR, "reverse_engineered_summary.json"), "r", encoding="utf-8") as f:
        entities = {e["name"]: e for e in json.load(f)}

    W, H = 1540, 1080
    el = [f'<svg width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg">{SVG_DEFS}']
    el.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
    el.append('<text x="770" y="32" text-anchor="middle" font-size="17" font-weight="700" fill="#0f172a">Диаграмма классов (Обратный инженеринг C# кода из папки src/) — Шаг 7</text>')

    def fmt_cls(name, x, y, w, bg="#eef2f7"):
        e = entities[name]
        st = "{abstract}" if e["is_abstract"] else ("«enumeration»" if e["kind"] == "enum" else None)
        attrs = []
        for fld in e["fields"]:
            if e["kind"] == "enum":
                attrs.append(fld["name"])
            else:
                pref = "STATIC:" if fld["static"] else ""
                attrs.append(f"{pref}{fld['vis']} {fld['name']} : {fld['type']}")
        meths = []
        for m in e["methods"]:
            pref = "STATIC:" if m["static"] else ("ABS:" if m["abstract"] else "")
            ret = f" : {m['return_type']}" if m["return_type"] else ""
            p = m["params"]
            if len(p) > 30:
                p = p[:27] + "..."
            meths.append(f"{pref}{m['vis']} {m['name']}({p}){ret}")
        return draw_class_box(x, y, w, name, st, attrs, meths, bg)

    # Layout
    b_emp, _ = fmt_cls("Employee", 210, 60, 340, "#e2e8f0")
    b_fac, _ = fmt_cls("Faculty", 670, 65, 320)
    b_uni, _ = fmt_cls("University", 1110, 65, 320)

    b_adm, _ = fmt_cls("AdministrativeEmployee", 25, 365, 340)
    b_ra, _ = fmt_cls("ResearchAssociate", 390, 350, 355)
    b_inst, _ = fmt_cls("Institute", 805, 355, 335)
    b_stat, _ = fmt_cls("ProjectStatus", 1220, 360, 210, "#fef3c7")

    b_lect, _ = fmt_cls("Lecturer", 400, 665, 330)
    b_crs, _ = fmt_cls("Course", 25, 685, 305)
    b_part, _ = fmt_cls("Participation", 765, 575, 320, "#f1f5f9")
    b_proj, _ = fmt_cls("Project", 1140, 645, 335)
    b_prog, _ = fmt_cls("Program", 765, 795, 335, "#f8fafc")

    lines = [
        # Employee -- Faculty
        '<line x1="550" y1="145" x2="670" y2="145" stroke="#1e293b" stroke-width="1.6"/>',
        '<text x="560" y="137" font-size="11">1 (+dean)  leads ▶  0..1</text>',
        # University *-- Faculty
        '<line x1="1110" y1="145" x2="990" y2="145" stroke="#1e293b" stroke-width="1.6" marker-start="url(#comp-start)"/>',
        '<text x="1005" y="137" font-size="11">1..*               1</text>',
        # Faculty *-- Institute
        '<line x1="890" y1="258" x2="890" y2="355" stroke="#1e293b" stroke-width="1.6" marker-start="url(#comp-start)"/>',
        '<text x="900" y="282" font-size="11">1</text>',
        '<text x="900" y="344" font-size="11">1..*</text>',
        # Employee <|-- Adm & RA
        '<polyline points="195,365 195,305 320,305 320,275" fill="none" stroke="#1e293b" stroke-width="1.6" marker-end="url(#arrow-gen)"/>',
        '<polyline points="535,350 535,305 430,305 430,275" fill="none" stroke="#1e293b" stroke-width="1.6" marker-end="url(#arrow-gen)"/>',
        # RA <|-- Lecturer
        '<line x1="565" y1="665" x2="565" y2="594" stroke="#1e293b" stroke-width="1.6" marker-end="url(#arrow-gen)"/>',
        # Institute o-- RA
        '<line x1="805" y1="450" x2="745" y2="450" stroke="#1e293b" stroke-width="1.6" marker-start="url(#agg-start)"/>',
        # RA -- Project + Participation
        '<line x1="745" y1="535" x2="1140" y2="735" stroke="#1e293b" stroke-width="1.6"/>',
        '<line x1="940" y1="634" x2="940" y2="695" stroke="#1e293b" stroke-width="1.4" stroke-dasharray="5,4"/>',
        # Project --> ProjectStatus
        '<line x1="1325" y1="645" x2="1325" y2="486" stroke="#1e293b" stroke-width="1.4" stroke-dasharray="5,4" marker-end="url(#arrow-open)"/>',
        # Lecturer -- Course
        '<line x1="400" y1="765" x2="330" y2="765" stroke="#1e293b" stroke-width="1.6"/>',
        '<text x="338" y="756" font-size="11">teaches</text>',
        # Program uses University
        '<polyline points="1100,895 1495,895 1495,145 1430,145" fill="none" stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="4,4" marker-end="url(#arrow-open)"/>',
    ]

    el.extend(lines)
    el.extend([b_emp, b_fac, b_uni, b_adm, b_ra, b_inst, b_stat, b_lect, b_crs, b_part, b_proj, b_prog])
    el.append('</svg>')
    return wrap_html("\n".join(el), W, H), W, H


def draw_actor(x, y, label):
    parts = [
        f'<circle cx="{x}" cy="{y}" r="14" fill="#ffffff" stroke="#1e293b" stroke-width="2"/>',
        f'<line x1="{x}" y1="{y+14}" x2="{x}" y2="{y+46}" stroke="#1e293b" stroke-width="2"/>',
        f'<line x1="{x-20}" y1="{y+26}" x2="{x+20}" y2="{y+26}" stroke="#1e293b" stroke-width="2"/>',
        f'<line x1="{x}" y1="{y+46}" x2="{x-16}" y2="{y+70}" stroke="#1e293b" stroke-width="2"/>',
        f'<line x1="{x}" y1="{y+46}" x2="{x+16}" y2="{y+70}" stroke="#1e293b" stroke-width="2"/>',
        f'<text x="{x}" y="{y+90}" text-anchor="middle" font-size="12.5" font-weight="600" fill="#0f172a">{html.escape(label)}</text>'
    ]
    return "\n".join(parts)


def draw_usecase(cx, cy, rx, ry, line1, line2=""):
    parts = [
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#f8fafc" stroke="#1e293b" stroke-width="1.6" filter="url(#card-shadow)"/>'
    ]
    if line2:
        parts.append(f'<text x="{cx}" y="{cy-4}" text-anchor="middle" font-size="12" font-weight="600" fill="#0f172a">{html.escape(line1)}</text>')
        parts.append(f'<text x="{cx}" y="{cy+13}" text-anchor="middle" font-size="12" font-weight="600" fill="#0f172a">{html.escape(line2)}</text>')
    else:
        parts.append(f'<text x="{cx}" y="{cy+4}" text-anchor="middle" font-size="12" font-weight="600" fill="#0f172a">{html.escape(line1)}</text>')
    return "\n".join(parts)


def build_use_case_diagram():
    W, H = 1120, 740
    el = [f'<svg width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg">{SVG_DEFS}']
    el.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
    el.append('<text x="560" y="32" text-anchor="middle" font-size="17" font-weight="700" fill="#0f172a">Диаграмма прецедентов (Use Case Diagram) — Шаг 8</text>')

    # Single System Boundary
    el.append('<rect x="270" y="55" width="580" height="655" rx="6" fill="#ffffff" stroke="#1e293b" stroke-width="2"/>')
    el.append('<text x="560" y="80" text-anchor="middle" font-size="14" font-weight="700" fill="#1e3a8a">Университетская информационная система</text>')

    # Actors on Left
    el.append(draw_actor(110, 140, "Администратор (Деканат)"))
    el.append(draw_actor(110, 440, "Декан факультета"))

    # Actors on Right (Lecturer generalizes ResearchAssociate)
    el.append(draw_actor(1005, 240, "Научный сотрудник"))
    el.append(draw_actor(1005, 520, "Преподаватель"))
    el.append('<line x1="1005" y1="500" x2="1005" y2="345" stroke="#1e293b" stroke-width="1.6" marker-end="url(#arrow-gen)"/>')

    # Use Cases inside system boundary
    ucs = [
        (560, 140, 210, 32, "UC1: Управление структурой", "университета (факультеты, кафедры)"),
        (560, 225, 210, 32, "UC2: Учет научно-педагогических", "сотрудников (Employee.counter)"),
        (560, 310, 210, 32, "UC3: Прикрепление научного", "сотрудника к кафедре"),
        (560, 395, 210, 32, "UC4: Управление жизненным циклом", "научного проекта"),
        (560, 480, 210, 32, "UC5: Назначение научного", "сотрудника на проект"),
        (560, 565, 210, 32, "UC6: Назначение преподавателя", "на учебный курс"),
        (560, 650, 210, 32, "UC7: Формирование отчета по", "кафедре, проектам и нагрузке"),
    ]

    # Associations
    # Admin -> UC1, UC2, UC3, UC4
    for cy in [140, 225, 310, 395]:
        el.append(f'<line x1="145" y1="168" x2="350" y2="{cy}" stroke="#334155" stroke-width="1.5"/>')
    # Dean -> UC3, UC5, UC6, UC7
    for cy in [310, 480, 565, 650]:
        el.append(f'<line x1="145" y1="470" x2="350" y2="{cy}" stroke="#334155" stroke-width="1.5"/>')
    # RA -> UC5, UC7
    for cy in [480, 650]:
        el.append(f'<line x1="970" y1="268" x2="770" y2="{cy}" stroke="#334155" stroke-width="1.5"/>')
    # Lecturer -> UC6
    el.append('<line x1="970" y1="555" x2="770" y2="565" stroke="#334155" stroke-width="1.5"/>')

    for cx, cy, rx, ry, l1, l2 in ucs:
        el.append(draw_usecase(cx, cy, rx, ry, l1, l2))

    el.append('</svg>')
    return wrap_html("\n".join(el), W, H), W, H


def draw_sequence_diagram(title, participants, messages, height=700):
    W = max(1100, 140 + len(participants) * 185)
    H = height
    el = [f'<svg width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg">{SVG_DEFS}']
    el.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
    el.append(f'<text x="{W/2}" y="30" text-anchor="middle" font-size="16" font-weight="700" fill="#0f172a">{html.escape(title)}</text>')

    xs = {}
    start_x = 110
    step_x = (W - 220) / (len(participants) - 1)
    top_y = 65
    btm_y = H - 35

    for idx, (pid, label, is_actor) in enumerate(participants):
        cx = start_x + idx * step_x
        xs[pid] = cx
        if is_actor:
            el.append(f'<circle cx="{cx}" cy="{top_y+12}" r="10" fill="#fff" stroke="#1e293b" stroke-width="1.6"/>')
            el.append(f'<line x1="{cx}" y1="{top_y+22}" x2="{cx}" y2="{top_y+40}" stroke="#1e293b" stroke-width="1.6"/>')
            el.append(f'<line x1="{cx-14}" y1="{top_y+30}" x2="{cx+14}" y2="{top_y+30}" stroke="#1e293b" stroke-width="1.6"/>')
            el.append(f'<line x1="{cx}" y1="{top_y+40}" x2="{cx-11}" y2="{top_y+54}" stroke="#1e293b" stroke-width="1.6"/>')
            el.append(f'<line x1="{cx}" y1="{top_y+40}" x2="{cx+11}" y2="{top_y+54}" stroke="#1e293b" stroke-width="1.6"/>')
            el.append(f'<text x="{cx}" y="{top_y+70}" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0f172a">{html.escape(label)}</text>')
            line_start = top_y + 78
        else:
            bw = 148
            el.append(f'<rect x="{cx - bw/2}" y="{top_y+10}" width="{bw}" height="38" rx="3" fill="#eef2f7" stroke="#1e293b" stroke-width="1.5"/>')
            el.append(f'<text x="{cx}" y="{top_y+33}" text-anchor="middle" font-size="12" font-weight="700" text-decoration="underline" fill="#0f172a">{html.escape(label)}</text>')
            line_start = top_y + 48
        el.append(f'<line x1="{cx}" y1="{line_start}" x2="{cx}" y2="{btm_y}" stroke="#64748b" stroke-width="1.4" stroke-dasharray="6,5"/>')

    # Messages
    cur_y = 175
    msg_step = (H - 230) / max(1, len(messages))
    call_num = 0
    for i, (frm, to, text, style) in enumerate(messages, start=1):
        y = cur_y + (i - 1) * msg_step
        x1 = xs[frm]
        x2 = xs[to]
        if style == "call":
            call_num += 1
            el.append(f'<rect x="{x2-5}" y="{y-4}" width="10" height="{msg_step*0.65}" fill="#dbeafe" stroke="#1e293b" stroke-width="1.2"/>')
            el.append(f'<line x1="{x1}" y1="{y}" x2="{x2 - (6 if x2>x1 else -6)}" y2="{y}" stroke="#1e293b" stroke-width="1.6" marker-end="url(#arrow-solid)"/>')
            lx = (x1 + x2) / 2
            el.append(f'<rect x="{lx-105}" y="{y-19}" width="210" height="16" fill="#ffffff" opacity="0.95"/>')
            el.append(f'<text x="{lx}" y="{y-7}" text-anchor="middle" font-size="11" font-weight="600" fill="#0f172a">{call_num}. {html.escape(text)}</text>')
        elif style == "create":
            call_num += 1
            el.append(f'<line x1="{x1}" y1="{y}" x2="{x2 - 6}" y2="{y}" stroke="#1e293b" stroke-width="1.5" stroke-dasharray="5,4" marker-end="url(#arrow-open)"/>')
            lx = (x1 + x2) / 2
            el.append(f'<rect x="{lx-115}" y="{y-19}" width="230" height="16" fill="#ffffff" opacity="0.95"/>')
            el.append(f'<text x="{lx}" y="{y-7}" text-anchor="middle" font-size="11" font-style="italic" fill="#1e3a8a">{call_num}. «create» {html.escape(text)}</text>')
        elif style == "return":
            el.append(f'<line x1="{x1}" y1="{y}" x2="{x2 + (6 if x2<x1 else -6)}" y2="{y}" stroke="#475569" stroke-width="1.4" stroke-dasharray="5,4" marker-end="url(#arrow-open)"/>')
            lx = (x1 + x2) / 2
            el.append(f'<rect x="{lx-70}" y="{y-17}" width="140" height="14" fill="#ffffff" opacity="0.95"/>')
            el.append(f'<text x="{lx}" y="{y-6}" text-anchor="middle" font-size="10.5" fill="#475569">{html.escape(text)}</text>')

    el.append('</svg>')
    return wrap_html("\n".join(el), W, H), W, H


def build_state_machine_diagram():
    W, H = 1040, 560
    el = [f'<svg width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg">{SVG_DEFS}']
    el.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
    el.append('<text x="520" y="32" text-anchor="middle" font-size="16" font-weight="700" fill="#0f172a">Диаграмма состояний (State Machine) — UC4: Жизненный цикл объекта Project</text>')

    def state_box(x, y, w, h, name, sub=""):
        parts = [
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#f8fafc" stroke="#1e293b" stroke-width="1.8" filter="url(#card-shadow)"/>',
            f'<line x1="{x}" y1="{y+30}" x2="{x+w}" y2="{y+30}" stroke="#1e293b" stroke-width="1.2"/>',
            f'<text x="{x+w/2}" y="{y+20}" text-anchor="middle" font-size="13" font-weight="700" fill="#0f172a">{html.escape(name)}</text>',
        ]
        if sub:
            parts.append(f'<text x="{x+w/2}" y="{y+50}" text-anchor="middle" font-size="11" fill="#334155">{html.escape(sub)}</text>')
        return "\n".join(parts)

    # Initial node
    el.append('<circle cx="70" cy="180" r="12" fill="#0f172a"/>')
    el.append('<line x1="82" y1="180" x2="180" y2="180" stroke="#1e293b" stroke-width="1.6" marker-end="url(#arrow-open)"/>')
    el.append('<text x="131" y="168" text-anchor="middle" font-size="10.5" fill="#1e293b">Project(...)</text>')

    # States
    el.append(state_box(180, 145, 200, 70, "Planned (Запланирован)", "status = ProjectStatus.Planned"))
    el.append(state_box(540, 145, 220, 70, "Active (Активен)", "status = ProjectStatus.Active"))
    el.append(state_box(540, 355, 220, 70, "Completed (Завершен)", "status = ProjectStatus.Completed"))
    el.append(state_box(180, 355, 200, 70, "Cancelled (Отменен)", "status = ProjectStatus.Cancelled"))

    # Planned -> Active
    el.append('<line x1="380" y1="180" x2="540" y2="180" stroke="#1e293b" stroke-width="1.6" marker-end="url(#arrow-open)"/>')
    el.append('<text x="460" y="160" text-anchor="middle" font-size="11" font-weight="600" fill="#0f172a">StartProject()</text>')
    el.append('<text x="460" y="174" text-anchor="middle" font-size="10" fill="#475569">[participations.Count > 0]</text>')

    # Self transition on Active
    el.append('<path d="M 600,145 C 600,90 700,90 700,145" fill="none" stroke="#1e293b" stroke-width="1.5" marker-end="url(#arrow-open)"/>')
    el.append('<text x="650" y="84" text-anchor="middle" font-size="11" font-weight="600" fill="#0f172a">AddParticipation(part) / JoinProject(proj, hours)</text>')

    # Active -> Completed
    el.append('<line x1="650" y1="215" x2="650" y2="355" stroke="#1e293b" stroke-width="1.6" marker-end="url(#arrow-open)"/>')
    el.append('<text x="660" y="290" font-size="11" font-weight="600" fill="#0f172a">CompleteProject()</text>')

    # Planned -> Cancelled
    el.append('<line x1="280" y1="215" x2="280" y2="355" stroke="#1e293b" stroke-width="1.6" marker-end="url(#arrow-open)"/>')
    el.append('<text x="270" y="290" text-anchor="end" font-size="11" font-weight="600" fill="#0f172a">CancelProject()</text>')

    # Active -> Cancelled
    el.append('<line x1="540" y1="205" x2="380" y2="365" stroke="#1e293b" stroke-width="1.6" marker-end="url(#arrow-open)"/>')
    el.append('<rect x="415" y="274" width="96" height="18" fill="#ffffff" opacity="0.95"/>')
    el.append('<text x="463" y="287" text-anchor="middle" font-size="11" font-weight="600" fill="#0f172a">CancelProject()</text>')

    # Final nodes
    el.append('<circle cx="460" cy="495" r="14" fill="#ffffff" stroke="#0f172a" stroke-width="2"/>')
    el.append('<circle cx="460" cy="495" r="9" fill="#0f172a"/>')
    el.append('<polyline points="280,425 280,495 446,495" fill="none" stroke="#1e293b" stroke-width="1.6" marker-end="url(#arrow-open)"/>')
    el.append('<polyline points="650,425 650,495 474,495" fill="none" stroke="#1e293b" stroke-width="1.6" marker-end="url(#arrow-open)"/>')

    el.append('</svg>')
    return wrap_html("\n".join(el), W, H), W, H


def build_activity_diagram():
    W, H = 980, 760
    el = [f'<svg width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg">{SVG_DEFS}']
    el.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
    el.append('<text x="490" y="30" text-anchor="middle" font-size="16" font-weight="700" fill="#0f172a">Диаграмма активностей (Activity Diagram) — UC3 &amp; UC5: Регистрация НПС и назначение нагрузки</text>')

    # Swimlanes
    el.append('<rect x="40" y="55" width="440" height="675" fill="#f8fafc" stroke="#1e293b" stroke-width="1.5"/>')
    el.append('<rect x="480" y="55" width="460" height="675" fill="#ffffff" stroke="#1e293b" stroke-width="1.5"/>')
    el.append('<line x1="40" y1="90" x2="940" y2="90" stroke="#1e293b" stroke-width="1.5"/>')
    el.append('<text x="260" y="78" text-anchor="middle" font-size="13" font-weight="700" fill="#1e3a8a">Администратор (Деканат)</text>')
    el.append('<text x="710" y="78" text-anchor="middle" font-size="13" font-weight="700" fill="#1e3a8a">Университетская информационная система</text>')

    def act(cx, cy, w, h, txt):
        return f'<rect x="{cx-w/2}" y="{cy-h/2}" width="{w}" height="{h}" rx="12" fill="#eef2f7" stroke="#1e293b" stroke-width="1.5" filter="url(#card-shadow)"/><text x="{cx}" y="{cy+4}" text-anchor="middle" font-size="11.5" font-weight="600" fill="#0f172a">{html.escape(txt)}</text>'

    def diamond(cx, cy, r=18):
        return f'<polygon points="{cx},{cy-r} {cx+r},{cy} {cx},{cy+r} {cx-r},{cy}" fill="#fef3c7" stroke="#1e293b" stroke-width="1.6"/>'

    # Start -> Input
    el.append('<circle cx="260" cy="120" r="10" fill="#0f172a"/>')
    el.append('<line x1="260" y1="130" x2="260" y2="155" stroke="#1e293b" stroke-width="1.5" marker-end="url(#arrow-open)"/>')
    el.append(act(260, 178, 350, 44, "Ввод данных сотрудника (ssNo, name, email, fieldOfStudy)"))

    # Decision: Lecturer?
    el.append('<line x1="435" y1="178" x2="692" y2="178" stroke="#1e293b" stroke-width="1.5" marker-end="url(#arrow-open)"/>')
    el.append(diamond(710, 178))
    el.append('<text x="710" y="152" text-anchor="middle" font-size="10.5" fill="#475569">[Преподаватель?]</text>')

    # Yes -> Lecturer, No -> ResearchAssociate
    el.append('<polyline points="692,178 605,178 605,235" fill="none" stroke="#1e293b" stroke-width="1.5" marker-end="url(#arrow-open)"/>')
    el.append('<text x="640" y="170" font-size="10.5" fill="#0f172a">[да]</text>')
    el.append('<polyline points="728,178 825,178 825,235" fill="none" stroke="#1e293b" stroke-width="1.5" marker-end="url(#arrow-open)"/>')
    el.append('<text x="775" y="170" font-size="10.5" fill="#0f172a">[нет]</text>')

    el.append(act(605, 257, 170, 42, "new Lecturer(...)"))
    el.append(act(825, 257, 185, 42, "new ResearchAssociate(...)"))

    # Merge
    el.append('<polyline points="605,278 605,315 710,315 710,340" fill="none" stroke="#1e293b" stroke-width="1.5"/>')
    el.append('<polyline points="825,278 825,315 710,315 710,340" fill="none" stroke="#1e293b" stroke-width="1.5" marker-end="url(#arrow-open)"/>')

    # AttachToInstitute
    el.append(act(710, 362, 300, 42, "AttachToInstitute(institute) + AddResearchAssociate"))
    el.append('<line x1="710" y1="383" x2="710" y2="412" stroke="#1e293b" stroke-width="1.5" marker-end="url(#arrow-open)"/>')

    # Decision: Assign Course?
    el.append(diamond(710, 430))
    el.append('<text x="710" y="468" text-anchor="middle" font-size="10.5" fill="#475569">[Назначить курс?]</text>')
    el.append('<polyline points="692,430 600,430 600,475" fill="none" stroke="#1e293b" stroke-width="1.5" marker-end="url(#arrow-open)"/>')
    el.append('<text x="640" y="423" font-size="10.5" fill="#0f172a">[да]</text>')
    el.append(act(600, 496, 185, 40, "AssignCourse(course)"))
    el.append('<polyline points="600,516 600,545 710,545" fill="none" stroke="#1e293b" stroke-width="1.5"/>')
    el.append('<polyline points="728,430 820,430 820,545 710,545" fill="none" stroke="#1e293b" stroke-width="1.5"/>')
    el.append('<text x="770" y="423" font-size="10.5" fill="#0f172a">[нет]</text>')

    # Back to Admin: choose Project and hours
    el.append('<line x1="710" y1="545" x2="435" y2="545" stroke="#1e293b" stroke-width="1.5" marker-end="url(#arrow-open)"/>')
    el.append(act(260, 545, 350, 42, "Выбор проекта Project и часов участия (hours)"))
    el.append('<polyline points="260,566 260,615 560,615" fill="none" stroke="#1e293b" stroke-width="1.5" marker-end="url(#arrow-open)"/>')

    # JoinProject + StartProject + PrintStructure
    el.append(act(710, 615, 300, 42, "JoinProject(project, hours) & StartProject()"))
    el.append('<line x1="710" y1="636" x2="710" y2="660" stroke="#1e293b" stroke-width="1.5" marker-end="url(#arrow-open)"/>')
    el.append(act(710, 680, 300, 38, "PrintStructure() / PrintFacultyReport()"))
    el.append('<line x1="560" y1="680" x2="420" y2="680" stroke="#1e293b" stroke-width="1.5" marker-end="url(#arrow-open)"/>')

    # Final node
    el.append('<circle cx="406" cy="680" r="13" fill="#ffffff" stroke="#0f172a" stroke-width="2"/>')
    el.append('<circle cx="406" cy="680" r="8" fill="#0f172a"/>')

    el.append('</svg>')
    return wrap_html("\n".join(el), W, H), W, H


def capture_terminal_screenshot(page):
    # Actually run csc.exe and UniversityInfoSystem.exe --demo to get verbatim real output
    cmd_compile = r'& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /utf8output /out:bin\UniversityInfoSystem.exe src\*.cs'
    proc_c = subprocess.run(["powershell", "-NoProfile", "-Command", f'Set-Location "{BASE_DIR}"; {cmd_compile}'], capture_output=True, text=True, encoding="utf-8")
    proc_r = subprocess.run([os.path.join(BASE_DIR, "bin", "UniversityInfoSystem.exe"), "--demo"], capture_output=True, text=True, encoding="utf-8")

    terminal_text = (
        f"PS D:\\projects\\vuz\\mispis\\10lab> csc /nologo /utf8output /out:bin\\UniversityInfoSystem.exe src\\*.cs\n"
        f"{proc_c.stdout}"
        f"PS D:\\projects\\vuz\\mispis\\10lab> .\\bin\\UniversityInfoSystem.exe --demo\n"
        f"{proc_r.stdout}"
    ).strip()

    W, H = 1180, 820
    html_term = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body {{
    margin: 0;
    padding: 20px;
    background: #1e293b;
    font-family: 'Segoe UI', sans-serif;
  }}
  .window {{
    background: #0c0c0c;
    border-radius: 10px;
    border: 1px solid #334155;
    box-shadow: 0 20px 40px rgba(0,0,0,0.5);
    overflow: hidden;
  }}
  .titlebar {{
    background: #1f2937;
    padding: 10px 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    color: #e2e8f0;
    font-size: 13px;
  }}
  .dots {{ display: flex; gap: 8px; }}
  .dot {{ width: 12px; height: 12px; border-radius: 50%; }}
  .red {{ background: #ef4444; }}
  .yellow {{ background: #f59e0b; }}
  .green {{ background: #10b981; }}
  pre {{
    margin: 0;
    padding: 18px 20px;
    color: #e5e7eb;
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 13px;
    line-height: 1.42;
    white-space: pre-wrap;
  }}
</style>
</head>
<body>
  <div class="window">
    <div class="titlebar">
      <div class="dots"><div class="dot red"></div><div class="dot yellow"></div><div class="dot green"></div></div>
      <div>Windows PowerShell — UniversityInfoSystem.exe (Компиляция и выполнение)</div>
      <div style="width:48px;"></div>
    </div>
    <pre>{html.escape(terminal_text)}</pre>
  </div>
</body>
</html>"""

    page.set_viewport_size({"width": W, "height": H})
    page.set_content(html_term)
    box_h = page.evaluate("document.body.scrollHeight")
    page.set_viewport_size({"width": W, "height": box_h})
    page.screenshot(path=os.path.join(SCR_DIR, "compile_and_run.png"), full_page=True)
    print("Saved screenshots/compile_and_run.png")


def main():
    jobs = [
        ("01_class_diagram_domain", build_domain_class_diagram()),
        ("02_class_diagram_reverse_engineered", build_reverse_engineered_diagram()),
        ("03_use_case_diagram", build_use_case_diagram()),
        ("04_sequence_diagram_project", draw_sequence_diagram(
            "Диаграмма последовательностей (Sequence) — UC5: Назначение научного сотрудника на проект",
            [
                ("admin", "admin: AdministrativeEmployee", True),
                ("u", "u: University", False),
                ("f", "f: Faculty", False),
                ("inst", "inst: Institute", False),
                ("ra", "ra: ResearchAssociate", False),
                ("proj", "proj: Project", False),
                ("part", "part: Participation", False),
            ],
            [
                ("admin", "u", "FindFaculty(facultyName)", "call"),
                ("u", "admin", "return f", "return"),
                ("admin", "f", "GetInstitutes()", "call"),
                ("f", "admin", "return institutes", "return"),
                ("admin", "inst", "FindAssociateBySsNo(ssNo)", "call"),
                ("inst", "admin", "return ra", "return"),
                ("admin", "ra", "JoinProject(proj, hours)", "call"),
                ("ra", "part", "Participation(ra, proj, hours)", "create"),
                ("ra", "proj", "AddParticipation(part)", "call"),
                ("ra", "admin", "return part", "return"),
                ("admin", "proj", "StartProject()", "call"),
                ("admin", "ra", "GetTotalProjectHours()", "call"),
                ("ra", "admin", "return totalHours", "return"),
            ],
            height=740
        )),
        ("05_sequence_diagram_course", draw_sequence_diagram(
            "Диаграмма последовательностей (Sequence) — UC6 & UC7: Назначение курса и отчет факультета",
            [
                ("dean", "dean: Employee", True),
                ("f", "f: Faculty", False),
                ("lect", "lect: Lecturer", False),
                ("course", "course: Course", False),
            ],
            [
                ("dean", "lect", "AssignCourse(course)", "call"),
                ("lect", "course", "AddLecturer(lect)", "call"),
                ("course", "lect", "void", "return"),
                ("lect", "dean", "void", "return"),
                ("dean", "lect", "GetTeachingLoadHours()", "call"),
                ("lect", "dean", "return weeklyHours", "return"),
                ("dean", "f", "PrintFacultyReport()", "call"),
                ("f", "dean", "report output", "return"),
            ],
            height=580
        )),
        ("06_state_machine_project", build_state_machine_diagram()),
        ("07_activity_diagram", build_activity_diagram()),
    ]

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
        page = browser.new_page(device_scale_factor=2)

        for name, (html_str, w, h) in jobs:
            page.set_viewport_size({"width": w, "height": h})
            page.set_content(html_str)
            png_path = os.path.join(DIAG_DIR, f"{name}.png")
            svg_path = os.path.join(DIAG_DIR, f"{name}.svg")
            page.screenshot(path=png_path)
            svg_code = page.evaluate("document.querySelector('svg').outerHTML")
            with open(svg_path, "w", encoding="utf-8") as f:
                f.write(svg_code)
            print(f"Rendered {name}.png & {name}.svg ({w}x{h})")

        capture_terminal_screenshot(page)
        browser.close()

if __name__ == "__main__":
    main()
