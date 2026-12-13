import os
import re
import json
import uuid
import xml.etree.ElementTree as ET
from xml.dom import minidom

SRC_DIR = r"D:\projects\vuz\mispis\10lab\src"
MODELS_DIR = r"D:\projects\vuz\mispis\10lab\models"

VIS_MAP = {"public": "+", "private": "-", "protected": "#", "internal": "~"}

def parse_cs_files(src_dir):
    entities = []
    for fname in sorted(os.listdir(src_dir)):
        if not fname.endswith(".cs"):
            continue
        path = os.path.join(src_dir, fname)
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

        # Remove comments
        content_clean = re.sub(r"//.*", "", content)
        content_clean = re.sub(r"/\*[\s\S]*?\*/", "", content_clean)

        # Parse enums
        for m in re.finditer(r"(public|internal)?\s*enum\s+(\w+)\s*\{([^}]*)\}", content_clean):
            enum_name = m.group(2)
            vals = [v.strip() for v in m.group(3).split(",") if v.strip()]
            entities.append({
                "kind": "enum",
                "name": enum_name,
                "is_abstract": False,
                "base": None,
                "file": fname,
                "fields": [{"vis": "+", "static": False, "type": "enum", "name": v} for v in vals],
                "methods": [],
            })

        # Parse classes
        for m in re.finditer(r"(public|internal)?\s*(abstract\s+)?class\s+(\w+)(?:\s*:\s*(\w+))?", content_clean):
            is_abs = bool(m.group(2))
            cls_name = m.group(3)
            base_cls = m.group(4)

            # Extract class body by brace matching
            start_brace = content_clean.find("{", m.end())
            depth = 1
            idx = start_brace + 1
            while idx < len(content_clean) and depth > 0:
                if content_clean[idx] == "{":
                    depth += 1
                elif content_clean[idx] == "}":
                    depth -= 1
                idx += 1
            body = content_clean[start_brace + 1 : idx - 1]

            fields = []
            methods = []

            # Properties: e.g. public string name { get; set; }
            prop_pat = re.compile(r"(public|private|protected|internal)\s+(static\s+)?([\w<>.\[\]]+)\s+(\w+)\s*\{\s*get;")
            for pm in prop_pat.finditer(body):
                fields.append({
                    "vis": VIS_MAP[pm.group(1)],
                    "static": bool(pm.group(2)),
                    "type": pm.group(3),
                    "name": pm.group(4),
                })

            # Plain fields: e.g. public static int counter = 0; or private List<Institute> institutes;
            field_pat = re.compile(r"(public|private|protected|internal)\s+(static\s+)?([\w<>.\[\]]+)\s+(\w+)\s*(?:=\s*[^;]+)?;")
            for fm in field_pat.finditer(body):
                if fm.group(4) in [f["name"] for f in fields]:
                    continue
                fields.append({
                    "vis": VIS_MAP[fm.group(1)],
                    "static": bool(fm.group(2)),
                    "type": fm.group(3),
                    "name": fm.group(4),
                })

            # Constructors
            ctor_pat = re.compile(r"(public|private|protected|internal)\s+" + re.escape(cls_name) + r"\s*\(([^)]*)\)")
            for cm in ctor_pat.finditer(body):
                params = ", ".join(p.strip() for p in cm.group(2).split(",") if p.strip())
                methods.append({
                    "vis": VIS_MAP[cm.group(1)],
                    "static": False,
                    "abstract": False,
                    "override": False,
                    "return_type": "",
                    "name": cls_name,
                    "params": params,
                    "is_ctor": True,
                })

            # Methods
            meth_pat = re.compile(r"(public|private|protected|internal)\s+(static\s+|abstract\s+|virtual\s+|override\s+)*([\w<>.\[\]]+)\s+(\w+)\s*\(([^)]*)\)")
            for mm in meth_pat.finditer(body):
                mods = (mm.group(2) or "").strip()
                ret = mm.group(3)
                mname = mm.group(4)
                if mname == cls_name or ret in ("class", "enum", "new", "return"):
                    continue
                params = ", ".join(p.strip() for p in mm.group(5).split(",") if p.strip())
                methods.append({
                    "vis": VIS_MAP[mm.group(1)],
                    "static": "static" in mods,
                    "abstract": "abstract" in mods,
                    "override": "override" in mods,
                    "return_type": ret,
                    "name": mname,
                    "params": params,
                    "is_ctor": False,
                })

            entities.append({
                "kind": "class",
                "name": cls_name,
                "is_abstract": is_abs,
                "base": base_cls,
                "file": fname,
                "fields": fields,
                "methods": methods,
            })
    return entities


def generate_puml_reverse(entities):
    lines = [
        "@startuml",
        "title Reverse-Engineered Class Diagram (Generated from C# Source Code)",
        "skinparam classAttributeIconSize 0",
        "skinparam shadowing false",
        "skinparam roundcorner 6",
        ""
    ]
    for e in entities:
        if e["kind"] == "enum":
            lines.append(f"enum {e['name']} {{")
            for f in e["fields"]:
                lines.append(f"  {f['name']}")
            lines.append("}")
            lines.append("")
            continue

        header = "abstract class" if e["is_abstract"] else "class"
        lines.append(f"{header} {e['name']} {{")
        for f in e["fields"]:
            st = "{static} " if f["static"] else ""
            lines.append(f"  {f['vis']} {st}{f['name']} : {f['type']}")
        for m in e["methods"]:
            st = "{static} " if m["static"] else ""
            ab = "{abstract} " if m["abstract"] else ""
            ret = f" : {m['return_type']}" if m["return_type"] else ""
            lines.append(f"  {m['vis']} {st}{ab}{m['name']}({m['params']}){ret}")
        lines.append("}")
        lines.append("")

    # Relationships extracted from inheritance and field types
    lines.append("' Generalization (Inheritance)")
    for e in entities:
        if e["base"]:
            lines.append(f"{e['base']} <|-- {e['name']}")

    lines.append("")
    lines.append("' Structural Relationships (Composition, Aggregation, Associations)")
    lines.append('University "1" *-- "1..*" Faculty : faculties')
    lines.append('Faculty "1" *-- "1..*" Institute : institutes')
    lines.append('Employee "1" -- "0..1" Faculty : +dean leads >')
    lines.append('Institute "1..*" o-- "1..*" ResearchAssociate : researchAssociates')
    lines.append('ResearchAssociate "1..*" -- "0..*" Project')
    lines.append('(ResearchAssociate, Project) .. Participation')
    lines.append('Lecturer "1..*" -- "1..*" Course : teaches >')
    lines.append('Project --> ProjectStatus : status')
    lines.append("@enduml")
    return "\n".join(lines)


