"""Build the project's printable report from docs/rapport_cloud.md."""

from html import escape
from pathlib import Path
import re
import textwrap

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Flowable,
    KeepTogether,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Preformatted,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "rapport_cloud.md"
OUTPUT = ROOT / "output" / "pdf" / "rapport-recommandation-cloud.pdf"
NAVY = colors.HexColor("#11263f")
BLUE = colors.HexColor("#2878c8")
GREEN = colors.HexColor("#54ad81")
PALE_BLUE = colors.HexColor("#edf4fb")
INK = colors.HexColor("#24364b")
MUTED = colors.HexColor("#5c6d7e")


def register_fonts():
    fonts = Path(r"C:\Windows\Fonts")
    regular = fonts / "arial.ttf"
    bold = fonts / "arialbd.ttf"
    italic = fonts / "ariali.ttf"
    bold_italic = fonts / "arialbi.ttf"
    if regular.exists() and bold.exists():
        pdfmetrics.registerFont(TTFont("Arial", str(regular)))
        pdfmetrics.registerFont(TTFont("Arial-Bold", str(bold)))
        if italic.exists():
            pdfmetrics.registerFont(TTFont("Arial-Italic", str(italic)))
        if bold_italic.exists():
            pdfmetrics.registerFont(TTFont("Arial-BoldItalic", str(bold_italic)))
        pdfmetrics.registerFontFamily(
            "Arial", normal="Arial", bold="Arial-Bold",
            italic="Arial-Italic", boldItalic="Arial-BoldItalic"
        )
        return "Arial", "Arial-Bold"
    return "Helvetica", "Helvetica-Bold"


FONT, FONT_BOLD = register_fonts()


class CloudTargetDiagram(Flowable):
    """Compact vector diagram for the proposed target architecture."""

    def __init__(self, width):
        super().__init__()
        self.width = width
        self.height = 128

    def draw(self):
        canvas = self.canv

        def box(x, y, width, title, detail, fill=PALE_BLUE):
            canvas.setFillColor(fill)
            canvas.setStrokeColor(colors.HexColor("#8ca9c5"))
            canvas.roundRect(x, y, width, 39, 6, fill=1, stroke=1)
            canvas.setFillColor(NAVY)
            canvas.setFont(FONT_BOLD, 7.2)
            canvas.drawCentredString(x + width / 2, y + 23, title)
            canvas.setFillColor(MUTED)
            canvas.setFont(FONT, 6.0)
            canvas.drawCentredString(x + width / 2, y + 10, detail)

        def arrow(x1, y1, x2, y2):
            canvas.setStrokeColor(BLUE)
            canvas.setFillColor(BLUE)
            canvas.setLineWidth(1.3)
            canvas.line(x1, y1, x2, y2)
            if abs(x2 - x1) >= abs(y2 - y1):
                direction = 1 if x2 >= x1 else -1
                canvas.line(x2, y2, x2 - 4 * direction, y2 + 2.5)
                canvas.line(x2, y2, x2 - 4 * direction, y2 - 2.5)
            else:
                direction = 1 if y2 >= y1 else -1
                canvas.line(x2, y2, x2 - 2.5, y2 - 4 * direction)
                canvas.line(x2, y2, x2 + 2.5, y2 - 4 * direction)

        box(0, 78, 74, "Clients", "web / mobile")
        box(98, 78, 104, "Entrée HTTPS", "DNS et protection")
        box(226, 78, 166, "Conteneurs managés", "catalogue | commandes | notifications")
        box(416, 78, self.width - 416, "DBaaS", "base relationnelle")
        box(64, 19, 102, "Stockage objet", "images et médias", colors.HexColor("#f2f6fa"))
        box(204, 19, 104, "File d'événements", "découplage", colors.HexColor("#f2f6fa"))
        box(346, 19, 126, "Travailleur", "notifications / e-mail", colors.HexColor("#f2f6fa"))
        arrow(74, 97, 98, 97)
        arrow(202, 97, 226, 97)
        arrow(392, 97, 416, 97)
        canvas.setStrokeColor(BLUE)
        canvas.setLineWidth(1.1)
        canvas.line(263, 78, 263, 64)
        canvas.line(263, 64, 256, 64)
        arrow(256, 64, 256, 59)
        arrow(308, 39, 346, 39)
        canvas.setFillColor(MUTED)
        canvas.setFont(FONT, 6.2)
        canvas.drawCentredString(self.width / 2, 3, "IAM, secrets, journaux, métriques et alertes couvrent tous les composants")


def draw_cover(canvas, doc):
    width, height = A4
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, width, height, fill=1, stroke=0)
    canvas.setFillColor(BLUE)
    canvas.rect(0, 0, 38, height, fill=1, stroke=0)
    canvas.setFillColor(GREEN)
    canvas.rect(38, 0, 4, height, fill=1, stroke=0)
    canvas.setFillColor(colors.HexColor("#1c3858"))
    canvas.circle(width - 30, height - 30, 130, fill=1, stroke=0)
    canvas.setFillColor(colors.HexColor("#2469a5"))
    canvas.circle(width + 6, height - 24, 75, fill=1, stroke=0)

    left = 76
    canvas.setFillColor(colors.HexColor("#d9e5f1"))
    canvas.setFont(FONT, 12)
    canvas.drawString(left, height - 198, "DOSSIER DE RECOMMANDATION")
    canvas.setFillColor(colors.white)
    canvas.setFont(FONT_BOLD, 29)
    canvas.drawString(left, height - 247, "Cloudifier une PME")
    canvas.drawString(left, height - 283, "e-business")
    canvas.setFillColor(colors.HexColor("#d5e1ee"))
    canvas.setFont(FONT, 14)
    canvas.drawString(left, height - 318, "Architecture cible et prototype microservices")

    canvas.setFillColor(colors.white)
    canvas.setFont(FONT, 9.5)
    canvas.drawString(left, 365, "PME tunisienne de vente en ligne de produits artisanaux")
    canvas.drawString(left, 348, "Cosmétiques naturels, huiles essentielles et savons")
    canvas.drawString(left, 313, "Cloud Computing - 3e année E-business")
    canvas.drawString(left, 296, "29 novembre 2026  |  Version 1.1")
    canvas.drawString(left, 279, "Équipe : Chaari Mohamed Abderrahmen, Mzid Rayen,")
    canvas.drawString(left, 264, "Louhichi Anas et Guidara Anis")
    canvas.setFont(FONT, 8.5)
    canvas.drawString(left, 240, "GitHub : github.com/abderahmenchaari2016-bit/mini-projet-cloud")
    canvas.setFillColor(colors.HexColor("#d5e1ee"))
    canvas.setFont(FONT, 9)
    canvas.drawString(left, 184, "Diagnostic, modèles cloud, architecture recommandée,")
    canvas.drawString(left, 169, "prototype Docker Compose et activités bonus.")
    canvas.restoreState()


def draw_body(canvas, doc):
    width, height = A4
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#d7e1eb"))
    canvas.setLineWidth(0.6)
    canvas.line(doc.leftMargin, height - 22 * mm, width - doc.rightMargin, height - 22 * mm)
    canvas.setFillColor(MUTED)
    canvas.setFont(FONT, 7.2)
    canvas.drawString(doc.leftMargin, height - 17 * mm, "CLOUD COMPUTING  |  MINI-PROJET")
    canvas.line(doc.leftMargin, 16 * mm, width - doc.rightMargin, 16 * mm)
    canvas.drawString(doc.leftMargin, 10.5 * mm, "Prototype Cloud - Boutique artisanale")
    canvas.drawRightString(width - doc.rightMargin, 10.5 * mm, f"Page {doc.page}")
    canvas.restoreState()


def inline_markup(value):
    value = escape(value, quote=False)
    value = re.sub(
        r"`([^`]+)`",
        r'<font name="Courier" color="#315b7c">\1</font>',
        value,
    )
    value = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", value)
    value = re.sub(r"(?<!\*)\*([^*]+)\*", r"<i>\1</i>", value)
    value = re.sub(
        r"\[([^\]]+)\]\((https?://[^)]+)\)",
        lambda match: (
            f'<link href="{escape(match.group(2), quote=True)}" '
            f'color="#2878c8"><u>{match.group(1)}</u></link>'
        ),
        value,
    )
    return value


def table_from_rows(rows, available_width, styles):
    columns = len(rows[0])
    cleaned_rows = [
        [cell.strip() for cell in row]
        for row in rows
    ]
    header = [Paragraph(inline_markup(cell), styles["table_header"]) for cell in cleaned_rows[0]]
    body = [
        [Paragraph(inline_markup(cell), styles["table_cell"]) for cell in row]
        for row in cleaned_rows[1:]
    ]
    content = [header, *body]
    max_lengths = [
        max(8, *(len(row[column]) for row in cleaned_rows)) ** 0.5
        for column in range(columns)
    ]
    weight_total = sum(max_lengths)
    widths = [available_width * weight / weight_total for weight in max_lengths]
    table = Table(content, colWidths=widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("BACKGROUND", (0, 1), (-1, -1), colors.white),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE_BLUE]),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#cbd7e2")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return table


