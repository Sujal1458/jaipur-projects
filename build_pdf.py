import sys, pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, KeepTogether, CondPageBreak
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from PIL import Image as PI
F = "/usr/share/fonts/truetype/liberation/LiberationSans-"
for n, f in [("S", "Regular"), ("SB", "Bold"), ("SI", "Italic")]: pdfmetrics.registerFont(TTFont(n, F + f + ".ttf"))
registerFontFamily("S", normal="S", bold="SB", italic="SI", boldItalic="SB")
NAVY, ACC, MUTE = colors.HexColor("#7a1f3d"), colors.HexColor("#c2185b"), colors.HexColor("#555b70")
H1 = ParagraphStyle("h1", fontName="SB", fontSize=23, leading=27, textColor=NAVY, spaceAfter=6)
H2 = ParagraphStyle("h2", fontName="SB", fontSize=15, leading=19, textColor=NAVY, spaceBefore=12, spaceAfter=6)
B = ParagraphStyle("b", fontName="S", fontSize=10.5, leading=15, spaceAfter=6)
SM = ParagraphStyle("sm", parent=B, fontSize=9, leading=12.5, textColor=MUTE)
BL = ParagraphStyle("bl", parent=B, leftIndent=12, bulletIndent=2, spaceAfter=3)
Q = ParagraphStyle("q", parent=B, leftIndent=10, borderPadding=(6, 8, 6, 8), backColor=colors.HexColor("#faf1f5"), spaceBefore=4, spaceAfter=10)
W = A4[0] - 36 * mm
d = pd.read_csv("projects.csv", dtype=str).fillna("")
def img(p, w=W):
    iw, ih = PI.open(p).size; return Image(p, width=w, height=w * ih / iw)
bl = lambda xs: [Paragraph(t, BL, bulletText="•") for t in xs]
step = lambda n, t: Paragraph(f"Step {n}. {t}", H2)
def pipeline():
    dr = Drawing(W, 70); labels = ["Official +\nnews sources", "Project\ndataset (CSV)", "Clean +\nstandardise", "KPIs +\nanalysis", "Dashboard", "Weekly\nrefresh"]
    bw, gap = (W - 5 * 14) / 6, 14
    for i, l in enumerate(labels):
        x = i * (bw + gap); dr.add(Rect(x, 12, bw, 46, rx=6, ry=6, fillColor=colors.HexColor("#faf1f5"), strokeColor=ACC, strokeWidth=1))
        for k, t in enumerate(l.split("\n")): dr.add(String(x + bw / 2, 39 - k * 12, t, fontName="SB" if k == 0 else "S", fontSize=8.5, textAnchor="middle", fillColor=colors.HexColor("#252423")))
        if i < 5:
            ax = x + bw + 2; dr.add(Line(ax, 35, ax + gap - 5, 35, strokeColor=MUTE)); dr.add(Polygon([ax + gap - 4, 35, ax + gap - 8, 38, ax + gap - 8, 32], fillColor=MUTE, strokeColor=MUTE))
    return dr
s = []
s += [Paragraph("Jaipur Projects Tracker", H1), Paragraph("How I built it, step by step. Sujal Jain, December 2026", SM), Spacer(1, 8),
      Paragraph("<b>The question:</b> Jaipur keeps announcing metro lines, elevated roads, flyovers and malls. How much money is really moving, which projects are stuck, and which parts of the city will gain the most? I built one dataset of 21 major projects, each with cost, dates, status and a source, and a dashboard that answers those three questions and updates every week.", B),
      Paragraph("<b>Main results</b>", B)]
s += bl(["Rs 21,074 crore is announced across the 21 projects (14 have a published cost). Only 7% of that money is in finished projects.",
         "62% of the money is one project: Metro Phase 2 (Prahladpura to Todi Mod, 41 km, Rs 13,038 crore), approved by the Union Cabinet in April 2026 with a September 2031 target.",
         "8 of 21 projects are delayed, stalled, scrapped or over budget. Land disputes, re-tendering and plans shelved for years are the repeat causes.",
         "11 of 21 projects are in south Jaipur (Sanganer, Jagatpura, Malviya Nagar, Mansarovar, Tonk Road, airport), and Metro Phase 2 also runs down Tonk Road."])
s += [Spacer(1, 6), Paragraph("<b>The pipeline</b>", B), pipeline(), Paragraph("<b>Tools:</b> web research on official releases and news, Python (pandas) for the dataset, HTML/CSS/SVG for the dashboard, a weekly scheduled refresh, ReportLab for this PDF.", B)]
s += [step(1, "Decide what counts as a project"),
      Paragraph("I kept projects that change how people move or shop across Jaipur, and that have an official announcement: metro lines, elevated roads, flyovers and underpasses, the ring road and expressway links, railway station rebuilds, the airport upgrade and large malls. Small road repairs and private housing were left out.", B)]
