import io
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

# Brand & Dimension Colors (matching docs/ui-ux-plan.md & styles.css)
PRIMARY = colors.HexColor('#3730A3')
SECONDARY = colors.HexColor('#0D9488')
SOFT_INDIGO = colors.HexColor('#EEF2FF')
BG_NEUTRAL = colors.HexColor('#F8FAFC')
BORDER = colors.HexColor('#E2E8F0')
TEXT_MAIN = colors.HexColor('#0F172A')
TEXT_MUTED = colors.HexColor('#475569')


def _safe(value):
    return escape(str(value or ''))


def build_ikigai_pdf(attempt, analysis):
    """Generates a styled A4 PDF report for a completed AssessmentAttempt."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=0.6 * inch,
        rightMargin=0.6 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
        title=f'Ikigai Career Report - Attempt {attempt.id}',
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'IkigaiTitle',
        parent=styles['Title'],
        fontName='Helvetica-Bold',
        fontSize=20,
        textColor=PRIMARY,
        alignment=0,
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        'IkigaiSubtitle',
        parent=styles['Normal'],
        fontSize=9.5,
        textColor=TEXT_MUTED,
        spaceAfter=10,
    )
    heading_style = ParagraphStyle(
        'IkigaiHeading',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12.5,
        textColor=TEXT_MAIN,
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        'IkigaiBody',
        parent=styles['Normal'],
        fontSize=9.5,
        leading=13.5,
        textColor=TEXT_MAIN,
        spaceAfter=4,
    )
    small_muted_style = ParagraphStyle(
        'IkigaiSmallMuted',
        parent=styles['Normal'],
        fontSize=8.5,
        leading=12,
        textColor=TEXT_MUTED,
    )
    cell_header_style = ParagraphStyle(
        'IkigaiCellHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        textColor=colors.white,
    )

    profile = getattr(attempt.user, 'profile', None)
    display_name = (profile.full_name if profile and profile.full_name else attempt.user.email or attempt.user.username)
    education = profile.education if profile and profile.education else 'Not specified'
    completed_str = (
        attempt.completed_at.strftime('%B %d, %Y')
        if attempt.completed_at
        else attempt.created_at.strftime('%B %d, %Y')
    )
    source_label = 'Powered by Gemini AI' if analysis.get('source') == 'gemini' else 'Rule-Based Match'

    story = []

    # --- Header Banner ---
    story.append(Paragraph('Ikigai Career Discovery Report', title_style))
    story.append(
        Paragraph(
            f'Prepared for <b>{_safe(display_name)}</b> ({_safe(education)}) &bull; '
            f'Completed {_safe(completed_str)} &bull; {_safe(source_label)}',
            subtitle_style,
        )
    )
    story.append(HRFlowable(width='100%', thickness=1.5, color=PRIMARY, spaceAfter=10))

    # --- Overall Alignment Banner ---
    overall_table = Table(
        [[
            Paragraph('<b>Overall Ikigai Alignment Score</b>', body_style),
            Paragraph(
                f'<font color="#3730A3" size="15"><b>{attempt.overall_score}%</b></font>',
                ParagraphStyle('RightScore', parent=body_style, alignment=2),
            ),
        ]],
        colWidths=[5.0 * inch, 2.0 * inch],
    )
    overall_table.setStyle(
        TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), SOFT_INDIGO),
            ('BOX', (0, 0), (-1, -1), 0.75, PRIMARY),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('LEFTPADDING', (0, 0), (-1, -1), 12),
            ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ])
    )
    story.append(overall_table)

    # --- 5-Dimension Score Breakdown ---
    story.append(Paragraph('5-Dimension Score Breakdown', heading_style))
    dim_rows = [
        [
            Paragraph('Dimension', cell_header_style),
            Paragraph('Score', cell_header_style),
            Paragraph('What It Reflects', cell_header_style),
        ],
        ['Interests', f'{attempt.interests_score}%', 'What you love doing'],
        ['Strengths', f'{attempt.strengths_score}%', 'What you are good at'],
        ['Values', f'{attempt.values_score}%', 'What matters most to you'],
        ['Opportunities', f'{attempt.opportunities_score}%', 'What the world needs'],
        ['Directions', f'{attempt.directions_score}%', 'Career alignment'],
    ]
    dim_table = Table(dim_rows, colWidths=[1.9 * inch, 1.0 * inch, 4.1 * inch])
    dim_table.setStyle(
        TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
            ('TEXTCOLOR', (0, 1), (-1, -1), TEXT_MAIN),
            ('FONTNAME', (0, 1), (1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 1), (-1, -1), 9.5),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_NEUTRAL]),
            ('GRID', (0, 0), (-1, -1), 0.5, BORDER),
            ('ALIGN', (1, 0), (1, -1), 'CENTER'),
            ('TOPPADDING', (0, 0), (-1, -1), 7),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ])
    )
    story.append(dim_table)

    # --- Personalized Insight & Next Step ---
    summary = analysis.get('summary', '')
    next_step = analysis.get('next_step', '')
    if summary:
        story.append(Paragraph('Personalized Insight', heading_style))
        story.append(Paragraph(_safe(summary), body_style))
    if next_step:
        story.append(Spacer(1, 4))
        next_table = Table(
            [[Paragraph(f'<b>Suggested 30-Day Next Step:</b> {_safe(next_step)}', body_style)]],
            colWidths=[7.0 * inch],
        )
        next_table.setStyle(
            TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F0FDFA')),
                ('BOX', (0, 0), (-1, -1), 0.75, SECONDARY),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('LEFTPADDING', (0, 0), (-1, -1), 10),
                ('RIGHTPADDING', (0, 0), (-1, -1), 10),
            ])
        )
        story.append(next_table)

    # --- Career Recommendations ---
    recommendations = analysis.get('recommendations', [])
    if recommendations:
        story.append(Paragraph('Top Career Recommendations', heading_style))
        rec_rows = [
            [
                Paragraph('Career Path', cell_header_style),
                Paragraph('Match', cell_header_style),
                Paragraph('Why This Fits You', cell_header_style),
            ]
        ]
        for rec in recommendations:
            title_cell = (
                f"<b>{_safe(rec.get('title', ''))}</b><br/>"
                f"<font size='8' color='#475569'>Alignment: {_safe(rec.get('key_alignment', ''))}</font>"
            )
            rec_rows.append([
                Paragraph(title_cell, body_style),
                Paragraph(f"<b>{_safe(rec.get('match_score', 0))}%</b>", ParagraphStyle('MatchCol', parent=body_style, alignment=1, textColor=SECONDARY)),
                Paragraph(_safe(rec.get('reason', '')), body_style),
            ])

        rec_table = Table(rec_rows, colWidths=[1.9 * inch, 0.75 * inch, 4.35 * inch], repeatRows=1)
        rec_table.setStyle(
            TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_NEUTRAL]),
                ('GRID', (0, 0), (-1, -1), 0.5, BORDER),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('TOPPADDING', (0, 0), (-1, -1), 7),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
                ('LEFTPADDING', (0, 0), (-1, -1), 8),
                ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ])
        )
        story.append(rec_table)

    # --- Skills Gap Analysis ---
    current_skills = analysis.get('current_skills', [])
    gap_skills = analysis.get('gap_skills', [])
    if current_skills or gap_skills:
        story.append(Paragraph('Skills Gap Analysis', heading_style))
        max_len = max(len(current_skills), len(gap_skills))
        skill_rows = [
            [
                Paragraph('Your Current Skills', cell_header_style),
                Paragraph('Skills to Develop Next', cell_header_style),
            ]
        ]
        for idx in range(max_len):
            left = _safe(current_skills[idx]) if idx < len(current_skills) else ''
            right = _safe(gap_skills[idx]) if idx < len(gap_skills) else ''
            skill_rows.append([
                Paragraph(left, body_style),
                Paragraph(right, body_style),
            ])

        skill_table = Table(skill_rows, colWidths=[3.5 * inch, 3.5 * inch], repeatRows=1)
        skill_table.setStyle(
            TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), SECONDARY),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_NEUTRAL]),
                ('GRID', (0, 0), (-1, -1), 0.5, BORDER),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('LEFTPADDING', (0, 0), (-1, -1), 10),
                ('RIGHTPADDING', (0, 0), (-1, -1), 10),
            ])
        )
        story.append(skill_table)

    # --- Footer ---
    story.append(Spacer(1, 18))
    story.append(HRFlowable(width='100%', thickness=0.5, color=BORDER, spaceAfter=6))
    story.append(
        Paragraph(
            'Generated by Ikigai Career Discovery Platform &bull; Keep retaking the assessment to track your growth over time.',
            small_muted_style,
        )
    )

    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes