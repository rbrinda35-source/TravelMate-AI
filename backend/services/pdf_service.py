from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm

from xml.sax.saxutils import escape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


def generate_trip_pdf(trip: dict, budget_data: dict | None = None):

    buffer = BytesIO()

    pdfmetrics.registerFont(
        TTFont(
            "Nirmala",
            "C:/Windows/Fonts/Nirmala.ttc",
            subfontIndex=0
        )
    )

    document = SimpleDocTemplate(
        buffer,
        pagesize = A4,
        rightMargin = 20 * mm,
        leftMargin = 20 * mm,
        topMargin = 20 * mm,
        bottomMargin = 20 * mm,
    )

    styles = getSampleStyleSheet()

    styles["Normal"].fontName = "Nirmala"
    styles["Title"].fontName = "Nirmala"
    styles["Heading1"].fontName = "Nirmala"
    styles["Heading2"].fontName = "Nirmala"

    story = []

    # PDF Title
    title_style = ParagraphStyle(
        "TravelMateTitle",
        parent=styles["Title"],
        fontSize=24,
        textColor=colors.HexColor("#392B70"),
        spaceAfter=10
    )

    story.append(
        Paragraph("TravelMate AI", title_style)
    )

    story.append(
        Paragraph("Your Personalized Travel Itinerary", styles["Heading2"])
    )

    story.append(Spacer(1, 15))

    trip_details = [
        ["Destination", trip["destination"]],
        ["Start Date", str(trip["start_date"])],
        ["End Date", str(trip["end_date"])],
        ["Budget", f'{trip["budget"]} {trip["currency"]}' if trip["budget"] else "Not specified"]
    ]

    trip_table = Table(trip_details, colWidths=[40 * mm, 110 * mm])

    trip_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EAE6F5")),
            ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#392B70")),
            ("FONTNAME", (0, 0), (-1, -1), "Nirmala"),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ])
    )

    story.append(trip_table)
    story.append(Spacer(1, 20))

    # Day-wise Itinerary
    story.append(
        Paragraph("Day-wise Itinerary", styles["Heading1"])
    )

    story.append(Spacer(1, 10))

    # Paragraph styles for wrapping table content
    cell_style = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontName="Nirmala",
        fontSize=8,
        leading=11,
        spaceAfter=0
    )

    header_style = ParagraphStyle(
        "TableHeader",
        parent=cell_style,
        fontName="Nirmala",
        textColor=colors.white
    )


    for day in trip.get("itineraries", []):

        story.append(
            Paragraph(
                f"Day {day['day_number']}: {escape(day['title'])}",
                styles["Heading2"]
            )
        )

        activity_data = [[
            Paragraph("Time", header_style),
            Paragraph("Activity", header_style),
            Paragraph("Location", header_style)
        ]]

        for activity in day["activities"]:
            activity_data.append([
                Paragraph(escape(str(activity["time"])), cell_style),
                Paragraph(escape(str(activity["activity"])), cell_style),
                Paragraph(escape(str(activity["location"])), cell_style)
            ])

        activity_table = Table(
            activity_data,
            colWidths=[25 * mm, 80 * mm, 65 * mm],
            repeatRows=1
        )

        activity_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#392B70")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ])
        )

        story.append(activity_table)
        story.append(Spacer(1, 15))

    # Budget Summary
    if budget_data:

        story.append(
            Paragraph("Budget Summary", styles["Heading1"])
        )

        story.append(Spacer(1, 10))

        symbol = {
            "INR": "₹",
            "EUR": "€",
            "USD": "$",
            "GBP": "£",
            "JPY": "¥"
        }.get(budget_data["currency"], budget_data["currency"])

        budget_details = [
            ["Total Budget", f'{symbol}{budget_data["total_budget"]:,.2f}'],
            ["Estimated Cost", f'{symbol}{budget_data["estimated_total"]:,.2f}'],
            ["Remaining Budget", f'{symbol}{budget_data["remaining_budget"]:,.2f}']
        ]

        budget_table = Table(
            budget_details,
            colWidths=[70 * mm, 80 * mm]
        )

        budget_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EAE6F5")),
                ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#392B70")),
                ("PADDING", (0, 0), (-1, -1), 8),
                ("FONTNAME", (0, 0), (-1, -1), "Nirmala"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ])
        )

        story.append(budget_table)
        story.append(Spacer(1, 15))

        story.append(
            Paragraph("Expense Breakdown", styles["Heading2"])
        )

        category_data = [["Category", "Estimated Cost"]]

        for category, amount in budget_data["breakdown"].items():
            category_data.append([
                category.replace("_", " ").title(),
                f"{symbol}{amount:,.2f}"
            ])

        category_table = Table(
            category_data,
            colWidths=[70 * mm, 80 * mm]
        )

        category_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#392B70")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("PADDING", (0, 0), (-1, -1), 8),
                ("FONTNAME", (0, 0), (-1, -1), "Nirmala"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ])
        )

        story.append(category_table)
        story.append(Spacer(1, 15))

    # Generate PDF
    document.build(story)

    buffer.seek(0)

    return buffer