s += [step(2, "Collect the facts, with a source for each row"),
      Paragraph("For each project I searched for the latest official or news report (Union Cabinet, JDA, NHAI, North Western Railway, Adani Airports, as reported by Business Standard, Patrika, Construction World, NBM&amp;CW, ThePrint and Retail &amp; Leisure International) and opened the page before taking any number. If a page did not give a cost or a date, I left the cell blank instead of guessing.", B)]
cols = [["Column", "What it holds"], ["project, type, agency", "Name, category (Metro, Elevated road...), who builds it"], ["zone, area", "Part of the city and the localities it touches"],
        ["cost_cr, length_km", "Announced cost in Rs crore, length in km"], ["first_announced, work_start, target_completion", "Dates as YYYY-MM"],
        ["status", "Planning, Approved, Land acquisition, Under construction, Stalled, Scrapped, Completed, Open"], ["delay_note, cost_note", "What went wrong, and cost changes"], ["last_update, source", "Date of the latest report, and its link"]]
t = Table([[Paragraph(a, B) for a in r] for r in cols], colWidths=[62 * mm, W - 62 * mm])
t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, 0), "SB"), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#faf1f5")), ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#e5dde1")), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
s += [KeepTogether([step(3, "Design the dataset"), Paragraph("One row per project in a CSV file, so it can go straight into Excel, SQL or Power BI:", B), t])]
s += [step(4, "Clean and standardise"),
      *bl(["Converted every cost to Rs crore (for example Rs 9.93 billion became 993).",
           "Mapped many wordings of progress to 8 fixed statuses, so they can be counted.",
           "Kept the original estimate in cost_note whenever a cost was revised (Sanganer Rs 170 to 240 crore, Sardar Patel Marg Rs 150 to 400 crore).",
           "Grouped localities into city areas (North, South, South-West and so on); Metro Phase 2 counts as citywide.",
           "Flagged a project as at risk if a source reports a delay, a stall, scrapping, re-tendering or a cost rise."])]
s += [KeepTogether([step(5, "Work out the numbers"),
      Paragraph("Four KPIs answer the question at a glance: total announced value, share in finished projects, number of projects at risk, and the share of the single biggest project. Two charts show where the money stands by status and which areas get the most projects.", B),
      img("pics/1_top.png")])]
s += [CondPageBreak(110 * mm), step(6, "Show the timelines"),
      Paragraph("A timeline (Gantt) chart shows each project from first announcement to target date. Grey is time waiting before work starts, colour is time under construction, and a red outline marks a problem. It makes the long waits obvious: Sardar Patel Marg's elevated road has been on paper since about 2009.", B),
      img("pics/2_timeline.png")]
s += [CondPageBreak(110 * mm), step(7, "Build the project table"),
      Paragraph("A filterable table lists every project with its cost, status, target, the problem noted and a link to the source, so any number can be checked in one click.", B), img("pics/3_table.png")]
s += [step(8, "Keep it live"),
      Paragraph("Every Monday evening a scheduled job searches for news on each project, updates status, dates and costs only from pages it opened, adds new projects, rebuilds the dashboard and writes what changed to a change log.", B)]
s += [step(9, "What it means"),
      *bl(["<b>Most money is still on paper.</b> Judge Jaipur's growth by what is under construction, not by announcements.",
           "<b>South Jaipur is the growth corridor.</b> Retail, offices and housing along Tonk Road, Sanganer, Jagatpura and Mansarovar gain most as roads and the metro open.",
           "<b>Land and cost are the big risks.</b> Projects that need railway or private land (RIICO link, North Ring Road) stall; re-tendered ones cost more."])]
s += [step(10, "Limits"),
      *bl(["Costs are announced estimates; actual spend is rarely published.", "News coverage is uneven, so a quiet project may be moving or stuck (B2 Bypass underpass has no update since 2021).",
           "Areas and the map are schematic, not exact locations."]),
      Paragraph("<b>How I explain it in an interview</b>", B),
      *bl(["Problem: how much of Jaipur's announced infrastructure is real, and where.", "Data: built my own dataset of 21 projects from primary sources, with a source per row.",
           "Analysis: KPIs, status and area breakdowns, delay and cost-overrun flags, timelines.", "Business use: where to open a shop, rent an office or buy property; which projects to watch for delays."])]
def deco(c, doc):
    c.saveState(); c.setFont("S", 8); c.setFillColor(MUTE)
    c.drawString(18 * mm, 10 * mm, "Jaipur Projects Tracker  |  Sujal Jain"); c.drawRightString(A4[0] - 18 * mm, 10 * mm, str(doc.page)); c.restoreState()
SimpleDocTemplate(sys.argv[1], pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm, title="Jaipur Projects Tracker: how I built it", author="Sujal Jain").build(s, onFirstPage=deco, onLaterPages=deco)
print("ok")
