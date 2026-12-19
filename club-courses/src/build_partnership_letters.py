"""Formal partnership-request letters (Word), one file per organisation.

Usage:  python3 build_partnership_letters.py <out_dir>
"""
import os
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

AR_FONT = "Traditional Arabic"
EN_FONT = "Times New Roman"
NAVY = RGBColor(0x14, 0x28, 0x4B)
GREY = RGBColor(0x55, 0x5F, 0x6B)

COURSE_EN = "Disaster Medicine Course \u2013 A Two-Day Educational Program"

# (file name, addressee line, possessive "your X", noun "the X")
ORGS_AR = [
    ("01_SASEM_Disaster_Medicine_Section",
     "سعادة رئيس شعبة طب الكوارث بالجمعية السعودية لطب الطوارئ",
     "جمعيتكم الموقرة", "الجمعية"),
    ("02_Saudi_Red_Crescent_Authority",
     "معالي رئيس هيئة الهلال الأحمر السعودي",
     "هيئتكم الموقرة", "الهيئة"),
    ("03_Global_Centre_for_Mass_Gatherings_Medicine",
     "سعادة المدير التنفيذي للمركز العالمي لطب الحشود بوزارة الصحة",
     "مركزكم الموقر", "المركز"),
    ("04_Hajj_and_Umrah_Research_Institute_UQU",
     "سعادة عميد معهد خادم الحرمين الشريفين لأبحاث الحج والعمرة بجامعة أم القرى",
     "معهدكم الموقر", "المعهد"),
    ("05_National_Health_Emergency_Operations_Centre",
     "سعادة المدير العام للمركز الوطني للعمليات الصحية الطارئة بوزارة الصحة",
     "مركزكم الموقر", "المركز"),
]


def body_ar(yours, the):
    return [
        "في إطار سعي كلية الطب بجامعة المجمعة إلى تعزيز التعاون العلمي مع الجهات المتخصصة، "
        "ودعم المبادرات التعليمية والتطوير المهني في المجالات الطبية، تعتزم الكلية، ممثلةً بنادي "
        "طب الطوارئ، إقامة دورة علمية بعنوان «دورة طب الكوارث» (" + COURSE_EN + ")، تُعقد عن بُعد "
        "على مدى يومين، وتستهدف طلاب الطب وأطباء الامتياز والأطباء المقيمين.",
        "ونظرًا لاختصاص " + yours + " في هذا المجال، نأمل التكرم بالنظر في إمكانية إقامة شراكة "
        "علمية في تنفيذ الدورة، وفق نطاق التعاون الآتي:",
    ], [
        "المراجعة العلمية للمحتوى والمحاور المقترحة.",
        "ترشيح المختصين للمشاركة في تقديم المحاور العلمية.",
        "المشاركة في إصدار شهادات حضور مشتركة للمشاركين، تحمل شعارات الجهات الشريكة.",
        "إدراج الهوية المؤسسية لل" + the[2:] + " بصفتها شريكًا علميًا، وفق الضوابط المعتمدة لدى الطرفين."
        if the in ("الجمعية", "الهيئة") else
        "إدراج الهوية المؤسسية لل" + the[2:] + " بصفته شريكًا علميًا، وفق الضوابط المعتمدة لدى الطرفين.",
    ], [
        "على أن تتولى كلية الطب، ممثلةً بنادي طب الطوارئ، المهام التنظيمية والإدارية والإعلامية "
        "المتعلقة بالدورة، بالتنسيق مع " + yours + ". علمًا بأن الكلية تتواصل مع عدد من الجهات ذات العلاقة لدعم الدورة، "
        "على أن تُصدر شهادات الحضور بشكل مشترك باسم جميع الجهات الشريكة. ومرفق لسعادتكم البرنامج "
        "العلمي المقترح للدورة.",
        "نأمل التكرم بدراسة الطلب والإفادة بشأن إمكانية التعاون، تمهيدًا لاستكمال الإجراءات "
        "والتنسيق بين الطرفين.",
    ]


EN_BODY = ([
    "As part of the efforts of the College of Medicine, Majmaah University, to strengthen scientific "
    "collaboration with specialised organisations and to support educational initiatives and "
    "professional development in medicine, the College, represented by its Emergency Medicine Club, "
    "intends to hold a scientific course entitled \u201c" + COURSE_EN + "\u201d. The course will be "
    "delivered online over two days and is intended for medical students, interns and residents.",
    "In view of the World Association for Disaster and Emergency Medicine\u2019s expertise in this field, "
    "we would be grateful if you would kindly consider a scientific partnership in delivering the "
    "course, within the following scope of collaboration:",
], [
    "Scientific review of the proposed content and topics.",
    "Nomination of experts to take part in delivering the scientific sessions.",
    "Participating in issuing joint certificates of attendance to participants, bearing the logos of all partner organisations.",
    "Displaying WADEM\u2019s institutional identity as a scientific partner, in accordance with the "
    "approved policies of both parties.",
], [
    "The College of Medicine, represented by the Emergency Medicine Club, will undertake the "
    "organisational, administrative and media arrangements for the course, in coordination with WADEM. "
    "Please note that the College is also reaching out to other relevant organisations to support the "
    "course, and certificates of attendance will be issued jointly in the name of all partner "
    "organisations. The proposed scientific program of the course is enclosed for your reference.",
    "We would appreciate your kind consideration of this request and your response regarding the "
    "possibility of collaboration, so that both parties may proceed with the necessary arrangements.",
])


