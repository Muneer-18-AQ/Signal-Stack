
from io import BytesIO
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from xml.sax.saxutils import escape


def create_pdf(title, sections):
    buffer = BytesIO()

    doc = SimpleDocTemplate(buffer)
    styles = getSampleStyleSheet()
    story = [Paragraph(escape(title), styles["Title"]), Spacer(1, 20)]

    for heading, content in sections:
        story.append(Paragraph(escape(heading), styles["Heading2"]))
        story.append(Spacer(1, 8))

        for line in content:
            story.append(Paragraph(escape(str(line)), styles["BodyText"]))
            story.append(Spacer(1, 6))

    doc.build(story)
    buffer.seek(0)

    return buffer.getvalue()
