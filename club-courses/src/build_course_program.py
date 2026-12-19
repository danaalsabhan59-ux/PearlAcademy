# -*- coding: utf-8 -*-
"""Bilingual (English / Arabic) scientific programme for the
Disaster & Mass Gathering Medicine Course.

Usage:  python3 build_course_program.py [--days=2|4] [output.pdf] [logo.png]
"""
import os
import sys

import arabic_reshaper
from bidi.algorithm import get_display
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, PageTemplate, Paragraph, Spacer, Table,
                                TableStyle)

ND = "/usr/share/fonts/truetype/noto/"
pdfmetrics.registerFont(TTFont("Head", ND + "NotoSans-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Head-Bold", ND + "NotoSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Ar", ND + "NotoSansArabic-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Ar-Bold", ND + "NotoSansArabic-Bold.ttf"))

NAVY = colors.HexColor("#14284B")
TEAL = colors.HexColor("#1A8A87")
TEAL_LT = colors.HexColor("#E6F3F2")
RED = colors.HexColor("#B23A3A")
GREY = colors.HexColor("#6B7785")
RULE = colors.HexColor("#D5DCE4")
PAGE_W, PAGE_H = A4
M = 1.7 * cm
W = PAGE_W - 2 * M

COURSE_EN = "Disaster & Mass Gathering Medicine Course"
COURSE_AR = "دورة طب الكوارث والتجمعات البشرية"

# (minutes, EN title, AR title, [(EN topic, AR topic), ...])
DAYS = [
    dict(en="Disaster Medicine & Emergency Preparedness", ar="طب الكوارث والتأهب للطوارئ", sessions=[
        (20, "Foundations of Disaster Medicine", "أساسيات طب الكوارث", [
            ("Definitions and core concepts", "المفاهيم والتعريفات الأساسية"),
            ("Types and classification of disasters", "أنواع الكوارث وتصنيفها"),
            ("Disaster medicine versus emergency medicine", "طب الكوارث مقارنة بطب الطوارئ")]),
        (25, "Disaster Management & Preparedness", "إدارة الكوارث والتأهب لها", [
            ("The disaster management cycle: mitigation, preparedness, response, recovery",
             "دورة إدارة الكوارث: التخفيف والتأهب والاستجابة والتعافي"),
            ("Hazard vulnerability and risk assessment", "تقييم المخاطر ومواطن الضعف")]),
        (35, "The Hospital Response", "استجابة المستشفى", [
            ("Hospital disaster response plans", "خطط استجابة المستشفى للكوارث"),
            ("Fundamentals of the Incident Command System (ICS)", "أساسيات نظام قيادة الحوادث (ICS)"),
            ("Hospital surge capacity: staff, supplies, space and systems",
             "القدرة الاستيعابية للمستشفى: الكوادر والمستلزمات والمساحات والأنظمة")]),
        (10, "The Physician in a Disaster", "الطبيب أثناء الكوارث", [
            ("Roles and responsibilities of physicians", "أدوار الأطباء ومسؤولياتهم")]),
    ]),
    dict(en="Mass Casualty Incidents & Disaster Triage", ar="حوادث الإصابات الجماعية والفرز في الكوارث", sessions=[
        (15, "Principles of Mass Casualty Management", "مبادئ إدارة حوادث الإصابات الجماعية", [
            ("From the scene to the hospital: the continuum of care", "من موقع الحادث إلى المستشفى: استمرارية الرعاية")]),
        (30, "Disaster Triage Systems", "أنظمة الفرز في الكوارث", [
            ("Prehospital and hospital triage", "الفرز قبل الوصول إلى المستشفى وداخله"),
            ("START, SALT and JumpSTART", "أنظمة START وSALT وJumpSTART"),
            ("Rapid assessment and re-triage of casualties", "التقييم السريع للمصابين وإعادة الفرز")]),
        (20, "Decisions Under Limited Resources", "اتخاذ القرار في ظل محدودية الموارد", [
            ("Clinical prioritization and decision-making", "ترتيب الأولويات السريرية واتخاذ القرار"),
            ("Resource allocation", "توزيع الموارد"),
            ("Ethical challenges in disaster medicine", "التحديات الأخلاقية في طب الكوارث")]),
        (25, "Interactive Triage Workshop", "ورشة تفاعلية في الفرز", [
            ("Hypothetical mass casualty triage scenarios", "سيناريوهات افتراضية لفرز الإصابات الجماعية")]),
    ]),
    dict(en="Clinical Management of Disaster-Related Injuries", ar="التدبير السريري لإصابات الكوارث", sessions=[
        (15, "Initial Assessment & Stabilization", "التقييم الأولي وتثبيت الحالة", [
            ("Primary survey and stabilization in resource-limited settings",
             "الفحص الأولي وتثبيت الحالة في بيئات محدودة الموارد")]),
        (25, "Crush & Blast Injuries", "إصابات الهرس والانفجار", [
            ("Crush injury and crush syndrome", "إصابات الهرس ومتلازمة الهرس"),
            ("Rhabdomyolysis, hyperkalaemia and acute kidney injury",
             "انحلال العضلات المخططة وفرط بوتاسيوم الدم وإصابة الكلى الحادة"),
            ("Blast injuries: mechanisms and patterns", "إصابات الانفجار: آلياتها وأنماطها")]),
        (25, "Polytrauma, Burns & Inhalation Injury", "الإصابات المتعددة والحروق وإصابات الاستنشاق", [
            ("Priorities in polytrauma", "أولويات التعامل مع الإصابات المتعددة"),
            ("Burns: assessment and initial management", "الحروق: التقييم والتدبير الأولي"),
            ("Inhalation injury", "إصابات الاستنشاق")]),
        (25, "CBRN Emergencies", "الطوارئ الكيميائية والبيولوجية والإشعاعية والنووية", [
            ("Fundamentals of CBRN emergencies", "أساسيات طوارئ CBRN"),
            ("Decontamination principles", "مبادئ إزالة التلوث"),
            ("Personal protective equipment and staff safety", "معدات الوقاية الشخصية وسلامة الكوادر الصحية")]),
    ]),
    dict(en="Hajj & Mass Gathering Medicine", ar="طب الحج والتجمعات البشرية", sessions=[
        (20, "Foundations of Mass Gathering Medicine", "أساسيات طب التجمعات البشرية", [
            ("Introduction to mass gathering medicine", "مقدمة في طب التجمعات البشرية"),
            ("Healthcare preparedness, planning and organization during Hajj",
             "التأهب والتخطيط وتنظيم الخدمات الصحية في الحج"),
            ("Emergency medical response in mass gatherings", "الاستجابة الإسعافية في التجمعات البشرية")]),
        (45, "Common Emergencies Among Pilgrims", "الحالات الطارئة الشائعة بين الحجاج", [
            ("Heat-related illnesses and heatstroke", "الأمراض المرتبطة بالحرارة وضربة الشمس"),
            ("Crowd-related injuries and compressive asphyxia", "إصابات الازدحام والاختناق الانضغاطي"),
            ("Communicable diseases and outbreak prevention", "الأمراض المعدية والوقاية من تفشيها"),
            ("Elderly pilgrims and patients with chronic diseases", "الحجاج كبار السن ومرضى الأمراض المزمنة")]),
        (25, "Healthcare Professionals at Hajj", "الممارس الصحي في الحج", [
            ("Roles of healthcare professionals during Hajj", "أدوار الممارسين الصحيين خلال الحج"),
            ("Medical volunteering and training opportunities", "التطوع الطبي وفرص التدريب")]),
    ]),
]
DAY_AR = ["اليوم الأول", "اليوم الثاني", "اليوم الثالث", "اليوم الرابع"]