# ---------- low-level helpers ----------
def _el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn(k), v)
    return e


def set_par(p, rtl, align=None, before=0, after=6, line=1.15, keep=False):
    pPr = p._p.get_or_add_pPr()
    if rtl:
        pPr.append(_el("w:bidi"))
    if align:
        pPr.append(_el("w:jc", **{"w:val": align}))
    pf = p.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(before), Pt(after), line
    if keep:
        pf.keep_with_next = True
    return p


def add_run(p, text, rtl, size=15, bold=False, color=None, underline=False):
    r = p.add_run(text)
    rPr = r._r.get_or_add_rPr()
    rPr.append(_el("w:rFonts", **{"w:ascii": EN_FONT, "w:hAnsi": EN_FONT,
                                  "w:cs": AR_FONT if rtl else EN_FONT}))
    if bold:
        rPr.append(_el("w:b"))
        rPr.append(_el("w:bCs"))
    if underline:
        rPr.append(_el("w:u", **{"w:val": "single"}))
    if color:
        rPr.append(_el("w:color", **{"w:val": str(color)}))
    half = str(int(size * 2))
    rPr.append(_el("w:sz", **{"w:val": half}))
    rPr.append(_el("w:szCs", **{"w:val": half}))
    if rtl:
        rPr.append(_el("w:rtl"))
    return r


def para(cell_or_doc, text="", rtl=True, size=14, bold=False, color=None, **kw):
    p = cell_or_doc.add_paragraph()
    set_par(p, rtl, **kw)
    if text:
        add_run(p, text, rtl, size, bold, color)
    return p


def table(doc, widths, rtl):
    t = doc.add_table(rows=1, cols=len(widths))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr
    if rtl:
        tblPr.append(_el("w:bidiVisual"))
    tw = str(int(Cm(sum(widths)).twips))
    for old in tblPr.findall(qn("w:tblW")):
        tblPr.remove(old)
    tblPr.append(_el("w:tblW", **{"w:w": tw, "w:type": "dxa"}))
    tblPr.append(_el("w:tblLayout", **{"w:type": "fixed"}))
    for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(int(Cm(w).twips)))
    for i, w in enumerate(widths):
        c = t.rows[0].cells[i]
        c.width = Cm(w)
        c.paragraphs[0]._p.getparent().remove(c.paragraphs[0]._p)
    return t.rows[0].cells


def rule(doc, after=10):
    p = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    b = _el("w:pBdr")
    b.append(_el("w:bottom", **{"w:val": "single", "w:sz": "12", "w:space": "1", "w:color": "14284B"}))
    pPr.append(b)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.space_before = Pt(0)
    for r in [add_run(p, " ", False, 4)]:
        pass


def numbered(doc, items, rtl, size):
    for i, it in enumerate(items, 1):
        p = para(doc, rtl=rtl, align="both", after=3, line=1.15)
        pf = p.paragraph_format
        if rtl:
            pPr = p._p.get_or_add_pPr()
            pPr.append(_el("w:ind", **{"w:right": str(int(Cm(0.9).twips)),
                                       "w:hanging": str(int(Cm(0.6).twips))}))
        else:
            pf.left_indent, pf.first_line_indent = Cm(0.9), Cm(-0.6)
        add_run(p, ("%d. " % i) if not rtl else ("%d. " % i), rtl, size, True, NAVY)
        add_run(p, it, rtl, size)


def footer(doc, text, rtl):
    f = doc.sections[0].footer
    p = f.paragraphs[0]
    set_par(p, rtl, "center", after=0)
    pPr = p._p.get_or_add_pPr()
    b = _el("w:pBdr")
    b.append(_el("w:top", **{"w:val": "single", "w:sz": "6", "w:space": "4", "w:color": "1A8A87"}))
    pPr.append(b)
    add_run(p, text, rtl, 10, color=GREY)


def setup(doc):
    s = doc.sections[0]
    s.page_height, s.page_width = Cm(29.7), Cm(21.0)
    s.top_margin, s.bottom_margin = Cm(1.3), Cm(1.4)
    s.left_margin = s.right_margin = Cm(2.3)
    s.footer_distance = Cm(0.9)
    st = doc.styles["Normal"]
    st.font.name = EN_FONT
    st.paragraph_format.space_after = Pt(0)


