# -*- coding: utf-8 -*-
"""Build a research team brief PDF for one project.

Usage:  python3 build_team_brief.py <project_no> <teams.json> [output.pdf]

teams.json holds the team roster (kept outside the repository):
  {"10": {"first": ["Name 1", "Name 2", "Name 3"], "co": ["Name", ...]}}
"""
import json
import os
import re
import sys

from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, KeepTogether, NextPageTemplate, PageBreak, Spacer, Table, TableStyle

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B  # noqa: E402
import build_subspecialty as BS  # noqa: E402  (Arabic paragraph helper)
from areas_v2 import AREAS  # noqa: E402
from team_briefs import BRIEFS, COMMON, PHASES  # noqa: E402

IDEAS = [i for a in AREAS for i in a["ideas"]]
REF_ORDER = []

ST = dict(
    h=ParagraphStyle("bh", fontName="Head-Bold", fontSize=14, leading=18, textColor=B.NAVY, spaceBefore=10, spaceAfter=4),
    p=ParagraphStyle("bp", parent=B.ST["body"], fontSize=10.3, leading=14.4),
    li=ParagraphStyle("bli", parent=B.ST["body_left"], fontSize=10.2, leading=14),
    small=ParagraphStyle("bs", parent=B.ST["small"], fontSize=9, leading=12),
    ref=ParagraphStyle("br", parent=B.ST["ref"], fontSize=8.8, leading=11.4),
)


def cite(text):
    def rep(m):
        k = m.group(1)
        if k not in REF_ORDER:
            REF_ORDER.append(k)
        return '<font color="%s">[%d]</font>' % (B.LINK, REF_ORDER.index(k) + 1)
    return re.sub(r"\{(\w+)\}", rep, text)


def H(n, text):
    return [CondPageBreak(3.5 * cm), B.P_('<font color="#1A8A87">%d.</font>&nbsp; %s' % (n, text), ST["h"]),
            B.Rule(thickness=0.8, space=2)]


def bullets(items, numbered=False):
    if numbered:
        return B.numbered([cite(t) for t in items], style=ST["li"])
    return B.bullets([cite(t) for t in items], style=ST["li"])


def kv_table(rows, w1=3.4 * cm):
    return B.data_table(None, [("<b>%s</b>" % a, cite(b)) for a, b in rows], [w1, B.CONTENT_W - w1], pad=4)


class Box(B.Flowable):
    def wrap(self, aw, ah):
        return 10, 12

    def draw(self):
        self.canv.setStrokeColor(B.NAVY)
        self.canv.setLineWidth(0.9)
        self.canv.rect(0, 1, 9, 9, stroke=1, fill=0)


