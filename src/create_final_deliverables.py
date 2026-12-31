
"""
Generate the final Bluestock Mutual Fund Analytics PDF report
and PowerPoint presentation using existing project outputs.
"""

from pathlib import Path
import csv

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Image as PDFImage, Table, TableStyle
)

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor


ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
REPORTS.mkdir(exist_ok=True)

PDF_PATH = REPORTS / "Final_Report.pdf"
PPT_PATH = ROOT / "Bluestock_MF_Presentation.pptx"


def find_image(filename):
    """Find an existing project image by filename."""
    matches = list(ROOT.rglob(filename))
    return matches[0] if matches else None


def read_csv_preview(filename, limit=5):
    """Read a small preview from an existing CSV report."""
    path = REPORTS / filename
    if not path.exists():
        return []

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.reader(file))[:limit + 1]


def make_pdf():
    """Create a structured 16-page final project report."""
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="CoverTitle", parent=styles["Title"],
        fontSize=25, leading=32, alignment=TA_CENTER,
        textColor=colors.HexColor("#17365D"), spaceAfter=20
    ))
    styles.add(ParagraphStyle(
        name="PageHeading", parent=styles["Heading1"],
        fontSize=17, leading=22,
        textColor=colors.HexColor("#17365D"), spaceAfter=14
    ))
    styles.add(ParagraphStyle(
        name="BodyCustom", parent=styles["BodyText"],
        fontSize=10, leading=15, spaceAfter=9
    ))

    doc = SimpleDocTemplate(
        str(PDF_PATH), pagesize=A4,
        rightMargin=48, leftMargin=48,
        topMargin=48, bottomMargin=48
    )

    story = []

    pages = [
        (
            "Executive Summary",
            "This project analyses mutual fund schemes, historical NAV, "
            "investor transactions, SIP activity, assets under management "
            "and investment risk. Python and SQL were used for data "
            "preparation and analysis, while Power BI was used to build "
            "an interactive dashboard. The project also includes advanced "
            "risk metrics and a risk-based fund recommendation module."
        ),
        (
            "Introduction",
            "Mutual funds pool investments from multiple investors and "
            "allocate them across financial instruments. Analysing fund "
            "performance requires consideration of returns, risk, NAV "
            "history, fund categories and investor behaviour. This project "
            "brings these areas together in one analytical workflow."
        ),
        (
            "Problem Statement and Objectives",
            "The objective is to convert multiple financial datasets into "
            "a consistent analytical system. The work covers data cleaning, "
            "database design, exploratory analysis, fund performance, "
            "investor behaviour, risk measurement, recommendations and "
            "dashboard reporting."
        ),
        (
            "Data Sources and Dataset Overview",
            "Ten datasets were used: fund master, NAV history, AUM by fund "
            "house, monthly SIP inflows, category inflows, folio counts, "
            "scheme performance, investor transactions, portfolio holdings "
            "and benchmark indices. The fund master contains 40 schemes. "
            "The NAV dataset contains 64,320 records, and investor "
            "transactions contain 32,778 records."
        ),
        (
            "ETL and Data Cleaning",
            "The ETL workflow reads source CSV files, standardises data "
            "types, handles missing values, removes duplicate records "
            "where appropriate, validates financial values and saves "
            "cleaned datasets under data/processed. Date and NAV fields "
            "are prepared for historical analysis."
        ),
        (
            "Database Design",
            "A SQLite database was created using a dimensional structure. "
            "It contains dim_fund and dim_date dimension tables, together "
            "with fact_nav, fact_transactions, fact_performance and "
            "fact_aum. SQL queries are included for analytical validation "
            "and reporting."
        ),
        (
            "Exploratory Data Analysis",
            "EDA examined scheme categories, fund returns, NAV movements, "
            "AUM, SIP inflows, investor transactions, age groups, gender, "
            "city tiers and portfolio sector allocation. Visualisations "
            "were generated to identify patterns and compare segments."
        ),
        (
            "Fund Performance Analysis",
            "Scheme performance was compared using historical return "
            "measures and category-level summaries. In the available "
            "scheme performance dataset, Small Cap funds recorded the "
            "highest average one-year return at approximately 22.26%. "
            "Historical returns should not be interpreted as guarantees "
            "of future performance."
        ),
        (
            "Investor and SIP Analytics",
            "Investor transactions were grouped into SIP, Lumpsum and "
            "Redemption categories. The dataset contains 5,000 unique "
            "investors. SIP continuity analysis examines repeat SIP "
            "activity, average gaps between contributions and accounts "
            "with extended gaps."
        ),
        (
            "Advanced Risk Metrics",
            "Advanced analytics include historical Value at Risk (VaR), "
            "Conditional Value at Risk (CVaR), rolling 90-day Sharpe "
            "ratios, investor cohort analysis, SIP continuity and sector "
            "concentration measured using the Herfindahl-Hirschman Index."
        ),
        (
            "Mutual Fund Recommendation Module",
            "A Python recommendation module ranks funds by Sharpe ratio "
            "for selected risk appetites: Low, Moderate and High. It is "
            "an analytical demonstration based on the available dataset, "
            "not a personalised investment recommendation."
        ),
        (
            "Power BI Dashboard",
            "The dashboard includes Industry Overview, Fund Performance, "
            "Investor Analytics, SIP & Market Trends and NAV Detail pages. "
            "It provides summary indicators and interactive views for "
            "exploring the available mutual fund data."
        ),
        (
            "Key Findings",
            "The analysis identifies differences in scheme returns, "
            "fund-house AUM, investor transaction behaviour, SIP activity "
            "and sector allocation. December 2025 SIP inflows in the "
            "dataset are approximately ₹31,002 crore. Industry-level "
            "dashboard indicators are distinct from the 40 schemes "
            "included in the scheme-level dataset."
        ),
        (
            "Limitations",
            "The results depend on the completeness, accuracy and time "
            "coverage of the supplied datasets. Risk calculations use "
            "historical observations and may not represent future market "
            "conditions. The recommendation module does not account for "
            "every investor-specific financial objective or constraint."
        ),
        (
            "Recommendations and Future Scope",
            "Future work can include automated data refresh, broader "
            "benchmark comparisons, additional risk measures, improved "
            "data validation, more frequent dashboard updates and "
            "testing recommendations across different market periods. "
            "Users should evaluate risk and objectives before investing."
        ),
        (
            "Conclusion",
            "The project demonstrates an end-to-end mutual fund analytics "
            "workflow combining Python, SQL, advanced analytics and Power "
            "BI. It produces cleaned datasets, a relational database, "
            "analytical reports, a recommendation module and an interactive "
            "dashboard. Developed as part of the Bluestock Data Analyst "
            "Internship, it is intended for educational and analytical use."
        ),
    ]

    for index, (heading, body) in enumerate(pages, start=1):
        if index == 1:
            story.append(Spacer(1, 1.2 * inch))
            story.append(Paragraph(
                "BLUESTOCK MUTUAL FUND ANALYTICS",
                styles["CoverTitle"]
            ))
            story.append(Spacer(1, 0.3 * inch))
            story.append(Paragraph(
                "Final Project Report", styles["Heading2"]
            ))
            story.append(Spacer(1, 0.5 * inch))
            story.append(Paragraph(
                "Data Analyst Internship Capstone",
                styles["BodyCustom"]
            ))
            story.append(Paragraph(
                "Prepared by: Aadil Shaikh",
                styles["BodyCustom"]
            ))
            story.append(Paragraph(
                "Bluestock Fintech | December 2026",
                styles["BodyCustom"]
            ))
            story.append(PageBreak())
            continue

        story.append(Paragraph(heading, styles["PageHeading"]))
        story.append(Paragraph(body, styles["BodyCustom"]))

        if heading == "Data Sources and Dataset Overview":
            rows = [
                ["Dataset", "Records"],
                ["Fund master", "40"],
                ["NAV history", "64,320"],
                ["Investor transactions", "32,778"],
                ["AUM", "90"],
                ["Portfolio holdings", "322"],
                ["Benchmark indices", "8,050"],
            ]
            table = Table(rows, colWidths=[240, 120])
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 7),
            ]))
            story.extend([Spacer(1, 12), table])

        image_names = {
            "Exploratory Data Analysis": "top_10_fund_returns.png",
            "Fund Performance Analysis": "average_returns_by_category.png",
            "Investor and SIP Analytics": "investor_age_distribution.png",
            "Advanced Risk Metrics": "rolling_sharpe_chart.png",
            "Power BI Dashboard": "Industry_Overview.png",
            "Key Findings": "SIP_Market_Trends.png",
        }

        if heading in image_names:
            image_path = find_image(image_names[heading])
            if image_path:
                story.append(Spacer(1, 12))
                picture = PDFImage(str(image_path))
                scale = min(
                    (6.2 * inch) / picture.drawWidth,
                    (3.8 * inch) / picture.drawHeight,
                    1
                    )
                picture.drawWidth *= scale
                picture.drawHeight *= scale
                story.append(picture)

        if index < len(pages):
            story.append(PageBreak())

    def footer(canvas, document):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)
        canvas.drawString(48, 25, "Bluestock Mutual Fund Analytics")
        canvas.drawRightString(
            A4[0] - 48, 25, f"Page {document.page}"
        )
        canvas.restoreState()

    doc.build(story, onFirstPage=footer, onLaterPages=footer)