# ---------- letters ----------
def letter_ar(addressee, yours, the, out):
    doc = Document()
    setup(doc)
    right, mid, left = table(doc, [7.0, 1.6, 7.8], rtl=True)
    for t in ["المملكة العربية السعودية", "وزارة التعليم", "جامعة المجمعة", "كلية الطب"]:
        para(right, t, size=14, bold=True, color=NAVY, after=0, line=1.0)
    for t in ["الرقم: ............................", "التاريخ: ....../....../ 1448هـ",
              "الموافق: ....../....../ 2026م", "المرفقات: البرنامج العلمي للدورة"]:
        para(left, t, size=13, color=GREY, after=0, line=1.0)
    para(mid, "")
    rule(doc)

    p = para(doc, align="center", after=6, keep=True)
    add_run(p, "الموضوع: ", True, 16, True, NAVY)
    add_run(p, "طلب شراكة علمية لإقامة دورة طب الكوارث", True, 16, True)

    a, b = table(doc, [13.4, 3.0], rtl=True)
    para(a, addressee, size=16, bold=True, after=0)
    para(b, "المحترم", size=16, bold=True, after=0, align="center")
    para(doc, "السلام عليكم ورحمة الله وبركاته، وبعد:", size=16, bold=True, before=6, after=4)

    first, items, last = body_ar(yours, the)
    for t in first:
        para(doc, t, align="both", after=6)
    numbered(doc, items, True, 14)
    for t in last:
        para(doc, t, align="both", before=6 if t is last[0] else 0, after=6)
    para(doc, "وتفضلوا بقبول فائق الاحترام والتقدير،،،", size=16, bold=True, align="center",
         before=6, after=8)

    blank, sig = table(doc, [9.0, 7.4], rtl=True)
    para(blank, "")
    for t, bold, c in [("عميد كلية الطب", True, NAVY), ("", False, None),
                       ("د. ........................................", False, None),
                       ("التوقيع: ..................................", False, GREY)]:
        para(sig, t, size=14, bold=bold, color=c, align="center", after=0)

    footer(doc, "جامعة المجمعة \u2013 كلية الطب \u2013 المجمعة، المملكة العربية السعودية", True)
    doc.save(out)


def letter_en(out):
    doc = Document()
    setup(doc)
    left, mid, right = table(doc, [6.6, 3.2, 6.6], rtl=False)
    for t in ["Kingdom of Saudi Arabia", "Ministry of Education", "Majmaah University", "College of Medicine"]:
        para(left, t, rtl=False, size=12, bold=True, color=NAVY, after=0, line=1.05)
    for t in ["Ref.: ..............................", "Date: ....../....../ 2026",
              "Enclosure: Course scientific program"]:
        para(right, t, rtl=False, size=11, color=GREY, after=1, line=1.05)
    para(mid, "", rtl=False)
    rule(doc)

    for t, bold in [("The President", True),
                    ("World Association for Disaster and Emergency Medicine (WADEM)", True)]:
        para(doc, t, rtl=False, size=12.5, bold=bold, after=0)
    p = para(doc, rtl=False, before=12, after=10)
    add_run(p, "Subject: ", False, 12.5, True, NAVY)
    add_run(p, "Request for Scientific Partnership \u2013 Disaster Medicine Course", False, 12.5, True)
    para(doc, "Dear Sir/Madam,", rtl=False, size=12.5, after=8)

    first, items, last = EN_BODY
    for t in first:
        para(doc, t, rtl=False, size=12.5, align="both", after=6)
    numbered(doc, items, False, 12.5)
    for t in last:
        para(doc, t, rtl=False, size=12.5, align="both", before=6 if t is last[0] else 0, after=6)
    para(doc, "Yours faithfully,", rtl=False, size=12.5, before=10, after=30)
    for t, bold, c in [("Dean, College of Medicine", True, NAVY), ("Majmaah University", True, NAVY),
                       ("Dr. ........................................", False, None),
                       ("Signature: ..................................", False, GREY)]:
        para(doc, t, rtl=False, size=12.5, bold=bold, color=c, after=3)

    footer(doc, "College of Medicine \u2013 Majmaah University \u2013 Al-Majmaah, Kingdom of Saudi Arabia", False)
    doc.save(out)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "partnership-letters"
    os.makedirs(out, exist_ok=True)
    for name, addr, yours, the in ORGS_AR:
        letter_ar(addr, yours, the, os.path.join(out, name + ".docx"))
    letter_en(os.path.join(out, "06_WADEM.docx"))
    print("written", len(ORGS_AR) + 1, "letters to", out)


if __name__ == "__main__":
    main()