def checklist(items):
    data = []
    for t in items:
        data.append([Box(), B.P_(t, ST["li"])])
    t = Table(data, colWidths=[0.8 * cm, B.CONTENT_W - 0.8 * cm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.4, B.RULE),
                           ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return t


def story(no, team):
    idea = IDEAS[no - 1]
    b = BRIEFS[no]
    st = [NextPageTemplate("main"), PageBreak()]

    # Title block
    banner = Table([[B.P_('<font name="Head-Bold" size="9" color="#8FD3CF">RESEARCH TEAM BRIEF &#8226; PROJECT %02d</font>' % no, "body_left")],
                    [B.P_(idea["title"], ParagraphStyle("t", fontName="Head-Bold", fontSize=15, leading=19, textColor=B.colors.white))]],
                   colWidths=[B.CONTENT_W])
    banner.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), B.NAVY),
                                ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                                ("TOPPADDING", (0, 0), (0, 0), 10), ("BOTTOMPADDING", (0, -1), (-1, -1), 12),
                                ("LINEBELOW", (0, -1), (-1, -1), 3, B.TEAL)]))
    st += [banner, Spacer(1, 6), BS.ar_para(idea["title_ar"], B.CONTENT_W), Spacer(1, 6)]
    fa = "<br/>".join("%d. %s" % (i + 1, n) for i, n in enumerate(team["first"]))
    st.append(kv_table([
        ("First authors", fa),
        ("Co-authors", ", ".join(team["co"])),
        ("Supervisor", "To be assigned"),
        ("Study design", b["design"]),
        ("Approvals", b.get("approvals", idea["approval"])),
    ]))

    n = 0
    n += 1; st += H(n, "Why we chose this project")
    st += [B.P_(cite(t), ST["p"]) for t in b["why"]]

    n += 1; st += H(n, "What we expect from your team")
    st.append(B.P_("By the end of the project, the team should hand in:", ST["p"]))
    st.append(bullets(b["deliverables"], numbered=True))
    st.append(KeepTogether([
        B.P_("Deadlines are open for now. Agree a realistic timeline with the club leadership at your first meeting; the phases below are a guide.", ST["p"]),
        B.data_table(["Phase", "What happens", "Typical time"], PHASES, [3.0 * cm, B.CONTENT_W - 6.0 * cm, 3.0 * cm], pad=3)]))

    n += 1; st += H(n, "Before you start")
    st.append(bullets([
        "<b>Hold a kick-off meeting</b> with all first authors and co-authors. Agree roles (section 10) and sign the authorship agreement.",
        "<b>Take the NCBE research ethics course</b> and keep the certificate; the university's ethics committee requires it {mu_irb_req}.",
        "<b>Confirm the gap.</b> Run a structured search in PubMed and Google Scholar (the Saudi Digital Library gives access to more databases). Suggested search: <font name=\"Body-Italic\">%s</font>. If you find a study that already answers your question, tell the club leadership before going further." % b["search_terms"],
        "<b>Set up your tools:</b> a shared folder, Zotero for references, and Google Forms or Microsoft Forms for the survey.",
        "<b>Meet your supervisor</b> once assigned, and agree how often you will meet.",
    ]))

    n += 1; st += H(n, "Your research questions and objectives")
    st.append(B.P_("These are a <b>starting draft</b>. Your team decides the final version with your supervisor. Keep the questions specific and measurable.", ST["p"]))
    st.append(B.P_("<b>Draft research questions</b>", ST["li"]))
    st.append(bullets(b["rq"], numbered=True))
    st.append(B.P_("<b>Primary objective.</b> " + cite(b["objectives_primary"]), ST["p"]))
    st.append(B.P_("<b>Secondary objectives</b>", ST["li"]))
    st.append(bullets(b["objectives_secondary"], numbered=True))
    st.append(B.P_("<b>Hypothesis (example).</b> " + cite(b["hypothesis"]), ST["p"]))

    n += 1; st += H(n, "Study design and participants")
    st.append(B.P_("<b>Design:</b> " + b["design"], ST["p"]))
    st.append(kv_table(b["population"], w1=2.6 * cm))
    st.append(Spacer(1, 4))
    st.append(B.P_("<b>Sample size.</b> " + cite(b["sample"]), ST["p"]))

    n += 1; st += H(n, "Write the protocol")
    st.append(B.P_("The protocol is the document you submit for ethics approval. Keep it 6 to 10 pages with these sections:", ST["p"]))
    st.append(bullets([
        "Title, team and supervisor",
        "Background and the research gap (with references)",
        "Research questions, objectives and hypothesis",
        "Methods: design, setting, participants, sampling, sample size",
        "The questionnaire and how it was checked",
        "Data collection, data protection and storage",
        "Statistical analysis plan",
        "Ethical considerations: consent, anonymity, risks",
        "Timeline and budget (usually none for a survey)",
        "References and appendices (questionnaire, consent page)",
    ]))

    n += 1; st += H(n, "Build and test the questionnaire")
    st.append(bullets(b["questionnaire"]))
    st.append(B.P_("<b>Before you use it</b>", ST["li"]))
    st.append(bullets(b["questionnaire_steps"]))

    n += 1; st += H(n, "Get the approvals")
    st.append(B.P_("<b>Majmaah University ethics committee</b>", ST["li"]))
    st.append(bullets(COMMON["ethics_university"]))
    st.append(B.P_("<b>Hospital permission</b>", ST["li"]))
    st.append(bullets(b["hospital_permission"]))
    st.append(B.callout("<b>Important.</b> " + " ".join(COMMON["data_rules"]), bg=B.colors.HexColor("#FDF3E7"),
                        border=B.colors.HexColor("#C77B1A")))

    n += 1; st += H(n, "Collect, analyse and write")
    st.append(B.P_("<b>Data collection.</b> Share the survey link through department heads and nursing managers. Send two reminders, one and two weeks later. Keep a simple log of how many staff were invited and how many answered, so you can report the response rate.", ST["p"]))
    st.append(B.P_("<b>Analysis</b>", ST["li"]))
    st.append(bullets(b["analysis"]))
    st.append(B.P_("<b>Writing and publishing.</b> Use the STROBE checklist while you write {strobe}. " .replace("{strobe}", cite("{strobe2007}")) + cite(b["targets"]) + " Prepare a short abstract for a national emergency medicine or student research conference.", ST["p"]))

    n += 1; st += H(n, "Suggested roles")
    st.append(B.data_table(["Role", "Responsibilities"], [(a, cite(c)) for a, c in b["roles"]],
                           [3.4 * cm, B.CONTENT_W - 3.4 * cm], pad=4))
    st.append(Spacer(1, 4))
    st.append(B.P_("<b>Authorship</b>", ST["li"]))
    st.append(bullets(COMMON["authorship"]))

    n += 1; st += H(n, "Checklist")
    st.append(checklist([
        "Kick-off meeting held; roles agreed; authorship agreement signed",
        "NCBE research ethics certificates obtained",
        "Gap confirmed with a structured literature search",
        "Research questions and objectives approved by the supervisor",
        "Protocol written",
        "Permission obtained to use the published attitude scale",
        "Questionnaire reviewed by experts and piloted",
        "Majmaah University ethics approval received",
        "Permission received from each participating hospital",
        "Data collected; response rate recorded",
        "Analysis completed with the biostatistician",
        "Manuscript drafted (STROBE) and reviewed by the supervisor",
        "Abstract submitted to a conference; manuscript submitted to a journal",
    ]))

    st.append(PageBreak())
    st.append(B.P_("References", ST["h"]))
    st.append(B.Rule(thickness=0.8, space=2))
    for i, k in enumerate(REF_ORDER, start=1):
        st.append(B.P_(B.fmt_ref(k, i), ST["ref"]))
    return st


def main():
    no = int(sys.argv[1])
    teams = json.load(open(sys.argv[2], encoding="utf-8"))
    out = sys.argv[3] if len(sys.argv) > 3 else "Team_Brief_Project_%02d.pdf" % no
    team = teams[str(no)]
    B.COVER_SUB = "Research Team Brief • Project %d" % no
    B.COVER_TAGLINE = "What to do, step by step"
    B.COVER_FOR = "First authors and co-authors, Project %d" % no
    B.COVER_DOC = "Team brief"
    B.COVER_FOOT = "Emergency Medicine Club, Majmaah University. For the project team."
    B.FOOTER_TEXT = "Emergency Medicine Club  |  Team brief, Project %d" % no
    st = story(no, team)
    for k in REF_ORDER:
        assert k in B.REFS, k
    doc = B.PortfolioDoc(out)
    doc.multiBuild(st, canvasmaker=B.NumberedCanvas)
    print("written", out, "refs:", len(REF_ORDER))


if __name__ == "__main__":
    main()
