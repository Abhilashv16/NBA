from io import BytesIO
from datetime import datetime
from reportlab.lib import colors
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
)

def _verdict_label(score: float, coverage: float) -> str:
    if coverage < 30:
        return "Insufficient Evidence"
    if score >= 75:
        return "Strong Fit"
    if score >= 45:
        return "Partial Fit"
    return "Low Fit"

def create_summary_pdf(evaluations, role_title: str = "Target Role") -> BytesIO:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title="NBA Job Analyser - Candidate Summary",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=2,
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#475569"),
        spaceAfter=12,
    )
    section_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#1E293B"),
        spaceBefore=10,
        spaceAfter=6,
    )
    card_title_style = ParagraphStyle(
        "CardTitle",
        parent=styles["Heading3"],
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=2,
    )
    meta_style = ParagraphStyle(
        "MetaText",
        parent=styles["Normal"],
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#2563EB"),
        spaceAfter=4,
    )
    body_style = ParagraphStyle(
        "BodyTextClean",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#1F2937"),
        spaceAfter=4,
    )
    bullet_style = ParagraphStyle(
        "BulletClean",
        parent=styles["Normal"],
        fontSize=8.8,
        leading=12,
        leftIndent=10,
        textColor=colors.HexColor("#374151"),
        spaceAfter=2,
    )

    story = []
    generated_at = datetime.now().strftime("%d %b %Y, %I:%M %p")
    story.append(Paragraph("NBA Job Analyser — Candidate Evaluation Report", title_style))
    story.append(Paragraph(f"Role: <b>{role_title}</b> &nbsp;|&nbsp; Generated: {generated_at} &nbsp;|&nbsp; Candidates: {len(evaluations)}", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E1"), spaceAfter=10))

    # Ranked Summary Table
    story.append(Paragraph("1. Shortlist Overview", section_style))
    table_data = [["Rank", "Candidate", "Verdict", "Fit Score", "Coverage", "File"]]
    for idx, ev in enumerate(evaluations, start=1):
        fit = float(ev.fit_score or 0.0)
        cov = float(ev.evidence_coverage or 0.0)
        table_data.append([
            f"#{idx}",
            Paragraph(ev.candidate_name or ev.source_filename, body_style),
            _verdict_label(fit, cov),
            f"{fit:.1f} / 100",
            f"{cov:.1f}%",
            Paragraph(ev.source_filename, bullet_style),
        ])

    overview_table = Table(
        table_data,
        colWidths=[14 * mm, 44 * mm, 34 * mm, 24 * mm, 22 * mm, 36 * mm],
        repeatRows=1,
    )
    overview_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 8.5),
        ("ALIGN", (0, 0), (0, -1), "CENTER"),
        ("ALIGN", (3, 0), (4, -1), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(overview_table)
    story.append(Spacer(1, 10))

    # Detailed Candidate Profiles
    story.append(Paragraph("2. Candidate Summaries & Criterion Breakdown", section_style))
    for idx, ev in enumerate(evaluations, start=1):
        fit = float(ev.fit_score or 0.0)
        cov = float(ev.evidence_coverage or 0.0)
        verdict = _verdict_label(fit, cov)

        story.append(Paragraph(f"#{idx}. {ev.candidate_name or ev.source_filename}", card_title_style))
        story.append(Paragraph(
            f"Verdict: <b>{verdict}</b> &nbsp;|&nbsp; Fit Score: <b>{fit:.1f}/100</b> &nbsp;|&nbsp; Evidence Coverage: <b>{cov:.1f}%</b>",
            meta_style,
        ))
        story.append(Paragraph(ev.overall_summary or "No summary generated.", body_style))

        if ev.criteria:
            for c in ev.criteria:
                story.append(Paragraph(
                    f"• <b>{c.criterion}:</b> {c.status}" + (f" — <i>\"{c.evidence[:140]}\"</i>" if c.evidence else ""),
                    bullet_style,
                ))

        if ev.verification and ev.verification.flags:
            for flag in ev.verification.flags:
                story.append(Paragraph(f"• <b>Audit Flag:</b> {flag}", bullet_style))

        story.append(Spacer(1, 6))
        story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#E2E8F0"), spaceAfter=8))

    doc.build(story)
    buffer.seek(0)
    return buffer