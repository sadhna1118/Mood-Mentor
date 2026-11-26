"""Exportable summary reports generation (CSV, JSON, Markdown, PDF) with formula injection protection."""
import io
import json
import base64
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api.dependencies import get_async_db, get_current_user
from app.models.entities import User, EmotionLog, JournalNote, Recommendation, GeneratedReport
from app.schemas.reports import ReportGenerateRequest, ReportResponse
from app.security.sanitization import sanitize_for_csv
from app.security.crypto import decrypt_text

router = APIRouter(prefix="/reports", tags=["Exportable Reports"])


@router.post(
    "/generate",
    response_model=ReportResponse,
    summary="Generate downloadable summary report (CSV, JSON, Markdown, PDF)",
)
async def generate_report(
    payload: ReportGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """Generate exportable report adhering to formula-injection protection and non-diagnostic wording."""
    # Query emotion logs
    query = select(EmotionLog).where(EmotionLog.user_id == current_user.id)
    if payload.date_range_start:
        query = query.where(EmotionLog.created_at >= payload.date_range_start)
    if payload.date_range_end:
        query = query.where(EmotionLog.created_at <= payload.date_range_end)

    result = await db.execute(query.order_by(EmotionLog.created_at))
    logs = result.scalars().all()

    # Query recommendations
    rec_query = select(Recommendation).where(Recommendation.user_id == current_user.id)
    rec_res = await db.execute(rec_query)
    recs = rec_res.scalars().all()

    accepted_count = sum(1 for r in recs if r.status == "accepted")
    rejected_count = sum(1 for r in recs if r.status == "rejected")
    decided_count = accepted_count + rejected_count
    acceptance_rate = round((accepted_count / decided_count) * 100, 1) if decided_count > 0 else 0.0

    summary_metrics = {
        "user_email": current_user.email,
        "total_reflections": len(logs),
        "total_recommendations": len(recs),
        "accepted_recommendations": accepted_count,
        "rejected_recommendations": rejected_count,
        "acceptance_rate_percent": acceptance_rate,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "disclaimer": "Estimated emotional-tone signals for wellness reflection only. Not a medical or psychological diagnosis.",
    }

    timestamp_str = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    report_type = payload.report_type

    if report_type == "json":
        data = {
            "summary": summary_metrics,
            "reflections": [
                {
                    "id": str(l.id),
                    "created_at": l.created_at.isoformat(),
                    "primary_emotions": l.primary_emotions,
                    "vader_scores": l.vader_scores,
                    "is_uncertain": l.is_uncertain,
                    "safety_flag": l.safety_flag,
                }
                for l in logs
            ],
            "recommendations": [
                {
                    "title": r.title,
                    "category": r.category,
                    "status": r.status,
                    "responded_at": r.responded_at.isoformat() if r.responded_at else None,
                }
                for r in recs
            ],
        }
        content = json.dumps(data, indent=2)
        filename = f"moodmentor_report_{timestamp_str}.json"

    elif report_type == "csv":
        output = io.StringIO()
        # CSV header
        output.write("Date,Primary_Emotions,VADER_Compound,Uncertain,Safety_Escalation\n")
        for l in logs:
            date_val = sanitize_for_csv(l.created_at.strftime("%Y-%m-%d %H:%M"))
            emos_val = sanitize_for_csv("; ".join(l.primary_emotions))
            vader_val = sanitize_for_csv(str(l.vader_scores.get("compound", 0.0)))
            uncertain_val = sanitize_for_csv(str(l.is_uncertain))
            safety_val = sanitize_for_csv(str(l.safety_flag))
            output.write(f"{date_val},{emos_val},{vader_val},{uncertain_val},{safety_val}\n")
        content = output.getvalue()
        filename = f"moodmentor_report_{timestamp_str}.csv"

    elif report_type == "markdown":
        md_lines = [
            "# MoodMentor Personal Reflection Summary",
            "",
            "> **Notice:** This document summarizes self-directed wellness reflections and estimated emotional-tone signals. It is non-diagnostic and not medical advice.",
            "",
            f"- **User:** {current_user.full_name} ({current_user.email})",
            f"- **Generated:** {summary_metrics['generated_at']}",
            f"- **Total Reflections:** {summary_metrics['total_reflections']}",
            f"- **Suggestion Acceptance Rate:** {summary_metrics['acceptance_rate_percent']}% ({accepted_count}/{decided_count})",
            "",
            "## Emotional Reflection Log",
            "",
            "| Date | Primary Emotional Tone | VADER Polarity | Clarity Signal | Safety Flag |",
            "| :--- | :--- | :--- | :--- | :--- |",
        ]
        for l in logs:
            md_lines.append(
                f"| {l.created_at.strftime('%Y-%m-%d %H:%M')} | {', '.join(l.primary_emotions)} | "
                f"{l.vader_scores.get('compound', 0.0)} | {'Mixed' if l.is_uncertain else 'Clear'} | "
                f"{'Triggered' if l.safety_flag else 'No'} |"
            )
        content = "\n".join(md_lines)
        filename = f"moodmentor_report_{timestamp_str}.md"

    elif report_type == "pdf":
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        styles = getSampleStyleSheet()

        title_style = styles["Heading1"]
        body_style = styles["Normal"]
        disclaimer_style = ParagraphStyle("Disclaimer", parent=styles["Italic"], fontSize=8, textColor=colors.gray)

        story = [
            Paragraph("MoodMentor Personal Wellness Reflection Report", title_style),
            Spacer(1, 10),
            Paragraph(
                "Notice: This report contains estimated emotional-tone signals for personal wellness tracking only. "
                "It is non-diagnostic and does not replace medical or psychological consultation.",
                disclaimer_style,
            ),
            Spacer(1, 15),
            Paragraph(f"<b>User:</b> {current_user.full_name} ({current_user.email})", body_style),
            Paragraph(f"<b>Generated:</b> {summary_metrics['generated_at']}", body_style),
            Paragraph(f"<b>Total Reflections Recorded:</b> {summary_metrics['total_reflections']}", body_style),
            Paragraph(
                f"<b>Wellness Suggestions Acceptance:</b> {summary_metrics['acceptance_rate_percent']}%",
                body_style,
            ),
            Spacer(1, 15),
            Paragraph("<b>Recent Reflection History:</b>", styles["Heading3"]),
            Spacer(1, 5),
        ]

        table_data = [["Date", "Primary Emotions", "VADER Polarity", "Clarity Signal"]]
        for l in logs[:25]:  # limit for PDF layout
            table_data.append([
                l.created_at.strftime("%Y-%m-%d %H:%M"),
                ", ".join(l.primary_emotions),
                str(l.vader_scores.get("compound", 0.0)),
                "Mixed / Uncertain" if l.is_uncertain else "Clear Signal",
            ])

        t = Table(table_data, colWidths=[110, 180, 90, 110])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#3B82F6")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("ALIGN", (0, 0), (-1, -1), "LEFT"),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ]))
        story.append(t)

        doc.build(story)
        pdf_bytes = buffer.getvalue()
        content = base64.b64encode(pdf_bytes).decode("utf-8")
        filename = f"moodmentor_report_{timestamp_str}.pdf"

    # Save to generated_reports table
    report_record = GeneratedReport(
        user_id=current_user.id,
        report_type=report_type,
        date_range_start=payload.date_range_start,
        date_range_end=payload.date_range_end,
        summary_metrics=summary_metrics,
    )
    db.add(report_record)
    await db.flush()

    return ReportResponse(
        id=report_record.id,
        report_type=report_type,
        download_filename=filename,
        content=content,
        created_at=report_record.created_at,
        summary_metrics=summary_metrics,
    )