def make_presentation():
    """Create the required 12-slide PowerPoint presentation."""
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    slides = [
        ("Bluestock Mutual Fund Analytics",
         ["Data Analyst Internship Capstone", "Presented by: Aadil Shaikh"]),
        ("Problem and Objectives",
         ["Analyse mutual fund performance and risk",
          "Understand investor and SIP behaviour",
          "Build an integrated analytical dashboard"]),
        ("Data Sources",
         ["10 financial datasets",
          "40 mutual fund schemes",
          "64,320 historical NAV records",
          "32,778 investor transaction records"]),
        ("Project Architecture",
         ["CSV datasets → Python ETL → Cleaned datasets",
          "SQLite database → SQL analysis",
          "EDA and advanced analytics → Power BI dashboard"]),
        ("EDA Highlights – Fund Performance",
         ["Compare returns across scheme categories",
          "Small Cap category average one-year return: 22.26%",
          "Review NAV trends and fund performance"]),
        ("EDA Highlights – Investor Behaviour",
         ["5,000 unique investors",
          "SIP, Lumpsum and Redemption transaction analysis",
          "Investor age, gender and city-tier segmentation"]),
        ("Performance Metrics – Risk",
         ["Historical VaR and CVaR",
          "Rolling 90-day Sharpe ratio",
          "Sector concentration using HHI"]),
        ("Performance Metrics – Investor Analytics",
         ["Investor cohort analysis",
          "SIP continuity and contribution gaps",
          "Risk-based fund ranking"]),
        ("Dashboard – Industry Overview",
         ["Industry-level indicators",
          "Fund-house and category overview"]),
        ("Dashboard – Fund and Investor Analysis",
         ["Fund Performance",
          "Investor Analytics",
          "SIP & Market Trends",
          "NAV Detail"]),
        ("Key Findings",
         ["December 2025 SIP inflows: approximately ₹31,002 crore",
          "Differences in returns and risk across schemes",
          "Investor activity and SIP patterns provide useful insights"]),
        ("Thank You",
         ["Bluestock Mutual Fund Analytics",
          "Prepared by Aadil Shaikh",
          "Educational and analytical project"]),
    ]

    for number, (heading, bullets) in enumerate(slides):
        slide = prs.slides.add_slide(prs.slide_layouts[6])

        background = slide.background.fill
        background.solid()
        background.fore_color.rgb = RGBColor(245, 248, 252)

        title_box = slide.shapes.add_textbox(
            Inches(0.6), Inches(0.35), Inches(12), Inches(0.8)
        )
        title = title_box.text_frame.paragraphs[0]
        title.text = heading
        title.font.size = Pt(27)
        title.font.bold = True
        title.font.color.rgb = RGBColor(23, 54, 93)

        body_box = slide.shapes.add_textbox(
            Inches(0.9), Inches(1.55), Inches(11.5), Inches(4.7)
        )
        frame = body_box.text_frame
        frame.word_wrap = True

        for i, bullet in enumerate(bullets):
            paragraph = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
            paragraph.text = bullet
            paragraph.level = 0
            paragraph.font.size = Pt(21)
            paragraph.space_after = Pt(18)

        image_names = {
            4: "top_10_fund_returns.png",
            5: "investor_age_distribution.png",
            6: "rolling_sharpe_chart.png",
            8: "Industry_Overview.png",
            9: "Fund_Performance.png",
        }

        if number in image_names:
            image_path = find_image(image_names[number])
            if image_path:
                slide.shapes.add_picture(
                    str(image_path),
                    Inches(8.0), Inches(3.2),
                    width=Inches(4.4), height=Inches(2.8)
                )

        footer = slide.shapes.add_textbox(
            Inches(0.6), Inches(7.05), Inches(12), Inches(0.25)
        )
        footer.text_frame.text = (
            f"Bluestock Mutual Fund Analytics  |  {number + 1}/12"
        )
        footer.text_frame.paragraphs[0].font.size = Pt(9)
        prs.save(str(PPT_PATH))

def main():
    """Generate both final project deliverables."""
    make_pdf()
    make_presentation()

    print("\nFINAL DELIVERABLES GENERATED")
    print(f"PDF: {PDF_PATH}")
    print(f"PowerPoint: {PPT_PATH}")
    print(f"PDF size: {PDF_PATH.stat().st_size:,} bytes")
    print(f"PPTX size: {PPT_PATH.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