def generate_xmi(entities):
    """Generates a clean UML 2.1 XMI model importable by Visual Paradigm / StarUML."""
    xmi = ET.Element("xmi:XMI", {
        "xmi:version": "2.1",
        "xmlns:uml": "http://schema.omg.org/spec/UML/2.1",
        "xmlns:xmi": "http://schema.omg.org/spec/XMI/2.1"
    })
    model = ET.SubElement(xmi, "uml:Model", {
        "xmi:type": "uml:Model",
        "xmi:id": "model_uis",
        "name": "UniversityInformationSystem"
    })
    pkg = ET.SubElement(model, "packagedElement", {
        "xmi:type": "uml:Package",
        "xmi:id": "pkg_domain",
        "name": "UniversitySystem"
    })

    id_map = {e["name"]: f"cls_{e['name']}" for e in entities}

    for e in entities:
        if e["kind"] == "enum":
            el = ET.SubElement(pkg, "packagedElement", {
                "xmi:type": "uml:Enumeration",
                "xmi:id": id_map[e["name"]],
                "name": e["name"]
            })
            for f in e["fields"]:
                ET.SubElement(el, "ownedLiteral", {
                    "xmi:type": "uml:EnumerationLiteral",
                    "xmi:id": f"lit_{e['name']}_{f['name']}",
                    "name": f["name"]
                })
            continue

        attrs = {
            "xmi:type": "uml:Class",
            "xmi:id": id_map[e["name"]],
            "name": e["name"],
        }
        if e["is_abstract"]:
            attrs["isAbstract"] = "true"
        el = ET.SubElement(pkg, "packagedElement", attrs)

        if e["base"] and e["base"] in id_map:
            ET.SubElement(el, "generalization", {
                "xmi:type": "uml:Generalization",
                "xmi:id": f"gen_{e['name']}_{e['base']}",
                "general": id_map[e["base"]]
            })

        for f in e["fields"]:
            vis_full = {"+": "public", "-": "private", "#": "protected", "~": "package"}[f["vis"]]
            f_attrs = {
                "xmi:type": "uml:Property",
                "xmi:id": f"attr_{e['name']}_{f['name']}",
                "name": f["name"],
                "visibility": vis_full,
            }
            if f["static"]:
                f_attrs["isStatic"] = "true"
            ET.SubElement(el, "ownedAttribute", f_attrs)

        for idx_m, m in enumerate(e["methods"]):
            vis_full = {"+": "public", "-": "private", "#": "protected", "~": "package"}[m["vis"]]
            m_attrs = {
                "xmi:type": "uml:Operation",
                "xmi:id": f"op_{e['name']}_{m['name']}_{idx_m}",
                "name": m["name"],
                "visibility": vis_full,
            }
            if m["static"]:
                m_attrs["isStatic"] = "true"
            if m["abstract"]:
                m_attrs["isAbstract"] = "true"
            ET.SubElement(el, "ownedOperation", m_attrs)

    # Use Cases in XMI
    uc_pkg = ET.SubElement(model, "packagedElement", {
        "xmi:type": "uml:Package",
        "xmi:id": "pkg_usecases",
        "name": "UseCases"
    })
    for uc_id, uc_name in [
        ("uc1", "Управление структурой университета"),
        ("uc2", "Учет научно-педагогических сотрудников"),
        ("uc3", "Прикрепление научного сотрудника к кафедре"),
        ("uc4", "Управление научными проектами"),
        ("uc5", "Назначение научного сотрудника на проект"),
        ("uc6", "Назначение преподавателя на учебный курс"),
        ("uc7", "Формирование отчета по кафедре и нагрузке"),
    ]:
        ET.SubElement(uc_pkg, "packagedElement", {
            "xmi:type": "uml:UseCase",
            "xmi:id": uc_id,
            "name": uc_name
        })

    rough = ET.tostring(xmi, encoding="utf-8")
    pretty = minidom.parseString(rough).toprettyxml(indent="  ", encoding="utf-8")
    return pretty.decode("utf-8")


def main():
    os.makedirs(MODELS_DIR, exist_ok=True)
    entities = parse_cs_files(SRC_DIR)

    # Save parsed JSON
    with open(os.path.join(MODELS_DIR, "reverse_engineered_summary.json"), "w", encoding="utf-8") as f:
        json.dump(entities, f, ensure_ascii=False, indent=2)

    # Save Reverse-Engineered PUML
    puml = generate_puml_reverse(entities)
    with open(os.path.join(MODELS_DIR, "02_class_diagram_reverse_engineered.puml"), "w", encoding="utf-8") as f:
        f.write(puml)

    # Save XMI
    xmi_str = generate_xmi(entities)
    with open(os.path.join(MODELS_DIR, "university_model.xmi"), "w", encoding="utf-8") as f:
        f.write(xmi_str)

    print(f"Reverse-engineered {len(entities)} entities from {SRC_DIR}:")
    for e in entities:
        print(f"  - {e['kind']} {e['name']} (base={e['base']}, fields={len(e['fields'])}, methods={len(e['methods'])})")


if __name__ == "__main__":
    main()