BREAK = (15, "Break", "استراحة", [])
DAYS_2 = [
    dict(en="Disaster Medicine, Preparedness & Triage", ar="طب الكوارث والتأهب والفرز", sessions=[
        DAYS[0]["sessions"][0],
        (20,) + DAYS[0]["sessions"][1][1:],
        (35, "The Hospital Response", "استجابة المستشفى", DAYS[0]["sessions"][2][3] + DAYS[0]["sessions"][3][3]),
        BREAK,
        (35, "Mass Casualty Incidents & Disaster Triage", "حوادث الإصابات الجماعية والفرز في الكوارث",
         DAYS[1]["sessions"][0][3] + DAYS[1]["sessions"][1][3]),
        DAYS[1]["sessions"][2],
        (35,) + DAYS[1]["sessions"][3][1:],
    ]),
    dict(en="Disaster Injuries & Mass Gathering Medicine", ar="إصابات الكوارث وطب التجمعات البشرية", sessions=[
        DAYS[2]["sessions"][0],
        DAYS[2]["sessions"][1],
        DAYS[2]["sessions"][2],
        DAYS[2]["sessions"][3],
        BREAK,
        DAYS[3]["sessions"][0],
        (40,) + DAYS[3]["sessions"][1][1:],
        (15,) + DAYS[3]["sessions"][2][1:],
    ]),
]
PLANS = {
    4: dict(days=DAYS, per_day=90, en="4 days &nbsp;&#8226;&nbsp; 90 minutes per day", ar="4 أيام • 90 دقيقة يوميًا"),
    2: dict(days=DAYS_2, per_day=180, course_en="Disaster Medicine Course", course_ar="دورة طب الكوارث",
            en="A two-day educational program &nbsp;&#8226;&nbsp; Online &nbsp;&#8226;&nbsp; 3 hours per day",
            ar="برنامج تعليمي لمدة يومين • عن بُعد • 3 ساعات يوميًا"),
}
PLAN = PLANS[4]

