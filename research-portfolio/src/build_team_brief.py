# -*- coding: utf-8 -*-
"""Build research team briefs.

Usage:
  python3 build_team_brief.py <teams.json> <out_dir>            # all: combined file + 15 single files
  python3 build_team_brief.py <teams.json> <out_dir> <project>  # one project only

teams.json holds the rosters (kept outside the repository):
  {"10": {"first": ["Name 1", "Name 2", "Name 3"], "co": ["Name", ...]}, ...}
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
from team_briefs import BRIEFS, COMMON, DELIVERABLE_TOOL, PHASES, ROLE_2  # noqa: E402

IDEAS = [i for a in AREAS for i in a["ideas"]]

ST = dict(
    h=ParagraphStyle("bh", fontName="Head-Bold", fontSize=14, leading=18, textColor=B.NAVY, spaceBefore=10, spaceAfter=4),
    p=ParagraphStyle("bp", parent=B.ST["body"], fontSize=10.3, leading=14.4),
    li=ParagraphStyle("bli", parent=B.ST["body_left"], fontSize=10.2, leading=14),
    ref=ParagraphStyle("br", parent=B.ST["ref"], fontSize=8.8, leading=11.4),
    link=ParagraphStyle("lk", fontName="Head-Bold", fontSize=9.5, leading=12, textColor=B.TEAL),
    cell=ParagraphStyle("ic", parent=B.ST["tcell"], fontSize=8.8, leading=11.2),
)


class Citer:
    def __init__(self):
        self.order = []

    def __call__(self, text):
        def rep(m):
            k = m.group(1)
            assert k in B.REFS, k
            if k not in self.order:
                self.order.append(k)
            return '<font color="%s">[%d]</font>' % (B.LINK, self.order.index(k) + 1)
        return re.sub(r"\{(\w+)\}", rep, text)


class Box(B.Flowable):
    def wrap(self, aw, ah):
        return 10, 12

    def draw(self):
        self.canv.setStrokeColor(B.NAVY)
        self.canv.setLineWidth(0.9)
        self.canv.rect(0, 1, 9, 9, stroke=1, fill=0)


def H(n, text):
    return [CondPageBreak(3.5 * cm), B.P_('<font color="#1A8A87">%d.</font>&nbsp; %s' % (n, text), ST["h"]),
            B.Rule(thickness=0.8, space=2)]


def checklist(items):
    t = Table([[Box(), B.P_(x, ST["li"])] for x in items], colWidths=[0.8 * cm, B.CONTENT_W - 0.8 * cm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.4, B.RULE),
                           ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return t


def brief_story(no, team, linked=False):
    idea = IDEAS[no - 1]
    b = BRIEFS[no]
    kind = b["type"]
    c = Citer()
    bul = lambda items, numbered=False: (B.numbered if numbered else B.bullets)([c(t) for t in items], style=ST["li"])  # noqa: E731
    kv = lambda rows, w1=3.4 * cm: B.data_table(None, [("<b>%s</b>" % x, c(y)) for x, y in rows], [w1, B.CONTENT_W - w1], pad=4)  # noqa: E731

    st = [B.Anchor("Project %d: %s" % (no, idea["title"][:60]), 0, "brief%d" % no)]
    if linked:
        st.append(B.P_('<a href="#index" color="%s">&#8592; Back to list of projects</a>' % B.LINK, ST["link"]))
        st.append(Spacer(1, 4))
    banner = Table([[B.P_('<font name="Head-Bold" size="9" color="#8FD3CF">RESEARCH TEAM BRIEF &#8226; PROJECT %02d</font>' % no, "body_left")],
                    [B.P_(idea["title"], ParagraphStyle("t", fontName="Head-Bold", fontSize=15, leading=19, textColor=B.colors.white))]],
                   colWidths=[B.CONTENT_W])
    banner.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), B.NAVY),
                                ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                                ("TOPPADDING", (0, 0), (0, 0), 10), ("BOTTOMPADDING", (0, -1), (-1, -1), 12),
                                ("LINEBELOW", (0, -1), (-1, -1), 3, B.TEAL)]))
    st += [banner, Spacer(1, 6), BS.ar_para(idea["title_ar"], B.CONTENT_W), Spacer(1, 6)]
    st.append(kv([
        ("First authors", "<br/>".join("%d. %s" % (i + 1, n) for i, n in enumerate(team["first"]))),
        ("Co-authors", ", ".join(team["co"])),
        ("Supervisor", "To be assigned"),
        ("Study design", b["design"]),
        ("Approvals", b["approvals"]),
    ]))

    n = 1
    st += H(n, "Why we chose this project")
    st += [B.P_(c(t), ST["p"]) for t in b["why"]]

    n += 1; st += H(n, "What we expect from your team")
    st.append(B.P_("By the end of the project, the team should hand in:", ST["p"]))
    st.append(bul([
        "A signed authorship agreement (order of names and each person's role).",
        "Final research questions and objectives, agreed with your supervisor.",
        "A full research protocol.",
        DELIVERABLE_TOOL[kind],
        "All approvals listed above, in writing.",
        "A clean, anonymous dataset and the statistical analysis.",
        "A manuscript ready for journal submission, written to the STROBE checklist {strobe2007}, and a conference abstract.",
    ], numbered=True))
    st.append(KeepTogether([
        B.P_("Deadlines are open for now. Agree a realistic timeline with the club leadership at your first meeting; the phases below are a guide.", ST["p"]),
        B.data_table(["Phase", "What happens", "Typical time"], PHASES[kind], [3.0 * cm, B.CONTENT_W - 6.0 * cm, 3.0 * cm], pad=3)]))

    n += 1; st += H(n, "Before you start")
    st.append(bul([
        "<b>Hold a kick-off meeting</b> with all first authors and co-authors. Agree roles (section 10) and sign the authorship agreement.",
        "<b>Take the NCBE research ethics course</b> and keep the certificate; the university's ethics committee requires it {mu_irb_req}.",
        "<b>Confirm the gap.</b> Run a structured search in PubMed and Google Scholar (the Saudi Digital Library gives access to more databases). Suggested search: <font name=\"Body-Italic\">%s</font>. If you find a study that already answers your question, tell the club leadership before going further." % b["search"],
        "<b>Set up your tools:</b> a shared folder, Zotero for references, and the software you will use to collect data.",
        "<b>Meet your supervisor</b> once assigned, and agree how often you will meet.",
    ]))

    n += 1; st += H(n, "Your research questions and objectives")
    st.append(B.P_("These are a <b>starting draft</b>. Your team decides the final version with your supervisor. Keep the questions specific and measurable.", ST["p"]))
    st.append(B.P_("<b>Draft research questions</b>", ST["li"]))
    st.append(bul(b["rq"], numbered=True))
    st.append(B.P_("<b>Primary objective.</b> " + c(b["obj_primary"]), ST["p"]))
    st.append(B.P_("<b>Secondary objectives</b>", ST["li"]))
    st.append(bul(b["obj_secondary"], numbered=True))
    if b.get("hypothesis"):
        st.append(B.P_("<b>Hypothesis (example).</b> " + c(b["hypothesis"]), ST["p"]))
    else:
        st.append(B.P_("<b>Hypothesis.</b> Not needed: this is mainly a descriptive study.", ST["p"]))

    n += 1; st += H(n, "Study design and participants")
    st.append(B.P_("<b>Design:</b> " + b["design"], ST["p"]))
    st.append(kv(b["population"], w1=2.6 * cm))
    st.append(Spacer(1, 4))
    st.append(B.P_("<b>Sample size.</b> " + c(b["sample"]), ST["p"]))

    n += 1; st += H(n, "Write the protocol")
    st.append(B.P_("The protocol is the document you submit for ethics approval. Keep it 6 to 10 pages with these sections:", ST["p"]))
    st.append(bul([
        "Title, team and supervisor",
        "Background and the research gap (with references)",
        "Research questions, objectives and hypothesis",
        "Methods: design, setting, participants, sampling, sample size",
        "Your questionnaire or data collection form, and how it was checked",
        "Data collection, data protection and storage",
        "Statistical analysis plan",
        "Ethical considerations: consent, anonymity, risks",
        "Timeline and budget",
        "References and appendices (questionnaire or form, consent page)",
    ]))

    n += 1; st += H(n, b["tool_title"])
    st.append(bul(b["tool"]))
    st.append(B.P_("<b>Before you use it</b>", ST["li"]))
    st.append(bul(b["tool_steps"]))

    n += 1; st += H(n, "Get the approvals")
    st.append(B.P_("<b>Majmaah University ethics committee</b>", ST["li"]))
    st.append(bul(COMMON["ethics_university"]))
    st.append(B.P_("<b>Other permissions</b>", ST["li"]))
    if b["permissions"]:
        st.append(bul(b["permissions"]))
    else:
        st.append(B.P_("None expected for an anonymous online survey of the public. Confirm this with the ethics committee.", ST["p"]))
    st.append(B.callout("<b>Important.</b> " + " ".join(COMMON["data_rules"]), bg=B.colors.HexColor("#FDF3E7"),
                        border=B.colors.HexColor("#C77B1A")))

    n += 1; st += H(n, "Collect, analyse and write")
    st.append(B.P_("<b>Data collection.</b> " + c(b["collect"]), ST["p"]))
    st.append(B.P_("<b>Analysis</b>", ST["li"]))
    st.append(bul(b["analysis"] + ["Report the results using the STROBE checklist {strobe2007}."]))
    st.append(B.P_("<b>Writing and publishing.</b> " + c(b["targets"]) + " Check each journal's co-first authorship policy and fees. Prepare a short abstract for a national emergency medicine or student research conference.", ST["p"]))

    n += 1; st += H(n, "Suggested roles")
    co_role = {"survey": "Literature search and references (Zotero), distributing the survey and reminders, data checking, drafting assigned sections.",
               "records": "Literature search and references (Zotero), helping with extraction under supervision, double-checking records, drafting assigned sections.",
               "bedside": "Literature search and references (Zotero), screening shifts after training, checking data entry, drafting assigned sections."}[kind]
    st.append(B.data_table(["Role", "Responsibilities"], [
        ("First author 1", "Team lead and main applicant: protocol, ethics submission, contact with supervisor and other bodies, timeline."),
        ("First author 2", ROLE_2[kind]),
        ("First author 3", "Analysis: data cleaning, statistics with the biostatistician, tables and figures."),
        ("All first authors", "Write the introduction and discussion together; review the full manuscript."),
        ("Co-authors", co_role),
    ], [3.4 * cm, B.CONTENT_W - 3.4 * cm], pad=4))
    st.append(Spacer(1, 4))
    st.append(B.P_("<b>Authorship</b>", ST["li"]))
    st.append(bul(COMMON["authorship"]))

    n += 1; st += H(n, "Checklist")
    collect_item = {"survey": "Data collected; response rate recorded",
                    "records": "Data extracted; log of records screened and included kept",
                    "bedside": "Screening completed; log of eligible and screened patients kept"}[kind]
    items = ["Kick-off meeting held; roles agreed; authorship agreement signed",
             "NCBE research ethics certificates obtained",
             "Gap confirmed with a structured literature search",
             "Research questions and objectives approved by the supervisor",
             "Protocol written"] + b.get("check_extra", []) + [b["check_tool"], "Ethics approval received"]
    if b["permissions"]:
        items.append("All other permissions received")
    items += [collect_item, "Analysis completed with the biostatistician",
              "Manuscript drafted (STROBE) and reviewed by the supervisor",
              "Abstract submitted to a conference; manuscript submitted to a journal"]
    st.append(checklist(items))

    st.append(PageBreak())
    st.append(B.P_("References", ST["h"]))
    st.append(B.Rule(thickness=0.8, space=2))
    for i, k in enumerate(c.order, start=1):
        st.append(B.P_(B.fmt_ref(k, i), ST["ref"]))
    if linked:
        st.append(Spacer(1, 8))
        st.append(B.P_('<a href="#index" color="%s">&#8592; Back to list of projects</a>' % B.LINK, ST["link"]))
    st.append(PageBreak())
    return st


def index_story(teams):
    st = [B.Anchor("List of projects", 0, "index"),
          B.P_("Research Projects 2026–2027", ParagraphStyle("it", fontName="Head-Bold", fontSize=20, leading=24, textColor=B.NAVY)),
          B.Rule(),
          B.P_("Fifteen projects, one team each. Click <b>Open brief</b> to go to a team's brief. Each brief ends with a link back to this list.", ST["p"]),
          Spacer(1, 4)]
    rows = []
    for no in range(1, 16):
        t = teams[str(no)]
        rows.append([
            B.P_("<b>%d</b>" % no, ST["cell"]),
            B.P_("<b>%s</b>" % IDEAS[no - 1]["title"], ST["cell"]),
            B.P_("<br/>".join(t["first"]), ST["cell"]),
            B.P_(", ".join(t["co"]), ST["cell"]),
            B.P_('<a href="#brief%d" color="%s"><b>Open brief &#8594;</b></a>' % (no, B.LINK), ST["cell"]),
        ])
    w = [0.7 * cm, 5.8 * cm, 3.9 * cm, 4.0 * cm]
    w.append(B.CONTENT_W - sum(w))
    st.append(B.data_table(["#", "Research title", "First authors", "Co-authors", ""], rows, w, pad=4))
    st.append(PageBreak())
    return st


def set_cover(sub, foot, for_, doc):
    B.COVER_SUB = sub
    B.COVER_TAGLINE = "What to do, step by step"
    B.COVER_FOR = for_
    B.COVER_DOC = doc
    B.COVER_FOOT = "Emergency Medicine Club, Majmaah University. For the project teams."
    B.FOOTER_TEXT = foot


def build_one(no, teams, out):
    set_cover("Research Team Brief • Project %d" % no, "Emergency Medicine Club  |  Team brief, Project %d" % no,
              "First authors and co-authors, Project %d" % no, "Team brief")
    def story():
        return ([NextPageTemplate("main"), PageBreak()] + brief_story(no, teams[str(no)]))[:-1]
    B.build_doc(out, story)


def build_all(teams, out):
    set_cover("Research Team Briefs • All 15 Projects", "Emergency Medicine Club  |  Research team briefs 2026–2027",
              "First authors and co-authors of all projects", "List of projects with linked team briefs")
    def story():
        st = [NextPageTemplate("main"), PageBreak()] + index_story(teams)
        for no in range(1, 16):
            st += brief_story(no, teams[str(no)], linked=True)
        return st[:-1]
    B.build_doc(out, story)


def main():
    teams = json.load(open(sys.argv[1], encoding="utf-8"))
    out_dir = sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    if len(sys.argv) > 3:
        no = int(sys.argv[3])
        p = os.path.join(out_dir, "Team_Brief_Project_%02d.pdf" % no)
        build_one(no, teams, p)
        print("written", p)
        return
    p = os.path.join(out_dir, "EM_Club_Research_Team_Briefs_All_Projects.pdf")
    build_all(teams, p)
    print("written", p)
    for no in range(1, 16):
        build_one(no, teams, os.path.join(out_dir, "Team_Brief_Project_%02d.pdf" % no))
    print("written 15 single briefs")


if __name__ == "__main__":
    main()
