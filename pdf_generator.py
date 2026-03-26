from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4

def generate_pdf(trip):

    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph(f"Trip to {trip['destination']}", styles['Heading1']))
    story.append(Spacer(1, 12))

    story.append(Paragraph("Attractions", styles['Heading2']))
    for place in trip["attractions"]:
        story.append(Paragraph(place["name"], styles['Normal']))

    story.append(Spacer(1, 12))

    story.append(Paragraph("Hotels", styles['Heading2']))
    for hotel in trip["hotels"]:
        story.append(Paragraph(hotel["name"], styles['Normal']))

    story.append(Spacer(1, 12))

    story.append(Paragraph("Itinerary", styles['Heading2']))
    for day, places in trip["itinerary"].items():
        story.append(Paragraph(day, styles['Heading3']))
        for p in places:
            story.append(Paragraph(p, styles['Normal']))

    doc = SimpleDocTemplate("trip.pdf", pagesize=A4)
    doc.build(story)

    return "trip.pdf"