# ------------------------------------------------------------------ helpers --
EN_T = ParagraphStyle("ent", fontName="Head-Bold", fontSize=9.6, leading=12, textColor=NAVY)
EN_B = ParagraphStyle("enb", fontName="Head", fontSize=8.6, leading=11.2, textColor=colors.HexColor("#27303A"),
                      leftIndent=9, firstLineIndent=-9)


def shape(t):
    return get_display(arabic_reshaper.reshape(t))


_AR_GLYPHS = {}


def mixed(vis, font):
    """Wrap characters the Arabic font lacks (Latin letters, bullets) in the Latin font."""
    have = _AR_GLYPHS.setdefault(font, set(pdfmetrics.getFont(font).face.charWidths))
    lat = "Head-Bold" if font.endswith("Bold") else "Head"
    out, run = [], ""
    for ch in vis:
        missing = ord(ch) not in have and not ch.isspace()
        if missing or (run and ch.isspace()):
            run += ch
            continue
        if run:
            core = run.rstrip()
            out.append('<font name="%s">%s</font>%s' % (lat, core, run[len(core):]))
            run = ""
        out.append(ch)
    if run:
        core = run.rstrip()
        out.append('<font name="%s">%s</font>%s' % (lat, core, run[len(core):]))
    return "".join(out)


