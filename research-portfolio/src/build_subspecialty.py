# -*- coding: utf-8 -*-
"""Research ideas grouped by emergency medicine subspecialty, written for the
Emergency Medicine Club president. Short, plain-language edition.

Usage:  python3 build_subspecialty.py [output.pdf]
"""
import os
import re
import sys

from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (CondPageBreak, KeepTogether, NextPageTemplate, PageBreak, Spacer, Table,
                                TableStyle)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B  # noqa: E402
import arabic_reshaper  # noqa: E402
from bidi.algorithm import get_display  # noqa: E402
from reportlab.lib.enums import TA_RIGHT  # noqa: E402
from reportlab.pdfbase import pdfmetrics  # noqa: E402
from reportlab.pdfbase.ttfonts import TTFont  # noqa: E402

pdfmetrics.registerFont(TTFont("Arabic-Bold", "/usr/share/fonts/opentype/fonts-hosny-amiri/Amiri-Bold.ttf"))
AR_SIZE = 11


def ar_para(text, width):
    """Shape Arabic, wrap in logical order, then reorder each line for display (RTL)."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        shaped = get_display(arabic_reshaper.reshape(trial))
        if cur and pdfmetrics.stringWidth(shaped, "Arabic-Bold", AR_SIZE) > width:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    if cur:
        lines.append(cur)
    vis = "<br/>".join(get_display(arabic_reshaper.reshape(l)) for l in lines)
    return B.P_(vis, ParagraphStyle("ar", fontName="Arabic-Bold", fontSize=AR_SIZE, leading=AR_SIZE * 1.6,
                                    textColor=B.TEAL, alignment=TA_RIGHT))

B.COVER_SUB = "Research Ideas by Emergency Medicine Subspecialty"
B.COVER_TAGLINE = "15 ideas • Where the gaps are"
B.COVER_FOR = "President, Emergency Medicine Club"
B.COVER_DOC = "Research ideas for discussion and selection"
B.COVER_FOOT = "Prepared for the Emergency Medicine Club, Majmaah University. For internal discussion."
B.FOOTER_TEXT = "Emergency Medicine Club  |  Research ideas 2026–2027"

S, R, C = "Students", "Residents", "Consultants"

# Each idea: title, design, approval, question, why (with {ref} keys), notes.
from areas_v2 import AREAS  # noqa: E402

# ---------------------------------------------------------------- styles --
T = B.colors
ST = dict(
    intro=ParagraphStyle("intro", fontName="Body", fontSize=10.4, leading=14.6, textColor=B.TEXT, spaceAfter=6),
    area=ParagraphStyle("area", fontName="Head-Bold", fontSize=15, leading=19, textColor=B.NAVY, spaceBefore=4,
                        spaceAfter=2),
    areaintro=ParagraphStyle("areaintro", fontName="Body-Italic", fontSize=10, leading=13.6, textColor=T.HexColor("#3D4651"),
                             spaceAfter=6),
    ctitle=ParagraphStyle("ctitle", fontName="Head-Bold", fontSize=11.3, leading=14.2, textColor=B.NAVY),
    cmeta=ParagraphStyle("cmeta", fontName="Head", fontSize=8.8, leading=11.5, textColor=B.TEAL),
    cbody=ParagraphStyle("cbody", fontName="Body", fontSize=9.6, leading=12.9, textColor=B.TEXT),
    ref=ParagraphStyle("ref2", parent=B.ST["ref"], fontSize=8.8, leading=11.4, spaceAfter=3),
)

REF_ORDER = []


def cite(text):
    def rep(m):
        k = m.group(1)
        if k not in REF_ORDER:
            REF_ORDER.append(k)
        return '<font color="%s">[%d]</font>' % (B.LINK, REF_ORDER.index(k) + 1)
    out = re.sub(r"\{(\w+)\}", rep, text)
    return out.replace("] <font", "]<font").replace("]</font> <font", "]</font><font")


def card(n, idea):
    lab = lambda s: '<font name="Head-Bold" color="#14284B">%s</font> ' % s  # noqa: E731
    rows = [
        [B.P_('<font color="#1A8A87">%d.</font> %s' % (n, idea["title"]), ST["ctitle"])],
        [ar_para(idea["title_ar"], B.CONTENT_W - 24)],
        [B.P_("Design: %s &nbsp;•&nbsp; Approval: %s" % (idea["design"], idea["approval"]), ST["cmeta"])],
        [B.P_(lab("Question.") + idea["question"], ST["cbody"])],
        [B.P_(lab("Why it is open.") + cite(idea["why"]), ST["cbody"])],
        [B.P_(lab("Practical notes.") + idea["notes"], ST["cbody"])],
    ]
    t = Table(rows, colWidths=[B.CONTENT_W])
    t.setStyle(TableStyle([
        ("LINEBEFORE", (0, 0), (0, -1), 3, B.TEAL),
        ("BACKGROUND", (0, 0), (-1, -1), T.HexColor("#F7F9FB")),
        ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
        ("TOPPADDING", (0, 0), (0, 0), 7), ("BOTTOMPADDING", (0, -1), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 1), (0, 1), 4),
    ]))
    return [t, Spacer(1, 8)]


def story():
    st = [NextPageTemplate("main"), PageBreak()]

    # ideas by area
    n = 0
    for a in AREAS:
        head = [B.Anchor(a["name"], 0, "a%d" % AREAS.index(a)), B.P_(a["name"], ST["area"]),
                B.Rule(thickness=0.9, space=2), B.P_(a["intro"], ST["areaintro"])]
        for k, i in enumerate(a["ideas"]):
            n += 1
            if k == 0:
                st.append(KeepTogether(head + card(n, i)))
            else:
                st.append(KeepTogether(card(n, i)))
        st.append(Spacer(1, 6))

    # references
    st.append(PageBreak())
    st.append(B.Anchor("References", 0, "refs"))
    st.append(B.P_("References", ST["area"]))
    st.append(B.Rule(thickness=0.9, space=2))
    st.append(Spacer(1, 4))
    for k_i, k in enumerate(REF_ORDER, start=1):
        st.append(B.P_(B.fmt_ref(k, k_i), ST["ref"]))
    return st


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                                                             "EM_Research_Ideas_by_Subspecialty.pdf")
    for a in AREAS:
        for i in a["ideas"]:
            for k in re.findall(r"\{(\w+)\}", i["why"]):
                assert k in B.REFS, k
    # build twice so reference numbering is stable (cite() fills REF_ORDER while building the story)
    doc = B.PortfolioDoc(out)
    doc.multiBuild(story(), canvasmaker=B.NumberedCanvas)
    print("written", os.path.abspath(out), "ideas:", sum(len(a["ideas"]) for a in AREAS), "refs:", len(REF_ORDER))


if __name__ == "__main__":
    main()
