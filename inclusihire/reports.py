"""Generate downloadable TXT, DOCX and PDF audit reports."""
from io import BytesIO
from xml.sax.saxutils import escape
from docx import Document
from docx.shared import Inches, RGBColor
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from .schemas import AuditResult
from .scoring import calculate_inclusivity_score, score_label


def report_text(result: AuditResult) -> str:
    score = calculate_inclusivity_score(result.flags)
    lines = [
        "INCLUSIHIRE AI | JOB DESCRIPTION AUDIT", "=" * 48,
        f"Role: {result.role_title}", f"Inclusivity score: {score}/100 ({score_label(score)})",
        f"Clarity & readability: {result.clarity_score}/100", f"Bias flags detected: {len(result.flags)}",
        "", "EXECUTIVE SUMMARY", result.summary, "", "CLARITY ASSESSMENT", result.clarity_rationale,
        "", "DETECTED FINDINGS"
    ]
    if not result.flags:
        lines.append("No evidence-backed bias or exclusion flags were identified in the supplied text.")
    for index, flag in enumerate(result.flags, 1):
        lines += [f"{index}. {flag.phrase}", f"Category: {flag.category} | Severity: {flag.severity}",
                  f"Why it matters: {flag.explanation}", f"Potential candidate impact: {flag.candidate_impact}",
                  f"Suggested replacement: {flag.replacement}", f"Rationale: {flag.replacement_rationale}", ""]
    lines += ["INCLUSIVE REWRITE", result.rewritten_jd, "", "BEHAVIOURAL INTERVIEW QUESTIONS"]
    for index, q in enumerate(result.interview_questions, 1):
        lines += [f"{index}. [{q.competency}] {q.question}", f"Strong answer: {q.strong_answer}",
                  "Evaluation indicators: " + "; ".join(q.evaluation_indicators), ""]
    lines += ["", "NOTE", "AI-assisted guidance only. Scores are indicators, not validated measures of hiring fairness or legal advice. Review recommendations with qualified HR and legal professionals where appropriate."]
    return "\n".join(lines)


def make_txt(result: AuditResult) -> bytes:
    return report_text(result).encode("utf-8")


def make_docx(result: AuditResult) -> bytes:
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    title = doc.add_heading("InclusiHire AI", 0)
    title.runs[0].font.color.rgb = RGBColor(20, 47, 79)
    doc.add_paragraph("Job Description Bias & Inclusion Audit", style="Subtitle")
    score = calculate_inclusivity_score(result.flags)
    doc.add_heading(result.role_title, level=1)
    table = doc.add_table(rows=1, cols=3)
    table.style = "Light Shading Accent 1"
    for cell, text in zip(table.rows[0].cells, [f"Inclusivity\n{score}/100", f"Clarity\n{result.clarity_score}/100", f"Flags\n{len(result.flags)}"]):
        cell.text = text
    doc.add_heading("Executive summary", level=1)
    doc.add_paragraph(result.summary)
    doc.add_heading("Clarity assessment", level=1)
    doc.add_paragraph(result.clarity_rationale)
    doc.add_heading("Detected findings", level=1)
    if not result.flags:
        doc.add_paragraph("No evidence-backed bias or exclusion flags were identified in the supplied text.")
    for flag in result.flags:
        doc.add_heading(flag.phrase, level=2)
        doc.add_paragraph(f"{flag.category} · {flag.severity}")
        for label, value in [("Why it matters", flag.explanation), ("Potential candidate impact", flag.candidate_impact),
                             ("Suggested replacement", flag.replacement), ("Rationale", flag.replacement_rationale)]:
            p = doc.add_paragraph()
            p.add_run(label + ": ").bold = True
            p.add_run(value)
    doc.add_heading("Inclusive rewritten job description", level=1)
    for paragraph in result.rewritten_jd.splitlines():
        if paragraph.strip():
            doc.add_paragraph(paragraph.strip())
    doc.add_heading("Behavioural interview questions", level=1)
    for i, q in enumerate(result.interview_questions, 1):
        doc.add_heading(f"{i}. {q.competency}", level=2)
        doc.add_paragraph(q.question)
        p = doc.add_paragraph()
        p.add_run("Strong answer: ").bold = True
        p.add_run(q.strong_answer)
        p = doc.add_paragraph()
        p.add_run("Evaluation indicators: ").bold = True
        p.add_run("; ".join(q.evaluation_indicators))
    doc.add_paragraph("AI-assisted guidance only. Scores are indicators, not validated measures of hiring fairness or legal advice.")
    output = BytesIO()
    doc.save(output)
    return output.getvalue()