def ar_par(text, font, size, width, color, lead=1.45):
    """Wrap Arabic in logical order, then reorder each line for display."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if cur and pdfmetrics.stringWidth(shape(trial), font, size) > width:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    lines.append(cur)
    return Paragraph("<br/>".join(mixed(shape(l), font) for l in lines),
                     ParagraphStyle("a", fontName=font, fontSize=size, leading=size * lead, textColor=color,
                                    alignment=TA_RIGHT))


def break_row(minutes, wcol):
    st = ParagraphStyle("br", fontName="Head", fontSize=8.4, leading=10, textColor=GREY)
    return [Paragraph('<font name="Head-Bold" color="#6B7785">%d min</font>' % minutes,
                      ParagraphStyle("bm", parent=st, alignment=TA_CENTER)),
            Paragraph("<i>Break</i>", st), ar_par("استراحة", "Ar", 8.4, wcol - 8, GREY, 1.3)]


def session_row(minutes, en, ar, topics, wcol):
    time = Table([[Paragraph('<font name="Head-Bold" size="12" color="#14284B">%d</font><br/>'
                             '<font name="Head" size="7" color="#6B7785">min</font>' % minutes,
                             ParagraphStyle("tm", alignment=TA_CENTER, leading=10.5))]],
                 colWidths=[1.3 * cm])
    time.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), TEAL_LT), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                              ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    en_cell = [Paragraph(en, EN_T), Spacer(1, 2)] + [Paragraph("&#8226;&nbsp;" + t, EN_B) for t, _ in topics]
    ar_cell = [ar_par(ar, "Ar-Bold", 9.4, wcol - 8, NAVY, 1.45)]
    for _, a in topics:
        ar_cell.append(ar_par("\u2022 " + a, "Ar", 8.4, wcol - 8, colors.HexColor("#27303A"), 1.5))
    return [time, en_cell, ar_cell]


def day_block(i, d):
    head = Table([[Paragraph('<font name="Head-Bold" size="9" color="#8FD3CF">DAY %d</font><br/>'
                             '<font name="Head-Bold" size="12" color="#FFFFFF">%s</font>' % (i + 1, d["en"]),
                             ParagraphStyle("dh", leading=15)),
                   [ar_par(DAY_AR[i], "Ar-Bold", 8.5, 7 * cm, colors.HexColor("#8FD3CF"), 1.3),
                    ar_par(d["ar"], "Ar-Bold", 11.5, 8.2 * cm, colors.white, 1.4)]]],
                 colWidths=[W * 0.52, W * 0.48])
    head.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NAVY), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                              ("LEFTPADDING", (0, 0), (-1, -1), 11), ("RIGHTPADDING", (0, 0), (-1, -1), 11),
                              ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                              ("LINEBELOW", (0, 0), (-1, -1), 2.5, TEAL)]))
    wcol = (W - 1.3 * cm - 0.3 * cm) / 2
    rows = [break_row(m, wcol) if not tp else session_row(m, en, ar, tp, wcol) for m, en, ar, tp in d["sessions"]]
    t = Table(rows, colWidths=[1.3 * cm + 0.3 * cm, wcol, wcol])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -2), 0.5, RULE),
                           ("LEFTPADDING", (0, 0), (0, -1), 0), ("RIGHTPADDING", (0, 0), (0, -1), 6),
                           ("LEFTPADDING", (1, 0), (-1, -1), 6), ("RIGHTPADDING", (1, 0), (-1, -1), 4),
                           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    total = sum(s[0] for s in d["sessions"])
    assert total == PLAN["per_day"], (i, total)
    brk = [r for r, x in enumerate(d["sessions"]) if not x[3]]
    for r in brk:
        t.setStyle(TableStyle([("BACKGROUND", (0, r), (-1, r), colors.HexColor("#F3F5F8")),
                               ("TOPPADDING", (0, r), (-1, r), 2), ("BOTTOMPADDING", (0, r), (-1, r), 2)]))
    return KeepTogether([head, t, Spacer(1, 9)])


def draw_page(c, doc, logo):
    c.saveState()
    top = PAGE_H - M
    # logo slot (left) and club name (right, Arabic) / left English
    lx, lw = M, 1.9 * cm
    if logo and os.path.exists(logo):
        c.drawImage(logo, lx, top - lw, width=lw, height=lw, preserveAspectRatio=True, mask="auto")
        tx = lx + lw + 0.35 * cm
    else:
        tx = lx
    c.setFillColor(NAVY)
    c.setFont("Head-Bold", 10)
    c.drawString(tx, top - 0.55 * cm, "EMERGENCY MEDICINE CLUB")
    c.setFont("Head", 8.2)
    c.setFillColor(GREY)
    c.drawString(tx, top - 1.0 * cm, "College of Medicine \u2022 Majmaah University")
    c.setFillColor(NAVY)
    c.setFont("Ar-Bold", 11.5)
    c.drawRightString(PAGE_W - M, top - 0.6 * cm, shape("نادي طب الطوارئ"))
    c.setFont("Ar", 8.5)
    c.setFillColor(GREY)
    c.drawRightString(PAGE_W - M, top - 1.1 * cm, shape("كلية الطب - جامعة المجمعة"))
    c.setStrokeColor(TEAL)
    c.setLineWidth(1.2)
    c.line(M, top - 2.15 * cm, PAGE_W - M, top - 2.15 * cm)
    # footer
    c.setFont("Head", 7.8)
    c.setFillColor(GREY)
    c.drawString(M, 1.0 * cm, COURSE_EN + "  \u2022  Scientific Program")
    c.drawRightString(PAGE_W - M, 1.0 * cm, "%d" % doc.page)
    c.restoreState()


def title_block():
    t = Table([[
        [Paragraph('<font name="Head-Bold" size="9.5" color="#1A8A87">SCIENTIFIC PROGRAM</font>', ParagraphStyle("k")),
         Spacer(1, 2),
         Paragraph(COURSE_EN, ParagraphStyle("ct", fontName="Head-Bold", fontSize=18, leading=22, textColor=NAVY)),
         Spacer(1, 3),
         Paragraph("For medical students, interns and residents<br/>" + PLAN["en"],
                   ParagraphStyle("cs", fontName="Head", fontSize=8.6, leading=12, textColor=GREY))],
        [ar_par("البرنامج العلمي", "Ar-Bold", 10, 7 * cm, TEAL, 1.2),
         ar_par(COURSE_AR, "Ar-Bold", 14, 8.2 * cm, NAVY, 1.45),
         ar_par("لطلاب الطب وأطباء الامتياز والمقيمين • " + PLAN["ar"], "Ar", 8.4, 8 * cm, GREY, 1.5)],
    ]], colWidths=[W * 0.52, W * 0.48])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    return t


def main():
    global PLAN, COURSE_EN, COURSE_AR
    args = [a for a in sys.argv[1:] if not a.startswith("--days=")]
    days = [int(a.split("=")[1]) for a in sys.argv[1:] if a.startswith("--days=")]
    PLAN = PLANS[days[0] if days else 4]
    COURSE_EN = PLAN.get("course_en", COURSE_EN)
    COURSE_AR = PLAN.get("course_ar", COURSE_AR)
    out = args[0] if args else "Disaster_Mass_Gathering_Medicine_Course_Program.pdf"
    logo = args[1] if len(args) > 1 else None
    doc = BaseDocTemplate(out, pagesize=A4, leftMargin=M, rightMargin=M, topMargin=M + 2.5 * cm, bottomMargin=1.7 * cm,
                          title=COURSE_EN + " - Scientific Program", author="Emergency Medicine Club, Majmaah University")
    frame = Frame(M, 1.7 * cm, W, PAGE_H - (M + 2.5 * cm) - 1.7 * cm, leftPadding=0, rightPadding=0, topPadding=0,
                  bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=lambda c, d: draw_page(c, d, logo))])
    story = [title_block(), Spacer(1, 10)] + [day_block(i, d) for i, d in enumerate(PLAN["days"])]
    doc.build(story)
    print("written", out)


if __name__ == "__main__":
    main()
