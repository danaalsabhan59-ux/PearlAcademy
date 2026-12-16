# -*- coding: utf-8 -*-
"""Per-project team brief content (no personal data; team rosters are loaded
from a local JSON file at build time).

Text uses ReportLab mini-markup; {refkey} marks a citation from refs.py.
"""

# Shared text used by every brief -------------------------------------------
COMMON = dict(
    ethics_university=[
        "Majmaah University's research ethics committee asks for: an <b>IRB application</b>, a <b>consent form</b> (for an online survey, an information page with a consent tick box), the <b>research proposal</b>, and the <b>CVs</b> of the researchers {mu_irb_req}.",
        "The main applicant must pass the <b>online research ethics course of the National Committee of Bioethics (NCBE)</b> and attach the certificate {mu_irb_req}. We recommend all three first authors take it.",
        "Applications are submitted online through the committee's <i>Forms and Documents</i> page, which also lists the phone number and email for questions {mu_forms}.",
        "The university's guidance is undated, so confirm the current checklist with the committee before you submit. Ask whether your faculty supervisor must be named as principal investigator.",
    ],
    authorship=[
        "Each listed author should meet all four ICMJE criteria: a substantial contribution to design, data collection or analysis; drafting or critically revising the paper; approving the final version; and agreeing to be accountable for the work {icmje}. People who help without meeting all four are acknowledged, not listed.",
        "The three first authors will be marked as <i>co-first authors (equal contribution)</i>. Not every journal accepts three; check the journal's instructions before submission. If only two are allowed, the order agreed at the start applies.",
        "The faculty supervisor is usually the last and corresponding author.",
    ],
    data_rules=[
        "<b>Do not collect any data before written ethics approval</b> (and hospital permission where needed) is in your hands.",
        "Do not record names, ID numbers, phone numbers or file numbers in the research dataset.",
        "Store data in one password-protected location that only the team can access. Do not share raw data on WhatsApp groups.",
    ],
)