def make_pdf(result: AuditResult) -> bytes:
    output = BytesIO()
    doc = SimpleDocTemplate(output, pagesize=A4, rightMargin=17*mm, leftMargin=17*mm, topMargin=16*mm, bottomMargin=16*mm)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="IHTitle", parent=styles["Title"], textColor=colors.HexColor("#142F4F"), fontSize=23, leading=27, spaceAfter=5))
    styles.add(ParagraphStyle(name="IHSection", parent=styles["Heading2"], textColor=colors.HexColor("#087F82"), spaceBefore=13, spaceAfter=6))
    styles.add(ParagraphStyle(name="IHBody", parent=styles["BodyText"], fontSize=9, leading=13, spaceAfter=5))
    story = [Paragraph("InclusiHire AI", styles["IHTitle"]), Paragraph("Job Description Bias & Inclusion Audit", styles["BodyText"]), Spacer(1, 8), Paragraph(escape(result.role_title), styles["Heading1"])]
    score = calculate_inclusivity_score(result.flags)
    metrics = [["Inclusivity", "Clarity", "Bias flags"], [f"{score}/100 · {score_label(score)}", f"{result.clarity_score}/100", str(len(result.flags))]]
    table = Table(metrics, colWidths=[55*mm]*3)
    table.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#EAF2F5")), ("TEXTCOLOR", (0,0), (-1,0), colors.HexColor("#142F4F")), ("GRID", (0,0), (-1,-1), .4, colors.HexColor("#D8E2E8")), ("PADDING", (0,0), (-1,-1), 8), ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold")]))
    story += [table, Paragraph("Executive summary", styles["IHSection"]), Paragraph(escape(result.summary), styles["IHBody"]), Paragraph("Clarity assessment", styles["IHSection"]), Paragraph(escape(result.clarity_rationale), styles["IHBody"]), Paragraph("Detected findings", styles["IHSection"])]
    if not result.flags:
        story.append(Paragraph("No evidence-backed bias or exclusion flags were identified in the supplied text.", styles["IHBody"]))
    for i, flag in enumerate(result.flags, 1):
        story.append(Paragraph(f"{i}. {escape(flag.phrase)}", styles["Heading3"]))
        story.append(Paragraph(f"<b>{escape(flag.category)} · {escape(flag.severity)}</b>", styles["IHBody"]))
        for label, value in [("Why it matters", flag.explanation), ("Potential candidate impact", flag.candidate_impact), ("Suggested replacement", flag.replacement), ("Rationale", flag.replacement_rationale)]:
            story.append(Paragraph(f"<b>{label}:</b> {escape(value)}", styles["IHBody"]))
    story.append(Paragraph("Inclusive rewritten job description", styles["IHSection"]))
    for paragraph in result.rewritten_jd.splitlines():
        if paragraph.strip():
            story.append(Paragraph(escape(paragraph.strip()), styles["IHBody"]))
    story.append(Paragraph("Behavioural interview questions", styles["IHSection"]))
    for i, q in enumerate(result.interview_questions, 1):
        story.append(Paragraph(f"{i}. {escape(q.competency)}", styles["Heading3"]))
        story.append(Paragraph(escape(q.question), styles["IHBody"]))
        story.append(Paragraph(f"<b>Strong answer:</b> {escape(q.strong_answer)}", styles["IHBody"]))
        story.append(Paragraph(f"<b>Evaluation indicators:</b> {escape('; '.join(q.evaluation_indicators))}", styles["IHBody"]))
    story += [Spacer(1, 10), Paragraph("AI-assisted guidance only. Scores are indicators, not validated measures of hiring fairness or legal advice.", styles["Italic"])]
    doc.build(story)
    return output.getvalue()
