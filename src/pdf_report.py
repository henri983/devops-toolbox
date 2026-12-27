"""PDF report generation for DevOps Toolbox."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

from fpdf import FPDF

NAVY = (19, 37, 63)
BLUE = (43, 103, 190)
PALE_BLUE = (237, 244, 252)
PALE_GRAY = (245, 247, 250)
BODY = (55, 65, 81)
MUTED = (107, 114, 128)
AMBER = (161, 98, 7)
GREEN = (21, 112, 73)


class DevOpsReportPDF(FPDF):
    def header(self) -> None:
        self.set_fill_color(*NAVY)
        self.rect(0, 0, self.w, 23, style="F")

        self.set_xy(self.l_margin, 7)
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 10)
        self.cell(48, 8, "DEVOPS TOOLBOX")
        self.set_text_color(202, 213, 226)
        self.set_font("Helvetica", "", 9)
        self.cell(0, 8, "RAPPORT D'AUDIT", align="R")

        self.set_draw_color(*BLUE)
        self.set_line_width(1.2)
        self.line(self.l_margin, 25, self.w - self.r_margin, 25)
        self.set_y(31)

    def footer(self) -> None:
        self.set_y(-17)
        self.set_draw_color(220, 226, 234)
        self.set_line_width(0.3)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())

        self.set_y(-14)
        self.set_text_color(*MUTED)
        self.set_font("Helvetica", "", 8)
        self.cell(
            0,
            6,
            "Document généré automatiquement",
            new_x="LMARGIN",
            new_y="NEXT",
        )
        self.set_xy(self.l_margin, -14)
        self.cell(0, 6, f"Page {self.page_no()} / {{nb}}", align="R")


def generate_pdf_report(
    output_path: Path,
    sections: Sequence[tuple[str, Sequence[str]]],
) -> None:
    pdf = DevOpsReportPDF()
    pdf.set_title("Rapport DevOps Toolbox")
    pdf.set_author("DevOps Toolbox")
    pdf.set_margins(16, 31, 16)
    pdf.set_auto_page_break(auto=True, margin=21)
    pdf.alias_nb_pages()
    pdf.add_page()

    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    _render_title(pdf, generated_at)

    for index, (title, lines) in enumerate(sections, start=1):
        highlighted = index == 1 and title.casefold() in {"résumé", "resume", "summary"}
        _render_section(pdf, index, title, lines, highlighted)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(output_path))


def _render_title(pdf: DevOpsReportPDF, generated_at: str) -> None:
    pdf.set_text_color(*NAVY)
    pdf.set_font("Helvetica", "B", 23)
    pdf.multi_cell(
        0,
        11,
        "Rapport global DevOps",
        new_x="LMARGIN",
        new_y="NEXT",
    )

    pdf.set_text_color(*MUTED)
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(
        0,
        7,
        "Synthèse de sécurité, conformité et coûts",
        new_x="LMARGIN",
        new_y="NEXT",
    )

    pdf.set_fill_color(*PALE_BLUE)
    pdf.set_text_color(*BLUE)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_x(pdf.l_margin)
    pdf.cell(
        52,
        8,
        f"GENERE LE  {generated_at}",
        fill=True,
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.ln(7)


def _render_section(
    pdf: DevOpsReportPDF,
    index: int,
    title: str,
    lines: Sequence[str],
    highlighted: bool,
) -> None:
    if pdf.will_page_break(19):
        pdf.add_page()

    x = pdf.l_margin
    width = pdf.w - pdf.l_margin - pdf.r_margin
    y = pdf.get_y()
    fill_color = PALE_BLUE if highlighted else PALE_GRAY
    pdf.set_fill_color(*fill_color)
    pdf.rect(x, y, width, 10, style="F")
    pdf.set_fill_color(*BLUE)
    pdf.rect(x, y, 1.5, 10, style="F")

    pdf.set_xy(x + 5, y + 1)
    pdf.set_text_color(*NAVY)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(
        0,
        8,
        f"{index:02d}  {_pdf_text(title)}",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.ln(2)

    for line in lines:
        if pdf.will_page_break(8):
            pdf.add_page()

        line_y = pdf.get_y()
        is_notice = line.startswith(
            ("Données d'état simulées", "Résultats basés sur les ressources")
        )
        is_recommendation = line.startswith("Recommandation :")
        marker_color = AMBER if is_notice else GREEN if is_recommendation else BLUE
        pdf.set_fill_color(*marker_color)
        pdf.ellipse(x + 1, line_y + 2.5, 1.4, 1.4, style="F")

        pdf.set_x(x + 5)
        pdf.set_text_color(*(AMBER if is_notice else BODY))
        pdf.set_font("Helvetica", "B" if is_notice else "", 10)
        pdf.multi_cell(
            width - 5,
            6.5,
            _pdf_text(line),
            new_x="LMARGIN",
            new_y="NEXT",
        )
        pdf.ln(1)

    pdf.ln(3)


def _pdf_text(value: str) -> str:
    return value.encode("latin-1", errors="replace").decode("latin-1")
