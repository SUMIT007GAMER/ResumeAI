
from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
    KeepTogether
)


def generate_analysis_report(data):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontSize=25,
        textColor=colors.HexColor("#4338CA"),
        alignment=TA_CENTER,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="SectionHeading",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#312E81"),
        spaceBefore=15,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="SmallText",
        parent=styles["Normal"],
        fontSize=9,
        leading=13
    ))

    styles.add(ParagraphStyle(
        name="SubHeading",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        spaceBefore=7,
        spaceAfter=4
    ))

    story = []

    # Report heading
    story.append(Paragraph("ResumeAI", styles["ReportTitle"]))

    story.append(Paragraph(
        "AI-Powered Resume Analysis Report",
        ParagraphStyle(
            name="Subtitle",
            parent=styles["Normal"],
            alignment=TA_CENTER,
            fontSize=12
        )
    ))

    story.append(Spacer(1, 15))

    story.append(HRFlowable(
        width="100%",
        color=colors.HexColor("#C7D2FE"),
        thickness=1
    ))

    story.append(Spacer(1, 15))

    # Basic details
    filename = escape(str(data.get("filename", "Resume")))
    report_date = datetime.now().strftime("%d %B %Y, %I:%M %p")

    story.append(Paragraph(
        f"<b>Resume:</b> {filename}",
        styles["Normal"]
    ))

    story.append(Paragraph(
        f"<b>Report generated:</b> {report_date}",
        styles["Normal"]
    ))

    story.append(Spacer(1, 15))

    # 1. ATS Analysis
    story.append(Paragraph(
        "1. ATS Readiness Analysis",
        styles["SectionHeading"]
    ))

    ats_score = data.get("ats_score")
    ats_rating = escape(str(data.get("ats_rating") or "Not available"))

    if ats_score is not None:

        story.append(Paragraph(
            f"<b>ATS Readiness Score: {ats_score}/100</b>",
            styles["Heading2"]
        ))

        story.append(Paragraph(
            f"Rating: {ats_rating}",
            styles["Normal"]
        ))

    else:

        story.append(Paragraph(
            "ATS analysis has not been performed.",
            styles["Normal"]
        ))

    # 2. Technical Skills
    story.append(Paragraph(
        "2. Technical Skills Analysis",
        styles["SectionHeading"]
    ))

    skills = data.get("skills") or {}

    story.append(Paragraph(
        f"<b>Total detected skills:</b> {data.get('total_skills') or 0}",
        styles["Normal"]
    ))

    for category, skill_list in skills.items():

        safe_category = escape(str(category))
        safe_skills = escape(", ".join(map(str, skill_list)))

        story.append(Spacer(1, 6))

        story.append(Paragraph(
            f"<b>{safe_category}</b>",
            styles["Normal"]
        ))

        story.append(Paragraph(
            safe_skills,
            styles["SmallText"]
        ))

    if not skills:

        story.append(Paragraph(
            "No skill information available.",
            styles["Normal"]
        ))

    # 3. Job Compatibility
    story.append(Paragraph(
        "3. Job Compatibility Analysis",
        styles["SectionHeading"]
    ))

    keyword_match = data.get("keyword_match")
    semantic_match = data.get("semantic_match")

    story.append(Paragraph(
        f"<b>Keyword Match:</b> "
        f"{str(keyword_match) + '%' if keyword_match is not None else 'Not available'}",
        styles["Normal"]
    ))

    story.append(Paragraph(
        f"<b>Semantic AI Similarity:</b> "
        f"{str(semantic_match) + '%' if semantic_match is not None else 'Not available'}",
        styles["Normal"]
    ))

    semantic_rating = data.get("semantic_rating")

    if semantic_rating:
        story.append(Paragraph(
            f"<b>Semantic Match Rating:</b> {escape(str(semantic_rating))}",
            styles["Normal"]
        ))

    # Matched skills
    matched_skills = data.get("matched_skills") or []

    story.append(Spacer(1, 8))

    story.append(Paragraph(
        "<b>Matched Job Skills</b>",
        styles["SubHeading"]
    ))

    if matched_skills:

        story.append(Paragraph(
            escape(", ".join(map(str, matched_skills))),
            styles["SmallText"]
        ))

    else:

        story.append(Paragraph(
            "No matched skill information available.",
            styles["SmallText"]
        ))

    # Missing skills
    missing_skills = data.get("missing_skills") or []

    story.append(Spacer(1, 8))

    story.append(Paragraph(
        "<b>Missing Job Skills</b>",
        styles["SubHeading"]
    ))

    if missing_skills:

        story.append(Paragraph(
            escape(", ".join(map(str, missing_skills))),
            styles["SmallText"]
        ))

    else:

        story.append(Paragraph(
            "No missing skill information available.",
            styles["SmallText"]
        ))

    # Job description
    job_description = data.get("job_description")

    if job_description:

        story.append(Spacer(1, 8))

        story.append(Paragraph(
            "<b>Analyzed Job Description:</b>",
            styles["SubHeading"]
        ))

        safe_description = escape(str(job_description))
        safe_description = safe_description.replace("\n", "<br/>")

        story.append(Paragraph(
            safe_description,
            styles["SmallText"]
        ))

    # 4. ATS Breakdown
    breakdown = data.get("ats_breakdown") or {}

    if breakdown:

        story.append(Paragraph(
            "4. ATS Score Breakdown",
            styles["SectionHeading"]
        ))

        table_data = [["Category", "Score"]]

        for category, value in breakdown.items():

            if isinstance(value, dict):

                score = value.get("score", value.get("earned", "N/A"))
                maximum = value.get("maximum", value.get("max_score"))

                if maximum is not None:
                    score = f"{score}/{maximum}"

            else:

                score = value

            table_data.append([
                Paragraph(escape(str(category)), styles["SmallText"]),
                Paragraph(escape(str(score)), styles["SmallText"])
            ])

        table = Table(
            table_data,
            colWidths=[110 * mm, 45 * mm],
            repeatRows=1
        )

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4338CA")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E5E7EB")),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
        ]))

        story.append(table)

    # 5. Improvement Suggestions
    story.append(Paragraph(
        "5. Improvement Suggestions",
        styles["SectionHeading"]
    ))

    ats_suggestions = data.get("suggestions") or []
    job_suggestions = data.get("job_suggestions") or []

    all_suggestions = []

    for suggestion in ats_suggestions + job_suggestions:
        if suggestion not in all_suggestions:
            all_suggestions.append(suggestion)

    if all_suggestions:

        for suggestion in all_suggestions:

            story.append(Paragraph(
                "• " + escape(str(suggestion)),
                styles["SmallText"]
            ))

            story.append(Spacer(1, 5))

    else:

        story.append(Paragraph(
            "No improvement suggestions are currently available.",
            styles["SmallText"]
        ))

    # Disclaimer
    story.append(Spacer(1, 20))

    story.append(HRFlowable(
        width="100%",
        color=colors.HexColor("#E5E7EB"),
        thickness=1
    ))

    story.append(Spacer(1, 10))

    story.append(Paragraph(
        "Disclaimer: ResumeAI provides estimated ATS readiness, "
        "keyword matching and AI-based similarity results. "
        "These results do not guarantee selection or interview shortlisting. "
        "Semantic similarity is not a hiring probability.",
        styles["SmallText"]
    ))

    story.append(Spacer(1, 10))

    story.append(Paragraph(
        "Generated by ResumeAI | AI-Powered Resume Analyzer",
        ParagraphStyle(
            name="Footer",
            parent=styles["SmallText"],
            alignment=TA_CENTER,
            textColor=colors.HexColor("#6B7280")
        )
    ))

    document.build(story)

    pdf_bytes = buffer.getvalue()
    buffer.close()

    return pdf_bytes