def make_styles():
    sample = getSampleStyleSheet()
    return {
        "body": ParagraphStyle(
            "ReportBody", parent=sample["BodyText"], fontName=FONT,
            fontSize=8.7, leading=12.2, textColor=INK,
            spaceAfter=6.5, alignment=TA_LEFT,
        ),
        "h1": ParagraphStyle(
            "ReportH1", parent=sample["Heading1"], fontName=FONT_BOLD,
            fontSize=15, leading=19, textColor=NAVY,
            spaceBefore=7, spaceAfter=9, keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "ReportH2", parent=sample["Heading2"], fontName=FONT_BOLD,
            fontSize=11.5, leading=14, textColor=BLUE,
            spaceBefore=8, spaceAfter=5, keepWithNext=True,
        ),
        "h3": ParagraphStyle(
            "ReportH3", parent=sample["Heading3"], fontName=FONT_BOLD,
            fontSize=9.5, leading=12, textColor=NAVY,
            spaceBefore=6, spaceAfter=4, keepWithNext=True,
        ),
        "table_header": ParagraphStyle(
            "TableHeader", fontName=FONT_BOLD, fontSize=7.2,
            leading=9.0, textColor=colors.white,
        ),
        "table_cell": ParagraphStyle(
            "TableCell", fontName=FONT, fontSize=7.0,
            leading=9.2, textColor=INK,
        ),
        "code": ParagraphStyle(
            "Code", fontName="Courier", fontSize=6.4,
            leading=8.2, textColor=INK,
        ),
        "bullet": ParagraphStyle(
            "Bullet", parent=sample["BodyText"], fontName=FONT,
            fontSize=8.5, leading=11.7, textColor=INK,
            leftIndent=13, firstLineIndent=-10, spaceAfter=4,
        ),
    }


def parse_report(markdown, doc, styles):
    lines = markdown.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("## Synthèse décisionnelle"))
    lines = lines[start:]
    story = [NextPageTemplate("body"), PageBreak()]
    available_width = A4[0] - doc.leftMargin - doc.rightMargin
    index = 0
    while index < len(lines):
        line = lines[index].strip()
        if not line:
            index += 1
            continue
        if line.startswith("```"):
            index += 1
            code_lines = []
            while index < len(lines) and not lines[index].strip().startswith("```"):
                code_lines.append(lines[index].rstrip())
                index += 1
            index += 1
            if code_lines and code_lines[0].strip() == "Clients web/mobile":
                story.extend([CloudTargetDiagram(available_width), Spacer(1, 8)])
                continue
            wrapped_code = "\n".join(
                textwrap.fill(item, width=110, subsequent_indent="    ") if len(item) > 110 else item
                for item in code_lines
            )
            block = Table([[Preformatted(wrapped_code, styles["code"], maxLineLength=110)]], colWidths=[available_width])
            block.setStyle(
                TableStyle([
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f2f5f8")),
                    ("BOX", (0, 0), (-1, -1), 0.4, colors.HexColor("#d6e0e8")),
                    ("LEFTPADDING", (0, 0), (-1, -1), 7),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ])
            )
            story.extend([block, Spacer(1, 5)])
            continue
        if line.startswith("|"):
            rows = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                cells = [cell.strip() for cell in lines[index].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{3,}:?", cell.replace(" ", "")) for cell in cells):
                    rows.append(cells)
                index += 1
            story.extend([table_from_rows(rows, available_width, styles), Spacer(1, 7)])
            continue
        heading = re.match(r"^(#{1,3})\s+(.+)$", line)
        if heading:
            level, text = len(heading.group(1)), heading.group(2)
            if level == 2 and re.match(r"## [1-6]\. ", line):
                story.append(PageBreak())
            style = styles[{1: "h1", 2: "h2", 3: "h3"}[level]]
            story.append(Paragraph(inline_markup(text), style))
            index += 1
            continue
        ordered = re.match(r"^(\d+)\.\s+(.+)$", line)
        if ordered:
            story.append(Paragraph(inline_markup(ordered.group(2)), styles["bullet"], bulletText=f"{ordered.group(1)}."))
            index += 1
            continue
        if line.startswith("- "):
            story.append(Paragraph(inline_markup(line[2:]), styles["bullet"], bulletText="•"))
            index += 1
            continue
        paragraph = [line]
        index += 1
        while index < len(lines):
            next_line = lines[index].strip()
            if (
                not next_line
                or next_line.startswith("#")
                or next_line.startswith("|")
                or next_line.startswith("```")
                or next_line.startswith("- ")
                or re.match(r"^\d+\.\s+", next_line)
            ):
                break
            paragraph.append(next_line)
            index += 1
        story.append(Paragraph(inline_markup(" ".join(paragraph)), styles["body"]))
    return story


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    page_width, page_height = A4
    left = right = 17 * mm
    top, bottom = 29 * mm, 22 * mm
    doc = BaseDocTemplate(
        str(OUTPUT), pagesize=A4,
        leftMargin=left, rightMargin=right,
        topMargin=top, bottomMargin=bottom,
        title="Dossier de recommandation Cloud",
        author="Équipe projet Cloud Computing",
    )
    cover_frame = Frame(0, 0, page_width, page_height, id="cover_frame", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    body_frame = Frame(left, bottom, page_width - left - right, page_height - top - bottom, id="body_frame")
    doc.addPageTemplates([
        PageTemplate(id="cover", frames=[cover_frame], onPage=draw_cover),
        PageTemplate(id="body", frames=[body_frame], onPage=draw_body),
    ])
    styles = make_styles()
    markdown = SOURCE.read_text(encoding="utf-8")
    doc.build(parse_report(markdown, doc, styles))
    print(f"PDF généré : {OUTPUT}")


if __name__ == "__main__":
    main()