# Project-specific content ----------------------------------------------------
BRIEFS = {
    10: dict(
        why=[
            "Patients with sickle cell disease (SCD) often come to the ED in severe pain, and some are labelled as drug-seeking. That label can delay pain relief. International guidelines call for rapid analgesia in a vaso-occlusive crisis {brandow2020}.",
            "In a Saudi cohort, 9% of adults with SCD were diagnosed with opioid use disorder {alzahrani2020}. So misuse exists, but it is a minority. In a large US survey, ED providers with more negative attitudes toward SCD patients were less likely to follow guideline-based pain management {glassberg2013}.",
            "Saudi studies have looked at opioid prescribing, but none has asked ED staff how they decide that a patient is misusing opioids, how common they think misuse is, or whether these views slow down pain relief. That is the gap your study fills.",
        ],
        deliverables=[
            "A signed authorship agreement (order of names and each person's role).",
            "Final research questions and objectives, agreed with your supervisor.",
            "A full research protocol.",
            "A tested questionnaire (with permission to use any published scale).",
            "Ethics approval from Majmaah University, and permission from each participating hospital.",
            "A clean, anonymous dataset and the statistical analysis.",
            "A manuscript ready for journal submission, written to the STROBE checklist {strobe2007}, and a conference abstract.",
        ],
        rq=[
            "How do ED physicians and nurses in Saudi Arabia decide that a patient with SCD in a pain crisis may be misusing opioids?",
            "What do they know about recommended pain management in vaso-occlusive crisis, and how common do they believe opioid use disorder is in SCD?",
            "Are negative attitudes, or suspicion of misuse, linked to choices that delay analgesia in case scenarios?",
        ],
        objectives_primary="To measure attitudes of ED physicians and nurses toward patients with SCD using a validated scale.",
        objectives_secondary=[
            "To describe the cues staff use to judge that a patient may be misusing opioids.",
            "To compare staff estimates of opioid use disorder in SCD with the 9% reported in a Saudi cohort {alzahrani2020}.",
            "To assess knowledge of guideline recommendations for timely analgesia {brandow2020}.",
            "To identify factors (profession, years of experience, SCD training, hospital type) linked to negative attitudes and to choices that delay analgesia.",
        ],
        hypothesis="H0: Attitude scores do not differ between ED physicians and nurses. H1: They differ. (A US multicentre study found differences between the two groups {freiermuth2014}.)",
        design="Cross-sectional survey of ED physicians and nurses (knowledge, attitudes and practices).",
        approvals="Majmaah University ethics committee, plus permission from each participating hospital",
        population=[
            ("Who", "ED physicians (interns, residents, specialists, consultants) and ED nurses."),
            ("Where", "EDs in the Riyadh Region, including King Khalid Hospital in Majmaah, plus other regions the team can reach."),
            ("Include", "Staff who have worked in an ED for at least 3 months and treat adult patients."),
            ("Exclude", "Administrative staff and staff who do not take part in pain management."),
            ("Sampling", "Invite all eligible staff in each participating ED (census), through department heads and nursing managers."),
        ],
        questionnaire=[
            "<b>Section A, background:</b> profession, grade, years in the ED, hospital type, region, previous SCD training.",
            "<b>Section B, attitudes:</b> the General Perceptions about Sickle Cell Disease Patients Scale, which has been validated in ED physicians and nurses {freiermuth2014}. Email the authors for permission before you use it.",
            "<b>Section C, knowledge:</b> 8 to 10 questions on vaso-occlusive crisis, recommended time to first analgesia {brandow2020}, and an item asking staff to estimate what percentage of adults with SCD have opioid use disorder.",
            "<b>Section D, judging misuse:</b> a list of possible cues (for example, asking for a specific opioid, frequent visits, calm appearance while reporting severe pain). Staff rate how much each cue makes them suspect misuse.",
            "<b>Section E, practice scenarios:</b> 3 or 4 short cases. Staff choose what they would do and how quickly they would give analgesia.",
        ],
        questionnaire_steps=[
            "Ask 2 or 3 EM consultants and one haematologist to review the questions (content validity).",
            "Pilot with 10 to 15 staff who will not be in the main sample; fix unclear items; measure time to complete (aim for under 12 minutes).",
            "Write the survey in English; prepare an Arabic version only if a pilot shows it is needed.",
            "<b>Wording matters.</b> Use 'opioid use disorder' or 'suspected opioid misuse', never 'addict'. Present the topic as clinical judgement, not as blame of patients or staff.",
        ],
        sample="With no reliable local estimate, assume 50% of staff hold negative attitudes, with 5% precision and 95% confidence: about 385 responses, or about 420 after allowing for incomplete forms. If the total number of ED staff you can reach is smaller, a statistician can apply a finite population correction. Confirm the final number with a biostatistician.",
        hospital_permission=[
            "Your participants are hospital staff, so each hospital must agree before you send the survey.",
            "King Khalid Hospital in Majmaah belongs to the Riyadh Second Health Cluster {moh_hospitals}. Contact the hospital's research or academic affairs office and ask whether university ethics approval is enough, or whether the cluster's ethics committee must also review the study.",
            "Repeat this step for every other hospital you add.",
        ],
        analysis=[
            "Describe the sample, attitude scores, knowledge scores and the most common misuse cues.",
            "Compare physicians with nurses (t-test or Mann-Whitney U, depending on the distribution).",
            "Use regression to find factors linked to negative attitudes, and to choosing delayed analgesia in the scenarios.",
            "Report the results using the STROBE checklist {strobe2007}.",
        ],
        roles=[
            ("First author 1", "Team lead and main applicant: protocol, ethics submission, contact with supervisor and hospitals, timeline."),
            ("First author 2", "Questionnaire: building it, permissions, expert review, pilot, managing data collection."),
            ("First author 3", "Analysis: data cleaning, statistics with the biostatistician, tables and figures."),
            ("All first authors", "Write the introduction and discussion together; review the full manuscript."),
            ("Co-authors", "Literature search and reference management (Zotero), survey distribution and reminders, data checking, drafting assigned sections."),
        ],
        targets="Possible journals: Saudi Journal of Emergency Medicine, International Journal of Emergency Medicine, BMC Emergency Medicine. Check each journal's co-first authorship policy and fees before choosing.",
        search_terms='("sickle cell" AND ("emergency department" OR emergency) AND (attitude* OR stigma OR "drug-seeking" OR "opioid misuse") AND (physician* OR nurse*))',
        refs_extra=[],
    ),
}

PHASES = [
    ("1. Set up", "Kick-off meeting, roles, authorship agreement, ethics course, confirm the gap.", "2 to 3 weeks"),
    ("2. Plan", "Final questions and objectives, protocol, questionnaire, expert review, pilot.", "4 to 6 weeks"),
    ("3. Approvals", "Ethics submission, revisions, hospital permissions.", "4 to 8 weeks"),
    ("4. Collect", "Send survey, two reminders, track responses.", "6 to 8 weeks"),
    ("5. Analyse", "Clean data, analysis with the statistician, tables.", "3 to 4 weeks"),
    ("6. Write", "Manuscript (STROBE), supervisor review, abstract, submission.", "4 to 6 weeks"),
]
