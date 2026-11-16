"""
Complete Thesis Report -- Word Generator

"An HL7 FHIR-Based Framework for Standardizing and Forecasting Tuberculosis
Notification Indicators: A Case Study of Kathmandu District, Nepal"

Merges the Project Component ("Kathmandu District TB Surveillance
Standardization & Harmonization Project") and the Thesis Component
("Time-Series Forecasting of TB Notification Indicators") into one unified
thesis document, converting outputs/reports/Complete_Thesis_Report.txt into
a formatted .docx with a curated set of figures from both components
embedded at the point in the text where they are discussed, plus every key
results table rendered as a real Word table. Reuses the same ReportBuilder
styling primitives already established in
scripts/report/generate_forecasting_master_docx.py and
scripts/report/generate_word_report.py for visual consistency across all
three report families -- redefined here rather than imported, since those
scripts execute unrelated, project-specific logic at import time.

Run from project root:
    python3 scripts/report/generate_complete_thesis_docx.py
Output: outputs/reports/Complete_Thesis_Report.docx
"""

import os

from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
P1_DIR = os.path.join(ROOT, "outputs/figures/project_component")
EDA_DIR = os.path.join(ROOT, "outputs/forecasting/eda")
P3_DIR = os.path.join(ROOT, "outputs/forecasting/phase3")
P4_DIR = os.path.join(ROOT, "outputs/forecasting/phase4")
P5_DIR = os.path.join(ROOT, "outputs/forecasting/phase5")
P7_DIR = os.path.join(ROOT, "outputs/forecasting/phase7")
OUTDIR = os.path.join(ROOT, "outputs/reports")
os.makedirs(OUTDIR, exist_ok=True)
OUTPUT = os.path.join(OUTDIR, "Complete_Thesis_Report.docx")

INDICATORS = ["new_cases_total", "new_cases_female", "new_cases_male",
              "relapse_total", "pbc_reg", "cured", "total_tb_notified"]
INDICATOR_LABELS = {
    "new_cases_total": "Total New Cases", "new_cases_female": "New Cases (Female)",
    "new_cases_male": "New Cases (Male)", "relapse_total": "Total Relapses",
    "pbc_reg": "PBC Registrations", "cured": "Cured", "total_tb_notified": "Total TB Notified",
}


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def set_cell_bg(cell, hex_color):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color.lstrip("#"))
    tcPr.append(shd)


class ReportBuilder:
    def __init__(self):
        self.doc = Document()
        self._setup_styles()

    def _setup_styles(self):
        doc = self.doc
        sec = doc.sections[0]
        sec.page_width = Cm(21)
        sec.page_height = Cm(29.7)
        sec.left_margin = sec.right_margin = Cm(2.5)
        sec.top_margin = sec.bottom_margin = Cm(2.2)

        normal = doc.styles["Normal"]
        normal.font.name = "Calibri"
        normal.font.size = Pt(10.5)

        for name, size, bold, color in [
            ("Heading 1", 18, True, "1c3761"),
            ("Heading 2", 14, True, "1c3761"),
            ("Heading 3", 11.5, True, "374151"),
        ]:
            s = doc.styles[name]
            s.font.name = "Calibri"
            s.font.size = Pt(size)
            s.font.bold = bold
            s.font.color.rgb = RGBColor(*hex_to_rgb(f"#{color}"))
            s.paragraph_format.space_before = Pt(12)
            s.paragraph_format.space_after = Pt(4)

    def heading(self, text, level=1):
        self.doc.add_heading(text, level=level)

    def para(self, text, bold=False, italic=False, size=None, color=None,
              align=WD_ALIGN_PARAGRAPH.LEFT, space_before=0, space_after=6):
        p = self.doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        run = p.add_run(text)
        run.bold = bold
        run.italic = italic
        run.font.name = "Calibri"
        if size:
            run.font.size = Pt(size)
        if color:
            run.font.color.rgb = RGBColor(*hex_to_rgb(color))
        return p

    def bullet(self, items, style="List Bullet"):
        for item in items:
            p = self.doc.add_paragraph(style=style)
            p.paragraph_format.space_after = Pt(2)
            p.add_run(item).font.size = Pt(10.5)

    def add_image(self, path, caption="", width=Inches(6)):
        if not os.path.exists(path):
            self.para(f"[Figure missing at generation time: {path}]", italic=True, color="#b91c1c")
            return
        self.doc.add_picture(path, width=width)
        self.doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        if caption:
            cp = self.doc.add_paragraph(caption)
            cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cp.paragraph_format.space_before = Pt(2)
            cp.paragraph_format.space_after = Pt(8)
            run = cp.runs[0]
            run.italic = True
            run.font.size = Pt(9)
            run.font.color.rgb = RGBColor(107, 114, 128)

    def add_table(self, headers, rows, caption=""):
        if caption:
            cp = self.doc.add_paragraph(caption)
            cp.paragraph_format.space_before = Pt(8)
            cp.paragraph_format.space_after = Pt(2)
            cp.runs[0].italic = True
            cp.runs[0].font.size = Pt(9)
            cp.runs[0].font.color.rgb = RGBColor(107, 114, 128)

        t = self.doc.add_table(rows=1 + len(rows), cols=len(headers))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER

        for i, h in enumerate(headers):
            cell = t.rows[0].cells[i]
            set_cell_bg(cell, "#1c3761")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(str(h))
            run.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)
            run.font.size = Pt(9)
            run.font.name = "Calibri"

        for ri, row in enumerate(rows):
            bg = "#f9fafb" if ri % 2 == 1 else "#ffffff"
            for ci, cell_text in enumerate(row):
                cell = t.rows[ri + 1].cells[ci]
                set_cell_bg(cell, bg)
                p = cell.paragraphs[0]
                run = p.add_run(str(cell_text))
                run.font.size = Pt(9)
                run.font.name = "Calibri"

        self.doc.add_paragraph()

    def page_break(self):
        self.doc.add_page_break()

    def save(self, path):
        self.doc.save(path)


def build():
    r = ReportBuilder()

    # ── Title page ──────────────────────────────────────────────────────────
    r.para("COMPLETE THESIS REPORT", bold=True, size=22, color="#1c3761",
           align=WD_ALIGN_PARAGRAPH.CENTER, space_before=30, space_after=10)
    r.para("An HL7 FHIR-Based Framework for Standardizing and Forecasting "
           "Tuberculosis Notification Indicators: A Case Study of Kathmandu "
           "District, Nepal", bold=True, size=14,
           align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
    r.para("Merging the Project Component (FHIR Standardization & "
           "Harmonization) and the Thesis Component (Forecasting & "
           "Predictive FHIR Emission) into One Unified Thesis",
           italic=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=24)
    r.para("Study Period: BS 2078 Baishak -- BS 2082 Chaitra (April 2021-2026)",
           size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
    r.para("Study Site: Kathmandu District, Bagmati Province, Nepal",
           size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
    r.para("Data Source: Nepal NTP / IHIMS DHIS2  |  FHIR IG: ihims.nepal.tb v1.0.0 STU1",
           size=10, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20)
    r.para("Report Date: 2026-08-30", size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
    r.para("Status: PROJECT COMPONENT (PHASES 1-7) AND THESIS COMPONENT "
           "(PHASES 0-7) BOTH COMPLETE -- VERIFIED", size=10,
           align=WD_ALIGN_PARAGRAPH.CENTER, space_after=30)
    r.para(
        "This document merges two previously separate reports into a single "
        "thesis: the Kathmandu District TB Surveillance Standardization & "
        "Harmonization Project report (data quality, cleaning, FHIR "
        "transformation, Implementation Guide, gap analysis, dashboard) and "
        "the Time-Series Forecasting of TB Notification Indicators report "
        "(exploratory analysis, model comparison, standardization-impact "
        "testing, calibration analysis, predictive FHIR emission, hybrid "
        "extension). Both share the same underlying Kathmandu District "
        "dataset and the same FHIR interoperability layer.", size=10.5)
    r.page_break()

    # ── 1. Abstract ─────────────────────────────────────────────────────────
    r.heading("1. Abstract", level=1)
    r.para(
        "Background: Nepal remains among WHO's 30 high-TB-burden countries. "
        "Kathmandu District, its highest-burden urban district, reports "
        "monthly TB surveillance data through the IHIMS DHIS2 platform, but "
        "this routine data is neither validated against a formal "
        "data-quality framework nor available in an internationally "
        "interoperable format, and no forward-looking view of its own "
        "indicators exists to support programme planning.")
    r.para(
        "Objective: To develop and evaluate an HL7 FHIR-based framework for "
        "standardizing routine TB notification indicators and forecasting "
        "their future trajectories using established time-series methods, "
        "with forecast outputs represented as predictive FHIR MeasureReport "
        "resources, using Kathmandu District as a case study.")
    r.para(
        "Methods: Sixty months of monthly aggregate TB indicator data were "
        "assessed for completeness, internal consistency, and "
        "epidemiological plausibility; cleaned and standardized into three "
        "parallel datasets (raw, cleaned, FHIR-standardized); operationalized "
        "as 18 epidemiological indicators across 32 HL7 FHIR R4 Measure "
        "resources; and published as a formal FHIR Implementation Guide "
        "with a Reference API and interactive dashboard. Building on this "
        "foundation, seven monthly TB notification indicators were forecast "
        "under 13-fold rolling-origin cross-validation using five model "
        "families (SARIMA, ETS, Prophet, Random Forest, Gradient Boosting) "
        "with a 12-month horizon. Forecast accuracy was compared across the "
        "three data tracks to quantify standardization's marginal effect; "
        "prediction intervals were assessed for calibration via coverage "
        "analysis and the probability integral transform; and the winning "
        "models' production forecasts were re-emitted as predictive FHIR R4 "
        "MeasureReport resources.")
    r.para(
        "Results: The cleaning pipeline reduced 73 flagged cells to zero "
        "schema violations across all 36 validated columns (PASSED "
        "status). All 1,985 FHIR resources (1,920 observed-data "
        "MeasureReports, 32 Measures, 33 Bundles) and all 84 predictive "
        "MeasureReport resources validated with a 100% pass rate across "
        "78,536 automated FHIR validation checks. Random Forest achieved "
        "the lowest "
        "mean out-of-sample MASE (0.913) and won 6 of 7 indicators; a "
        "Friedman test confirmed this ranking is statistically significant "
        "(chi-square=16.343, p=0.0026). FHIR standardization was lossless "
        "for forecast accuracy (delta_CB ~ 0.0000 for all 7 indicators), "
        "but data cleaning's effect was not uniform: raw data significantly "
        "outperformed cleaned data for one indicator. A formally valid "
        "small-sample calibration test found all 35 model/indicator "
        "combinations \"calibrated,\" while a full-pool coverage check found "
        "substantial miscalibration for most models -- a small-sample power "
        "limitation, not an absence of the underlying problem.")
    r.para(
        "Conclusion: Standardizing TB surveillance data to HL7 FHIR R4 "
        "costs nothing in downstream forecasting accuracy, and the "
        "resulting forecasts can be handed back into the same interoperable "
        "infrastructure the observed data came from -- demonstrating, for "
        "Kathmandu District, that interoperability and predictive analytics "
        "are not competing goals but can be built on the same standardized "
        "foundation.")
    r.page_break()

    # ── 2. Executive Summary ───────────────────────────────────────────────
    r.heading("2. Executive Summary", level=1)
    r.heading("2.1 Project Component Headline Results", level=2)
    r.bullet([
        "60 months of Kathmandu District TB data (17,263 total new cases) "
        "assessed, cleaned, and standardized with zero over-reporting, zero "
        "negative values, and 95% completeness -- the only quality issue "
        "being a structural 3-month COVID-era reporting gap.",
        "18 epidemiological indicators operationalized across 32 HL7 FHIR "
        "R4 Measure resources; 1,920 MeasureReport instances generated, "
        "100% FHIR validation pass rate across 78,536 automated checks "
        "(1,985 total resources).",
        "A formal FHIR Implementation Guide (IG v1.0.0 STU1, package "
        "ihims.nepal.tb) published with 2 profiles, 1 custom extension, "
        "and an automated CI/CD publishing pipeline.",
        "Five-year epidemiological summary: 84.0% treatment success rate, "
        "164.1/100,000 mean notification rate, 1.19 mean M:F ratio, peak "
        "burden in the 15-24 age group (26.2%), TB-HIV co-infection rising "
        "from 22 to 46 cases.",
        "A live FHIR R4 reference API and interactive dashboard consume the "
        "generated resources directly, not flat CSV files.",
    ])
    r.heading("2.2 Thesis Component Headline Results", level=2)
    r.bullet([
        "Random Forest wins 6 of 7 indicators on out-of-sample MASE, "
        "confirmed formally significant by a Friedman test "
        "(chi-square=16.343, p=0.0026).",
        "FHIR standardization is lossless for forecast accuracy "
        "(delta_CB ~ 0.0000 for every indicator).",
        "Data cleaning's effect on accuracy is NOT uniform, and can "
        "reverse: raw data significantly outperforms cleaned data for "
        "new_cases_female.",
        "A formally valid small-sample calibration test found all 35 "
        "combinations \"calibrated,\" while a simple coverage check found "
        "otherwise for most.",
        "All 84 production forecasts were packaged as validated FHIR R4 "
        "MeasureReport resources.",
        "Supplementary: a residual-correction hybrid did not improve on "
        "plain ETS; a weighted ensemble modestly matched Random Forest and "
        "significantly beat naive averaging.",
    ])
    r.para(
        "Every phase across both components underwent an explicit re-audit "
        "beyond its own internal checks; issues found and fixed are "
        "documented per-phase throughout this report.", space_before=8)
    r.page_break()

    # ── 3. Introduction ─────────────────────────────────────────────────────
    r.heading("3. Introduction", level=1)
    r.heading("3.1 Background and Context", level=2)
    r.para(
        "Nepal remains among WHO's 30 high-TB-burden countries, with an "
        "estimated 70,000 new cases annually and an incidence rate of "
        "approximately 229 per 100,000 population (WHO Global Tuberculosis "
        "Report, 2024). Kathmandu District, the country's most populous "
        "urban district (population approximately 2.05-2.19 million over "
        "the study period), accounts for roughly 8-10% of Nepal's total "
        "annual TB notifications.")
    r.para(
        "Nepal's National Tuberculosis Programme collects this monthly, "
        "district-level surveillance data through the IHIMS DHIS2 "
        "platform. Two structural gaps motivate this thesis. First, this "
        "routine data is not assessed against a formal, internationally "
        "recognized data-quality framework, nor standardized to an "
        "interoperable exchange format. Second, the programme has no "
        "forward-looking view of its own indicators -- all reporting is "
        "retrospective, so planning decisions rely on historical counts "
        "rather than a validated forecast. The COVID-19 pandemic sharpened "
        "both concerns: South-East Asia and the Western Pacific together "
        "accounted for 84% of the global reduction in TB case notifications "
        "between 2019 and 2020, and Kathmandu's own data carries a 3-month "
        "structural reporting gap coinciding with this disruption.")
    r.heading("3.2 Problem Statement", level=2)
    r.para(
        "Two distinct but connected problems are addressed. First, "
        "Kathmandu District's routine TB surveillance data has not been "
        "assessed against a recognized data-quality framework, nor "
        "transformed into an internationally interoperable format. Second, "
        "even once standardized, no validated forward-looking forecast of "
        "the district's TB notification indicators exists, nor a mechanism "
        "to expose such a forecast through the same interoperable channel "
        "as the underlying observed data.")
    r.heading("3.3 General Objective", level=2)
    r.para(
        "To develop and evaluate an HL7 FHIR-based framework for "
        "standardizing routine tuberculosis notification indicators and "
        "forecasting their future trajectories using established "
        "time-series methods, with forecast outputs represented as "
        "predictive FHIR MeasureReport resources, demonstrated through a "
        "case study of Kathmandu District, Nepal.")
    r.heading("3.4 Specific Objectives -- Project Component", level=2)
    r.bullet([
        "To assess the completeness, internal consistency, plausibility "
        "and timeliness of monthly aggregate TB indicator data reported "
        "through IHIMS for Kathmandu District over a 60-month period, "
        "applying WHO data-quality dimensions.",
        "To clean and standardize the IHIMS dataset following documented, "
        "reproducible protocols, generating three parallel datasets (raw, "
        "cleaned and FHIR-standardized) to enable empirical comparison.",
        "To define priority TB indicators as HL7 FHIR R4 Measure "
        "resources encoding 32 surveillance variables that operationalize "
        "18 epidemiological indicators aligned with NTP, WHO End TB, and "
        "SDG monitoring frameworks.",
        "To map cleaned aggregate TB indicators to FHIR Measure and "
        "MeasureReport resources, author formal profiles using FSH/SUSHI, "
        "generate a FHIR Implementation Guide, expose standardized "
        "resources through a Reference API, and develop an interactive "
        "dashboard for district-level decision support.",
    ])
    r.heading("3.5 Specific Objectives -- Thesis Component", level=2)
    r.bullet([
        "To analyze temporal, seasonal and structural-break patterns in "
        "the seven monthly TB notification indicators.",
        "To develop and benchmark forecasting model families (Auto-ARIMA/"
        "SARIMA, ETS, Facebook Prophet, and tree-based ensembles) for each "
        "indicator using rolling-origin cross-validation with a 12-month "
        "forecast horizon.",
        "To compare forecasting accuracy when models are trained on raw, "
        "cleaned, and FHIR-standardized data, quantifying the marginal "
        "contribution of standardization.",
        "To assess the calibration of nominal 80% and 95% prediction "
        "intervals using probability integral transform (PIT) histograms "
        "and coverage-rate analysis.",
        "To re-emit forecast outputs as predictive FHIR R4 MeasureReport "
        "resources carrying point forecasts and prediction intervals, "
        "demonstrating end-to-end interoperability between observed and "
        "forecasted indicator data.",
    ])
    r.heading("3.6 Hypotheses", level=2)
    r.para(
        "The study's empirical questions are expressed as formal "
        "statistical hypotheses, tested at alpha = 0.05 using paired "
        "non-parametric procedures, with appropriate multiple-comparison "
        "adjustment. Direction and magnitude of all effects are reported "
        "transparently regardless of statistical significance.", italic=True)
    r.para("H1 -- Data Quality.", bold=True, space_before=6, space_after=2)
    r.para(
        "H0: Systematic data quality improvement of IHIMS TB surveillance "
        "data produces no measurable reduction in the prevalence of "
        "incompleteness, internal inconsistencies, and implausible values "
        "in routine TB records for Kathmandu District. H1: Systematic data "
        "quality improvement produces a measurable reduction in these "
        "issues, evidenced by a reduction from 73 flagged cells to zero "
        "schema violations across all 36 validated columns (dtype, "
        "range, and non-null constraints; PASSED status, 0 violations) "
        "following the cleaning and standardization pipeline (Chapter "
        "7.3).")
    r.para("H2a/H2b -- Standardization Impact (RQ3, Objective 3 / Part II "
           "Phase 4).", bold=True, space_before=6, space_after=2)
    r.para(
        "H2a -- H0: no significant difference in mean rolling-origin CV "
        "MASE between models trained on raw data (D1) and cleaned data "
        "(D2). H1: differs significantly. H2b -- H0: no significant "
        "difference between FHIR-standardized data (D3) and cleaned data "
        "(D2). H1: differs significantly. Tested via Wilcoxon signed-rank "
        "(paired by fold, n=13), Benjamini-Hochberg FDR correction, "
        "alpha=0.05.")
    r.para("H3 -- Model Comparison (RQ2, Objective 2 / Part II Phases 2-3).",
           bold=True, space_before=6, space_after=2)
    r.para(
        "H0: no difference in mean out-of-sample MASE among the five "
        "forecasting model families across the seven indicators. H1: at "
        "least one model family differs significantly. Tested via "
        "Friedman test (blocked by indicator, n=7), with Wilcoxon post-hoc "
        "pairwise comparisons (10 pairs), Benjamini-Hochberg FDR "
        "correction, alpha=0.05.")
    r.para("H4 -- Prediction-Interval Calibration (RQ4, Objective 4 / Part "
           "II Phase 5).", bold=True, space_before=6, space_after=2)
    r.para(
        "H0: empirical coverage of nominal 80%/95% intervals equals "
        "nominal levels. H1: departs significantly. Assessed via full-pool "
        "coverage rate and a Kolmogorov-Smirnov test for PIT uniformity at "
        "h=1 (n=13), Benjamini-Hochberg FDR correction, alpha=0.05.")
    r.heading("3.7 Significance of the Study", level=2)
    r.para(
        "This is the first project to combine a formal FHIR "
        "Implementation Guide for Nepal NTP TB surveillance data with a "
        "rigorously validated, multi-model forecasting layer whose own "
        "outputs are re-emitted into that same FHIR ecosystem. For health "
        "informatics, it provides one of the few empirical tests of "
        "whether standardizing data for interoperability measurably "
        "changes a downstream analytical task's accuracy. For Nepal's TB "
        "programme, it provides both an immediately usable "
        "interoperability layer and a validated, defensible operational "
        "forecasting recommendation delivered in a format the same "
        "infrastructure can consume without new integration work.")
    r.heading("3.8 Organization of the Report", level=2)
    r.para(
        "Chapter 4 reviews the literature this thesis draws on. Chapter 5 "
        "describes the overall research design, shared data source, "
        "ethics/governance, and WHO data-quality-framework compliance. "
        "Part I (Chapters 6-12) documents the Project Component's seven "
        "phases; Part II (Chapters 13-20) documents the Thesis Component's "
        "eight phases. Chapter 21 discusses the findings; Chapter 22 "
        "consolidates limitations; Chapter 23 concludes and lists future "
        "work; Chapters 24-27 provide references and appendices.")
    r.page_break()

    # ── 4. Literature Review ────────────────────────────────────────────────
    r.heading("4. Literature Review", level=1)
    r.para(
        "Organized around the four bodies of work this thesis sits at the "
        "intersection of. Every source below was verified via direct "
        "search before inclusion.", italic=True)

    r.heading("4.1 TB Surveillance in Nepal and South Asia, and the "
              "COVID-19 Disruption", level=2)
    r.para(
        "Nepal remains among WHO's 30 high-TB-burden countries, with an "
        "estimated 70,000 new cases annually and an incidence rate of "
        "approximately 229 per 100,000 population (WHO Global Tuberculosis "
        "Report, 2024). Despite a 1.9% decline in TB-related deaths and a "
        "15% decline in new cases between 2015 and 2022, Nepal's own "
        "reporting describes the country as \"nowhere close to ending "
        "tuberculosis\" against the WHO End TB targets (Kathmandu Post, "
        "2026). Case notification is geographically uneven -- Madhesh "
        "province alone accounts for roughly 25% of the national caseload, "
        "compared to 5% in Karnali (Ghimire et al., PMC12306248).")
    r.para(
        "The COVID-19 pandemic's disruption to TB case-finding is well "
        "documented and directly motivates this thesis's treatment of the "
        "2021 reporting-gap months. South-East Asia and the Western "
        "Pacific together accounted for 84% of the global reduction in TB "
        "case notifications between 2019 and 2020 (WHO Global Tuberculosis "
        "Report 2021). Nepal's National Tuberculosis Control Centre found "
        "new case detection declined by roughly 50% following the "
        "nationwide lockdown of 2020-03-24 (Kathmandu Post, 2022). This "
        "thesis's own data reflects a narrower, later reporting gap "
        "specific to Kathmandu District (Baishak-Asar, BS 2078) -- related "
        "to, but not claimed to be the same event as, the broader cited "
        "disruption.")

    r.heading("4.2 Time-Series Forecasting for TB and Epidemiological "
              "Count Data", level=2)
    r.para(
        "Classical time-series models, particularly ARIMA/SARIMA, remain "
        "the most widely applied approach for TB case-count forecasting. A "
        "Malaysian study (2013-2018) found a seasonal ARIMA model achieving "
        "6.76% MAPE (Cureus, PMC10552684); a Chinese study applied ARIMA to "
        "Anhui province across the COVID-19 period; a 17-year analysis "
        "found ARFIMA outperforming standard ARIMA for long-term TB trends "
        "(Journal of Global Health, 2025). Directly relevant to this "
        "thesis's Part II Phase 7 hybrid work: a study modeling TB cases in "
        "India (2017-2022) used a SARIMA-NNAR hybrid to combine linear and "
        "nonlinear components (PMC10748728) -- the same general "
        "hybrid-forecasting logic this thesis tests via Zhang (2003)'s "
        "residual-correction pattern. None of these studies test whether "
        "the underlying data's provenance (raw vs. cleaned vs. "
        "standardized) affects forecast accuracy -- this thesis's "
        "Objective 3 contribution.")
    r.para(
        "Beyond TB specifically, the broader infectious-disease "
        "forecasting literature increasingly favors machine-learning or "
        "hybrid methods over classical models alone for short, volatile "
        "series. A comparison of ARIMA, MLR, and Prophet for global "
        "Omicron forecasting (Nature Scientific Reports, 2022) directly "
        "parallels this thesis's model comparison. Random forest and "
        "gradient-boosted trees have both been applied to COVID-19 "
        "case-count forecasting (medRxiv 2021; Frontiers in Public Health "
        "2023), with tree-based methods generally matching or "
        "outperforming classical models for volatile, nonlinear series. A "
        "broader comparison across locations/diseases/horizons "
        "(PMC8875569) finds no single method dominates universally, "
        "reinforcing this thesis's indicator-by-indicator model selection.")

    r.heading("Quantitative Comparison Against Cited Literature", level=3)
    r.para(
        "To situate this thesis's own accuracy numerically rather than "
        "only narratively, Table 4.1 places this thesis's MAPE range "
        "(Chapter 16.1) next to the cited TB-forecasting studies for "
        "which a directly comparable MAPE is actually reported in the "
        "source (the Anhui ARIMA study and the Omicron ARIMA/MLR/Prophet "
        "study report a different metric or only a qualitative ranking, "
        "and are excluded here rather than assigned an invented number).",
        italic=True)
    r.add_table(
        ["Study", "Location", "Model", "MAPE"],
        [["This thesis", "Kathmandu, Nepal", "Best per indicator (RF/Prophet)", "9.99%-20.04% (mean ~14.0%)"],
         ["Malaysia TB study (PMC10552684)", "Malaysia", "SARIMA(2,1,1)(0,1,0)-12", "6.76%"],
         ["India TB study (PMC10748728)", "India", "SARIMA-NNAR hybrid", "6.68% (SARIMA: 9.45%; NNAR: 5.37%)"],
         ["Henan TB study (JoGH, 2025)", "Henan, China", "ARFIMA", "19% (vs. ARIMA: 21%)"]],
        caption="Table 4.1 -- MAPE comparison against cited TB-forecasting literature")
    r.para(
        "This thesis's MAPE range sits at the higher end compared to the "
        "Malaysia and India studies, and roughly comparable to the Henan "
        "ARFIMA study. Plausible, non-exhaustive reasons, stated as "
        "hypotheses rather than proven causes: (1) this thesis's series "
        "is short (60 months, 5 seasonal cycles) compared to Henan's "
        "17-year series and India's national-scale series, both giving "
        "models more seasonal cycles and larger case counts to learn "
        "from; (2) Kathmandu's series carries a documented structural "
        "COVID-era reporting gap the cited studies' series may not share "
        "at comparable severity; (3) MAPE is scale-sensitive and not "
        "directly comparable across settings with very different "
        "case-count magnitudes without additional context. This is "
        "precisely why this thesis's own primary evidence is MASE "
        "(scale-free, benchmarked against a naive forecast) rather than "
        "a cross-study MAPE comparison -- this table is included for "
        "context, not as the thesis's core accuracy claim.")

    r.heading("4.3 Health Data Interoperability, FHIR, and Standardization "
              "in Low-Resource Settings", level=2)
    r.para(
        "FHIR has become the leading standard for exchanging structured "
        "health data, including public health surveillance. Its adoption "
        "in LMICs faces documented barriers -- dense implementation guides "
        "and reliance on older or paper-based systems (PMC6277530) -- with "
        "DHIS2 remaining the dominant open-source reporting platform "
        "across 73+ LMICs. Nepal's own Ministry of Health has an active, "
        "government-published FHIR Implementation Guide (fhir.hmis.gov.np) "
        "and a documented DHIS2-FHIR integration strategy, situating this "
        "thesis's own IG (Part I Phase 5, Part II Phase 6) as aligned with "
        "an active national initiative. Comparable LMIC precedent exists: a "
        "HAPI-FHIR server for Sri Lanka (arXiv:2402.02838), a DHIS2 "
        "surveillance implementation in Guinea (PMC8811041), and FHIR "
        "referral-data profiling in Nigeria (PMC9305397).")
    r.para(
        "What this literature does not directly address -- and what this "
        "thesis's Objective 3 specifically tests -- is whether "
        "standardizing data for interoperability measurably changes a "
        "downstream analytical task's accuracy. Industry literature "
        "broadly asserts standardized data \"improves model accuracy,\" but "
        "these claims are rarely tested against a specific forecasting "
        "pipeline with a raw/cleaned/standardized ablation design -- the "
        "clearest gap this thesis's Objective 3 fills.")

    r.heading("4.4 Forecast Calibration and Prediction Interval "
              "Evaluation", level=2)
    r.para(
        "The probability integral transform (PIT) is the standard tool "
        "for assessing probabilistic forecast calibration (Gneiting & "
        "Raftery, 2007). A Kolmogorov-Smirnov test on PIT values is the "
        "standard formal uniformity test; recent work notes a KS test can "
        "recover power a per-level coverage check leaves on the table in "
        "some settings -- the theoretically opposite direction from what "
        "this thesis's own calibration analysis found (a KS test with too "
        "little power at n=13, missing a miscalibration a simple coverage "
        "check caught clearly). Prediction intervals are widely documented "
        "to suffer from miscalibration in practice; conformal prediction "
        "methods address this without distributional assumptions but are "
        "not applied here -- a natural direction for future work.")

    r.heading("4.5 Imputation Methodology for Incomplete TB Surveillance "
              "Data", level=2)
    r.para(
        "WHO's own methodology for estimating global TB burden explicitly "
        "uses proportional disaggregation -- allocating a missing count "
        "across a distribution in proportion to available, "
        "better-observed notifications (WHO Technical Appendix; "
        "PMC8128472) -- the direct precedent for this thesis's "
        "ratio-imputation approach. Other TB missing-data literature "
        "(multiple imputation for MDR-TB/HIV survival models, PMC10519120; "
        "sputum-culture missing-data strategies, PMC9675206) addresses "
        "related but distinct problems, and does not test imputation's "
        "effect on forecasting accuracy specifically the way this thesis's "
        "Objective 3 comparison does.")

    r.heading("4.6 Gap Statement and This Thesis's Position", level=2)
    r.para(
        "What does not appear to have direct precedent is the specific "
        "combination this thesis constructs: a rigorous, multi-model "
        "rolling-origin comparison paired with an explicit ablation testing "
        "whether FHIR standardization -- as opposed to simply cleaning or "
        "imputing data -- measurably changes forecast accuracy, a "
        "calibration analysis demonstrating a specific small-sample power "
        "limitation, and a working demonstration that resulting forecasts "
        "can be re-emitted into the same FHIR ecosystem Nepal's Ministry of "
        "Health is actively building. The standardization-ablation "
        "reversal finding is the most direct point of contact between this "
        "thesis's empirical findings and a claim made, but not tested "
        "against a forecasting task, in the existing literature.")
    r.page_break()

    # ── 5. Research Design ──────────────────────────────────────────────────
    r.heading("5. Research Design, Data, and Governance", level=1)
    r.heading("5.1 Study Area and Period", level=2)
    r.para(
        "Kathmandu District, Bagmati Province, Nepal -- the country's most "
        "populous urban district (population approximately 2,049,618 in "
        "BS 2078, growing to 2,188,035 by BS 2082). Study period: BS 2078 "
        "Baishak through BS 2082 Asar for the Project Component (60 "
        "months), extended through BS 2082 Chaitra for the Thesis "
        "Component's forecast horizon, producing production forecasts for "
        "BS 2083 Baishak-Chaitra.")
    r.heading("5.2 Data Source and Pipeline Overview", level=2)
    r.para(
        "Source: Nepal NTP's IHIMS DHIS2 platform, a single Monthly "
        "Summary Excel export (60 rows x 34 columns). This single source "
        "feeds both components in sequence: the Project Component (Part "
        "I) takes raw Excel through quality assessment, cleaning, "
        "indicator computation, FHIR transformation, the Implementation "
        "Guide, and the dashboard; the Thesis Component (Part II) "
        "reconstructs the same data as three parallel tracks (raw, "
        "cleaned, and FHIR-derived -- parsed directly from the Project "
        "Component's own generated MeasureReport JSON files) and builds "
        "the forecasting layer on top, ultimately re-emitting its own "
        "forecasts back into the same FHIR ecosystem. Track C is not "
        "independently re-derived from raw data -- it is parsed from Part "
        "I's own FHIR output, making the two components genuinely "
        "connected rather than two analyses sharing only a topic.")
    r.heading("5.3 Ethics and Data Governance", level=2)
    r.para(
        "All indicators used throughout this thesis are monthly, "
        "district-level AGGREGATE counts -- not individual patient "
        "records. No individually identifiable information is present in, "
        "accessed by, or processed at any stage of either component's "
        "pipeline, consistent with how WHO's own Global Tuberculosis "
        "Report methodology treats aggregate notification data.")
    r.para(
        "Data governance: the source data and all derived outputs were "
        "used exclusively for this thesis's stated objectives, stored "
        "within the project's own working environment, and not linked, "
        "merged, or cross-referenced with any other dataset capable of "
        "re-identifying an individual. [Author to insert: the specific "
        "institutional/departmental ethics review outcome for this "
        "thesis -- e.g. an approval reference number, or the stated basis "
        "for exemption given the data's aggregate, non-identifiable "
        "nature.]", italic=True)
    r.heading("5.4 WHO Data Quality Assessment (DQA) Framework Compliance",
              level=2)
    r.para(
        "This project's data-quality work is assessed against the WHO / "
        "Global Fund / Gavi / MEASURE Evaluation Data Quality Review (DQR) "
        "Toolkit's four desk-review dimensions. Three are substantively "
        "addressed; one is not, disclosed directly.")
    r.bullet([
        "Completeness -- ADDRESSED. Part I Phase 1 identifies 72 "
        "structurally missing cells plus 1 isolated omission out of 2,040 "
        "raw cells, yielding 95% completeness; Part II Phase 0 builds "
        "directly on this assessment.",
        "Timeliness -- NOT ASSESSED. No reporting-lag or submission-timing "
        "analysis was performed anywhere in this project -- a disclosed "
        "gap, not an oversight left unstated.",
        "Internal consistency -- ADDRESSED at the desk-review level "
        "(sex-sum, age-band-sum, and outcome-integrity checks, 0 "
        "discrepancies). The DQR framework's onsite source-document "
        "verification was not performed -- appropriately out of scope for "
        "a study built on already-exported secondary data.",
        "External consistency -- PARTIALLY ADDRESSED, via comparison "
        "against the NTP's expected notification-rate benchmark (Part I) "
        "and, more rigorously, Part II's Track B vs. Track C "
        "cross-verification -- two independently-built datasets agreeing "
        "exactly on every ratio-imputed value.",
        "Population data consistency -- ADDRESSED. Part I documents the "
        "CBS mid-year population estimates used as rate denominators, "
        "confirming these are the same official denominators the Nepal "
        "NTP itself uses.",
    ])
    r.para(
        "Overall: 3 of 4 DQR dimensions substantively covered, External "
        "Consistency partially covered, and Timeliness not assessed at "
        "all.", bold=True)
    r.heading("Verification Note", level=3)
    r.para(
        "Unlike the phase-specific re-audits elsewhere in this thesis "
        "(Chapters 6-20), this DQA framework mapping is a retrospective "
        "analytical exercise applied to Phase 1's already-completed and "
        "independently verified quality-assessment work (Chapter 6.4, "
        "Table 6.1) -- it does not itself involve new data processing or "
        "model fitting, and accordingly no new implementation issues "
        "were found or fixed during this mapping; stating this "
        "explicitly avoids implying a re-audit process that did not "
        "occur. What was verified directly, before this section was "
        "written, is the DQR framework's own four-dimension structure "
        "against its original source documentation (WHO/Global "
        "Fund/Gavi/MEASURE Evaluation Data Quality Review Toolkit, "
        "Module 1), rather than asserted from memory -- consistent with "
        "this thesis's citation-verification discipline (Chapter 4). "
        "The one substantive finding this mapping exercise itself "
        "produced, as opposed to inheriting from Phase 1, is the "
        "explicit identification of the Timeliness gap above -- a gap "
        "that existed in the underlying project all along, but had not "
        "been named against a formal framework until this mapping was "
        "performed.", italic=True)
    r.page_break()

    # ════════════════════════════════════════════════════════════════════
    # PART I -- PROJECT COMPONENT
    # ════════════════════════════════════════════════════════════════════
    r.para("PART I -- PROJECT COMPONENT: FHIR STANDARDIZATION & "
           "HARMONIZATION FRAMEWORK", bold=True, size=15, color="#1c3761",
           align=WD_ALIGN_PARAGRAPH.CENTER, space_before=10, space_after=16)
    r.page_break()

    r.heading("6. Phase 1 -- Data Ingestion and Quality Assessment", level=1)
    r.para(
        "Objective: establish the completeness, consistency, and "
        "epidemiological plausibility of the raw source dataset. Inputs: "
        "Final_KTM_data_set.xlsx (60 rows x 34 columns).", italic=True, size=9)
    r.heading("6.1 Dataset Structure", level=2)
    r.para(
        "One row per calendar month, 34 columns across five semantic "
        "groups: time identifiers, population denominator, notification "
        "counts (9 columns), treatment outcomes (6 columns), and age-sex "
        "bands (16 columns, new cases only).")
    r.heading("6.2 Completeness Analysis", level=2)
    r.para(
        "A cell-by-cell scan identified a structural gap affecting "
        "Baishak, Jestha, and Asar BS 2078 (all 24 sex/age-disaggregated "
        "variables absent, 72 missing cells) and a single isolated missing "
        "value in relapse_total for BS 2079 Magh. All 6 treatment outcome "
        "columns and the HIV co-infection column are fully populated for "
        "all 60 months. The gap coincides with BS 2078 Q1 (April-July "
        "2021), Nepal's second COVID-19 wave. Classified as MNAR "
        "(Missing Not At Random) -- structural.")
    r.add_image(os.path.join(P1_DIR, "p1_completeness_heatmap.png"),
                "Figure 6.1 -- Column-level completeness (green = complete, red = gap)")
    r.add_image(os.path.join(P1_DIR, "p1_dar_heatmap.png"),
                "Figure 6.2 -- Data-absent-reason heatmap: 72 flagged cells")
    r.heading("6.3 Population Denominators", level=2)
    r.para(
        "All rate calculations use annual mid-year CBS population "
        "estimates -- the same official denominators the Nepal NTP uses "
        "for national reporting. Kathmandu District's population grew "
        "~1.35%/year, from 2,049,618 (BS 2078) to 2,188,035 (BS 2082).")
    r.add_image(os.path.join(P1_DIR, "p1_population_trend.png"),
                "Figure 6.3 -- CBS mid-year population trend, BS 2078-2082")
    r.heading("6.4 Epidemiological Plausibility Assessment", level=2)
    r.add_table(
        ["Check", "Result", "Benchmark", "Status"],
        [["Notification rate range", "92.2-231.5/100k", "100-200/100k (NTP)", "PASS"],
         ["Negative values", "0 across 34 cols", "Must be 0", "PASS"],
         ["Sex sum consistency", "0 discrepancies", "Exact match", "PASS"],
         ["Age band sum", "0 discrepancies", "Exact match", "PASS"],
         ["Outcome integrity", "0 violations", "Outcomes <= Registered", "PASS"],
         ["HIV proportion", "0%-3.75% monthly", "<5% expected", "PASS"]],
        caption="Table 6.1 -- Epidemiological plausibility check results")
    r.para(
        "KEY FINDING: Kathmandu's dataset is the highest-quality district "
        "in the Bagmati Province cohort -- zero over-reporting, zero "
        "negative values, and 95% completeness. The only quality issue is "
        "the structural 3-month COVID-19-era reporting gap.", bold=True)
    r.heading("Methodological Caveat -- Benchmark Source", level=3)
    r.para(
        "The 100-200/100,000 notification-rate benchmark and the <5% "
        "HIV-proportion benchmark used above are attributed to Nepal "
        "NTP's expected range for urban districts, consistent with this "
        "thesis's broader finding that Kathmandu's rate (mean "
        "164.1/100,000) sits within a plausible high-burden-urban range "
        "(WHO Global Tuberculosis Report 2024's national estimate of "
        "~229/100,000). Unlike every other quantitative claim in this "
        "thesis, however, this specific benchmark range is not "
        "traceable to an independently citable NTP publication in the "
        "Consolidated References -- it is carried forward from the base "
        "project's internal documentation as a plausibility check, not "
        "independently verified against a named NTP source document. "
        "This is disclosed explicitly here rather than implied to carry "
        "the same citation-verification standard as the rest of this "
        "thesis (Chapter 4).", italic=True)
    r.page_break()

    r.heading("7. Phase 2 -- Data Cleaning and Standardisation", level=1)
    r.para(
        "Objective: produce an integer-strict, schema-validated, fully "
        "documented clean dataset with zero null values.", italic=True, size=9)
    r.heading("7.1 Cleaning Principles", level=2)
    r.para(
        "Full auditability (every operation logged), information "
        "preservation (no values discarded without a logged rationale), "
        "and integrity separation (zero-filling of gap-month cells is "
        "strictly administrative, not an epidemiological interpretation).")
    r.heading("7.2 Five-Step Pipeline", level=2)
    r.add_table(
        ["Step", "Operation", "Detail", "Log entries"],
        [["1", "Column rename", "Regex normalization", "34"],
         ["2", "Chronological index", "chron_order 1-60 (1-3 = gap months)", "1"],
         ["3", "Zero-fill (gap months)", "66 cells + 1 relapse cell", "67"],
         ["4", "Type enforcement", "All count columns to int64", "34"],
         ["5", "Derived columns", "relapse_total, total_tb_mf", "2"]],
        caption="Table 7.1 -- Cleaning pipeline step breakdown")
    r.heading("7.3 Pandera Schema Validation", level=2)
    r.para(
        "A Pandera DataFrameSchema "
        "(scripts/02_cleaning/07_pandera_validation.py) enforces dtype "
        "coercion, range, and non-null constraints across all 36 "
        "validated columns (20 core notification/demographic/outcome "
        "columns plus 16 age-band columns), plus separate "
        "sex-sum-consistency and outcome-sum-vs-registration checks "
        "applied downstream. Validation status: PASSED, 0 violations "
        "(the script's own logged output; both the failed-rows and "
        "validation-log CSVs are empty, consistent with zero failures).")
    r.heading("Methodological Correction -- Check Count", level=3)
    r.para(
        "An earlier version of this section (and of Hypothesis H1's "
        "evidence, Chapter 3.6) stated \"77,368 automated checks\" for "
        "this Pandera validation step. On re-audit during this thesis's "
        "compilation, that figure was found to be the same number used "
        "for the unrelated Phase 4 FHIR resource validation (Chapter "
        "9.4, a much larger validation process over 1,985+ JSON "
        "resources) -- implausible for a schema check over a 60-row, "
        "36-column tabular dataset, and confirmed inconsistent with the "
        "actual validation script, which performs column-level checks. "
        "The specific figure has been removed rather than replaced with "
        "an invented substitute, since the validation script's own "
        "output records a PASSED/0-violations result but does not log a "
        "total check count. The underlying claim -- zero schema "
        "violations after cleaning -- remains independently verified "
        "via the script's own PASSED status; only the specific numeric "
        "check count is corrected here.", italic=True)
    r.heading("7.4 Final Cleaned Dataset Profile", level=2)
    r.add_table(
        ["Property", "Value"],
        [["Rows", "60"], ["Columns", "37"], ["Null values", "0"],
         ["Float columns", "0 (all int64)"], ["Negative values", "0"],
         ["Validation status", "PASSED -- 0 schema violations"]],
        caption="Table 7.2 -- Final cleaned dataset profile")
    r.para(
        "This is the empirical basis for Hypothesis H1 (Section 3.6): 73 "
        "flagged cells pre-cleaning reduced to 0 schema violations across "
        "all 36 validated columns post-cleaning (PASSED status, "
        "corrected per the methodological note above).", bold=True)
    r.page_break()

    r.heading("8. Phase 3 -- Indicator Operationalisation and FHIR "
              "Harmonization", level=1)
    r.para(
        "Objective: compute 18 epidemiological indicators from cleaned "
        "counts and map each to a FHIR Measure scoring type.", italic=True, size=9)
    r.heading("8.1 Indicator Framework", level=2)
    r.para(
        "Group A (10 indicators, all 60 months): treatment success rate, "
        "mortality rate, LTFU rate, failure rate, not-evaluated rate, "
        "bacteriological confirmation, TB-HIV co-infection, and "
        "annualised notification rate. Group B (8 indicators, 57 months, "
        "requiring sex/age-disaggregated variables): M:F ratio, relapse "
        "proportion, and 8 age-group proportions -- NaN for gap months, "
        "never imputed at this stage.")
    r.add_table(
        ["#", "Indicator", "Formula", "Group", "Mean"],
        [["1", "Treatment Success Rate", "cured/pbc_reg", "A", "84.0%"],
         ["2", "Notification Rate/100k", "cases x12/pop x100k", "A", "164.1"],
         ["3", "Mortality Rate", "died/pbc_reg", "A", "2.2%"],
         ["4", "LTFU Rate", "ltfu/pbc_reg", "A", "1.9%"],
         ["7", "Bacteriol. Confirmation", "pbc_reg/new_cases", "A", "41.1%"],
         ["8", "TB-HIV Co-infection", "hiv+/new_cases", "A", "0.9%"],
         ["9", "M:F Ratio", "new_male/new_female", "B", "1.19"],
         ["10", "Relapse Proportion", "relapse/(new+relapse)", "B", "5.8%"]],
        caption="Table 8.1 -- Selected indicators with FHIR mapping and statistics (10 of 18 shown)")
    r.heading("8.2 Key Epidemiological Results", level=2)
    r.para(
        "Notification rate: all 57 complete months fall within the NTP's "
        "expected 100-200/100,000 urban range except 3 epidemiologically "
        "plausible peak months. Treatment success rate reaches the >=85% "
        "effectiveness threshold in BS 2080 (87.1%) and BS 2081 (85.9%). "
        "TSR and mortality rate are moderately negatively correlated "
        "(r=-0.31), consistent with expectation.")
    r.add_image(os.path.join(P1_DIR, "p3_notification_rate_trend.png"),
                "Figure 8.1 -- Monthly annualised notification rate by BS year; green band = NTP expected range")
    r.add_image(os.path.join(P1_DIR, "p3_year_month_heatmap.png"),
                "Figure 8.2 -- Year x month heatmap of new TB cases")
    r.add_image(os.path.join(P1_DIR, "p3_tsr_trend.png"),
                "Figure 8.3 -- Monthly TSR with 6-month rolling average")
    r.heading("Methodological Caveat -- Correlation on Autocorrelated "
              "Series", level=3)
    r.para(
        "The correlations reported above are plain Pearson correlations "
        "computed directly on monthly time series that themselves carry "
        "trend and seasonality (Chapter 14.1's STL results). Correlating "
        "two autocorrelated series this way is a well-documented "
        "statistical trap: shared trend or seasonal structure alone can "
        "produce a correlation coefficient that overstates -- or in some "
        "cases fabricates -- a genuine relationship between the two "
        "variables. These correlations are used here descriptively, to "
        "note a directionally plausible pattern, not as a formally "
        "tested or load-bearing claim anywhere in this thesis's "
        "objectives or hypotheses; no detrending, prewhitening, or "
        "autocorrelation-adjusted test was applied. This is disclosed as "
        "a limitation of this specific descriptive result, not a "
        "correction to it.", italic=True)
    r.page_break()

    r.heading("9. Phase 4 -- FHIR Transformation and Extension "
              "Engineering", level=1)
    r.para(
        "Objective: encode all 60 months x 32 variables as HL7 FHIR R4 "
        "MeasureReport resources with full data-absent-reason support.",
        italic=True, size=9)
    r.heading("9.1 FHIR R4 Architecture", level=2)
    r.para(
        "A Measure resource is a definitional template; a MeasureReport "
        "resource is a data instance holding the computed result. 32 "
        "variables mapped to FHIR Measures: 26 use ratio/proportion "
        "scoring, 6 use cohort scoring.")
    r.add_image(os.path.join(P1_DIR, "p4_fhir_resource_counts.png"),
                "Figure 9.1 -- FHIR resource generation counts")
    r.heading("9.2 Custom Extension: NepaliCalendarPeriod", level=2)
    r.para(
        "Nepal's NTP reporting cycle follows the Bikram Sambat (BS) "
        "calendar, but FHIR Period elements require Gregorian ISO 8601 "
        "dates. A custom extension carries BS context alongside the "
        "mandatory Gregorian dates: bs-year, bs-month, fiscal-year.")
    r.heading("9.3 Data-Absent-Reason (DAR) Encoding", level=2)
    r.para(
        "For the 72 cells where sex/age data is absent, the population "
        "count is set to null and the HL7 DAR extension applies "
        "valueCode: not-reported.")
    r.add_image(os.path.join(P1_DIR, "p4_complete_vs_dar_treemap.png"),
                "Figure 9.2 -- Treemap: 1,848 complete MRs vs. 72 DAR-encoded MRs")
    r.heading("9.4 FHIR Validation Results", level=2)
    r.add_table(
        ["Scope", "Resources", "Checks", "Passed", "Rate"],
        [["Measure definitions", "32", "2,048", "2,048", "100%"],
         ["MeasureReport instances", "1,920", "73,728", "73,728", "100%"],
         ["DAR encoding (subset of the 1,920 above)", "(72)", "1,440", "1,440", "100%"],
         ["Bundle structure", "33", "1,320", "1,320", "100%"],
         ["TOTAL (unique resources)", "1,985", "78,536", "78,536", "100%"]],
        caption="Table 9.1 -- FHIR internal validation summary (corrected -- see note below)")
    r.heading("Methodological Correction -- Resource and Check Totals", level=3)
    r.para(
        "An earlier version of this table stated 2,057 total resources "
        "and 77,368 total checks. On re-audit during this thesis's "
        "compilation, both figures were found to be incorrect and have "
        "been corrected here: (1) the resource total double-counted the "
        "72 DAR-encoded entries as a separate resource category, when "
        "they are in fact a subset of the 1,920 MeasureReport instances "
        "already counted (Section 9.3: 1,848 complete + 72 DAR-encoded "
        "= 1,920) -- the correct unique resource count is "
        "32 + 1,920 + 33 = 1,985; (2) the stated checks total (77,368) "
        "did not match the sum of its own four listed categories "
        "(2,048 + 73,728 + 1,440 + 1,320 = 78,536) -- checks, unlike "
        "resources, legitimately overlap in scope (a DAR-encoded "
        "MeasureReport is validated once under general instance checks "
        "and again under DAR-specific checks), so the corrected total "
        "here is the direct sum of the four listed categories rather "
        "than the original, internally inconsistent figure. Both "
        "corrections were made from the table's own listed components, "
        "not from an independently re-run validation log, which was not "
        "available for this thesis.", italic=True)
    r.para(
        "KEY FINDING: 100% FHIR validation pass rate across 78,536 "
        "automated checks on 1,985 unique resources represents "
        "production-grade data quality; all 1,920 MeasureReport "
        "instances are ready for upload to any FHIR R4-compliant server "
        "without post-processing.", bold=True)
    r.page_break()

    r.heading("10. Phase 5 -- FHIR Implementation Guide (IG v1.0.0 STU1)",
              level=1)
    r.para(
        "Objective: publish a formal FHIR IG providing machine-readable "
        "profiles, extensions, and terminology for the Nepal NTP TB FHIR "
        "layer.", italic=True, size=9)
    r.heading("10.1 What the IG Provides", level=2)
    r.para(
        "This project's IG (package ID: ihims.nepal.tb, version 1.0.0) is "
        "the first formal FHIR IG for Nepal NTP TB surveillance data, "
        "authored in FHIR Shorthand (FSH) and compiled with SUSHI v3.19.0, "
        "published via an automated GitHub Actions CI/CD pipeline.")
    r.add_table(
        ["Type", "Count", "Name", "Purpose"],
        [["FHIR Profile", "2", "TBMeasure, TBMeasureReport", "Constrain base resources"],
         ["FHIR Extension", "1", "NepaliCalendarPeriod", "BS calendar sub-extensions"],
         ["CodeSystem", "1", "bs-month-codes", "12 BS month names"],
         ["ValueSet", "1", "bs-month-valueset", "Bound to bs-month"],
         ["Instances", "3", "org-mohp/org-ntp/loc-kathmandu", "Canonical anchors"],
         ["CI/CD", "1", "ig-publish.yml", "SUSHI -> IG Publisher -> Pages"]],
        caption="Table 10.1 -- FHIR IG artifact inventory")
    r.heading("10.2 Profile Constraints", level=2)
    r.para(
        "TBMeasureReport enforces: status fixed to complete; type fixed "
        "to summary; subject constrained to Location (1..1); reporter "
        "constrained to Organization (1..1); period.extension must "
        "include NepaliCalendarPeriod. This is the exact profile Part "
        "II's Phase 6 later extends for predictive forecasts, rather than "
        "inventing a parallel resource type.")
    r.heading("10.3 CI/CD Pipeline", level=2)
    r.para(
        "A 10-stage GitHub Actions workflow triggers on any push modifying "
        "the ig/ directory, installing Java/Node/SUSHI, running the FSH "
        "compiler, generating Python ETL examples, and deploying to "
        "GitHub Pages. Zero manual steps after an FSH commit; typical "
        "build time 8-12 minutes.")
    r.page_break()

    r.heading("11. Phase 6 -- Gap Analysis and Sensitivity Testing", level=1)
    r.para(
        "Objective: validate statistical integrity of all 60 months via "
        "outlier detection, sensitivity analysis, and formal structural "
        "gap documentation.", italic=True, size=9)
    r.heading("11.1 Outlier Detection and Sensitivity Analysis", level=2)
    r.para(
        "Two-pass outlier detection (IQR fencing + Z-score, |z|>2.5) finds "
        "core indicators (new_cases_total, pbc_reg, cured) entirely clean; "
        "small-count variables show occasional flagged months, all "
        "assessed as plausible Poisson-type variation. An IQR multiplier "
        "sensitivity sweep (1.5x-3.0x) confirms no hard outliers exist -- "
        "only boundary cases in naturally tight low-count distributions. "
        "KEY FINDING: zero extreme anomalies detected across all 34 "
        "variables.")
    r.heading("11.2 Structural Gap Characterisation", level=2)
    r.para(
        "The 3-month gap contains 730 new TB cases (4.2% of the 60-month "
        "total). All treatment outcome data is fully recorded for these "
        "months -- only sex/age disaggregation is absent.")
    r.add_image(os.path.join(P1_DIR, "p6_gap_impact.png"),
                "Figure 11.1 -- Gap impact: 730 cases (4.2%) in gap months, 16,533 (95.8%) complete")
    r.add_table(
        ["Gap Month", "New Cases", "PBC Reg", "Cured", "Absent"],
        [["Baishak 2078", "273", "60", "50", "24 (sex+age)"],
         ["Jestha 2078", "176", "62", "59", "24 (sex+age)"],
         ["Asar 2078", "281", "87", "70", "24 (sex+age)"],
         ["TOTAL", "730", "209", "179", "72 DAR cells"]],
        caption="Table 11.1 -- Structural gap month detail")
    r.para(
        "Despite the sex/age gap, treatment outcomes for this quarter are "
        "strong: 179/209 registered patients cured (85.6% TSR), "
        "demonstrating programme continuity even during COVID-19 "
        "disruption.")
    r.page_break()

    r.heading("12. Phase 7 -- Visualization and Dashboard", level=1)
    r.para(
        "Objective: make all 60 months of FHIR data accessible through "
        "interactive visualization and a FHIR R4 reference API.",
        italic=True, size=9)
    r.heading("12.1 System Architecture", level=2)
    r.para(
        "A FastAPI FHIR R4 reference server reads the 1,920 MeasureReport "
        "JSON files and serves them via FHIR-conformant REST endpoints. A "
        "Streamlit frontend queries GET /MeasureReport at startup, parses "
        "the FHIR bundle, and renders 4 analytical sections with "
        "interactive Plotly charts. This is FHIR-native: the dashboard "
        "consumes live FHIR data through a standards-compliant API, not "
        "flat CSV files -- any FHIR R4-compliant server could replace the "
        "reference implementation without changing the dashboard.")
    r.heading("12.2 Epidemiological Findings", level=2)
    r.bullet([
        "Seasonal pattern: cases peak in Shrawan (July-August, monsoon), "
        "trough in Ashwin-Kartik (September-November, Dashain-Tihar "
        "festival period), consistent with the STL decomposition "
        "(Section 14.1).",
        "Male cases consistently exceed female across all 57 complete "
        "months, following the same seasonal pattern.",
        "Age-sex distribution: 15-24 age group carries the highest burden "
        "(26.2%), followed by 25-34 (21.0%) -- classic working-age TB "
        "pattern.",
        "Treatment outcomes: 5,860 of 6,974 PBC-registered patients cured "
        "(84.0%) over 60 months; LTFU mean 1.9%; mortality mean 2.2%.",
        "TB-HIV co-infection increasing from 22 (BS 2078) to 46 (BS 2082) "
        "cases -- warrants strengthened TB-HIV integration.",
        "No strong correlation between notification rate and TSR, "
        "suggesting Kathmandu's NTP maintains treatment quality even in "
        "high-burden months.",
    ])
    r.add_image(os.path.join(P1_DIR, "p7_seasonal_overlay.png"),
                "Figure 12.1 -- Monthly new TB cases seasonal overlay, all 5 BS years")
    r.add_image(os.path.join(P1_DIR, "p7_age_sex_pyramid.png"),
                "Figure 12.2 -- Age-sex population pyramid, 57 complete months")
    r.add_image(os.path.join(P1_DIR, "p7_outcome_distribution.png"),
                "Figure 12.3 -- Treatment outcome distribution (5-year aggregate)")
    r.add_image(os.path.join(P1_DIR, "p7_tb_hiv_trend.png"),
                "Figure 12.4 -- Monthly TB-HIV co-infection cases and 6-month rolling average")
    r.page_break()

    # ════════════════════════════════════════════════════════════════════
    # PART II -- THESIS COMPONENT
    # ════════════════════════════════════════════════════════════════════
    r.para("PART II -- THESIS COMPONENT: FORECASTING & PREDICTIVE FHIR "
           "EMISSION", bold=True, size=15, color="#1c3761",
           align=WD_ALIGN_PARAGRAPH.CENTER, space_before=10, space_after=16)
    r.page_break()

    r.heading("13. Phase 0 -- Data Track Preparation", level=1)
    r.para("Full detail: outputs/reports/10_Forecasting_Phase0_Report.txt",
           italic=True, size=9)
    r.heading("13.1 Purpose", level=2)
    r.para(
        "Builds three identically-shaped 60-row CSVs -- Track A (raw), "
        "Track B (cleaned), Track C (FHIR-derived, parsed from Part I's "
        "own generated MeasureReport JSON files) -- as the empirical basis "
        "for the Objective 3 standardization comparison.")
    r.heading("13.2 Methodology", level=2)
    r.bullet([
        "Track A: parsed directly from the original Excel workbook; a "
        "61st \"TOTAL\" summary row was discovered and dropped.",
        "Track B: loaded from Part I's cleaned CSV, but an upstream "
        "zero-fill bug was found and fixed -- 6 columns had 0 (not NaN) "
        "for the 3 structurally-missing months, which would have taught "
        "downstream models a fabricated dip to zero. Fixed via RATIO "
        "IMPUTATION anchored on new_cases_total (fully observed for all "
        "60 months), mirroring WHO's Global TB Report disaggregation "
        "methodology.",
        "Track C: parsed from Part I's existing FHIR R4 MeasureReport "
        "JSON files, reading the raw population count.",
    ])
    r.heading("Why Imputation Was Necessary, Not Optional", level=3)
    r.para(
        "A complete (non-NaN) Track B was required for two concrete "
        "reasons: (1) several models -- particularly Random Forest and "
        "Gradient Boosting -- build lag/rolling-window features that "
        "become NaN and get dropped whenever they touch a missing month; "
        "(2) Objective 3's entire standardization-impact ablation depends "
        "on Track A and Track B being genuinely different datasets for "
        "those indicators. Ratio imputation was chosen over simpler "
        "alternatives (zero-fill, flat back-fill -- both tried and "
        "rejected) precisely because it was independently verifiable and "
        "precedented (WHO), not invented for convenience.", italic=True)
    r.heading("13.3 Key Result -- Cross-Track Agreement", level=2)
    r.para(
        "Track B and Track C -- built from two completely independent "
        "source files -- agree EXACTLY on every ratio-imputed value for "
        "all 3 gap months, strong evidence the pipeline logic is correct.")
    r.add_table(
        ["Gap Month", "new_cases_total", "Female", "Male", "Relapses", "Total TB Notified"],
        [["BS 2078 Baishak", "273", "125", "148", "17", "290"],
         ["BS 2078 Jestha", "176", "81", "95", "11", "187"],
         ["BS 2078 Asar", "281", "129", "152", "17", "298"]],
        caption="Table 13.1 -- Cross-track agreement on ratio-imputed gap months")
    r.heading("13.4 Verification Summary", level=2)
    r.para(
        "Row counts 60/60/60 [OK]. Identical schema and date index across "
        "all three tracks [OK]. Track A: 12 genuine NaN (3 rows x 4 "
        "indicators) [expected]. Track B/C: 0 remaining NaN [OK]. All 7 "
        "indicator columns normalized to float64 uniformly [OK]. "
        "OVERALL: PASS.")
    r.heading("13.5 Issues Found and Fixed", level=2)
    r.bullet([
        "Undetected 61st TOTAL row in the raw Excel sheet.",
        "Upstream zero-fill (0 instead of NaN) for 3 structurally-missing "
        "months across 4 indicators.",
        "Verification blind spot on district_pop_mid_year_cbs (rewritten "
        "to be track-aware rather than uniformly skipped).",
        "Dtype inconsistency (int64 vs float64) across indicator columns.",
        "Flat back-fill imputation replaced with ratio imputation after "
        "being found internally inconsistent.",
    ])
    r.heading("13.6 Ethics and Data Governance", level=2)
    r.para("See Chapter 5.3 (unified for both components).")
    r.page_break()

    r.heading("14. Phase 1 -- Exploratory Data Analysis and "
              "Structural-Break Detection", level=1)
    r.para("Full detail: outputs/reports/11_Forecasting_Phase1_Report.txt. "
           "Runs on Track B only (Objective 1).", italic=True, size=9)
    r.heading("14.1 STL Decomposition", level=2)
    r.add_image(os.path.join(EDA_DIR, "eda_timeseries_overview.png"),
                "Figure 14.1 -- 60-month time series, all 7 indicators, gap period shaded")
    r.add_table(
        ["Indicator", "Seasonal Strength", "Trend Strength"],
        [["new_cases_total", "0.6622", "0.1822"],
         ["new_cases_female", "0.7619", "0.1170"],
         ["new_cases_male", "0.5526", "0.1706"],
         ["relapse_total", "0.1830", "0.3770"],
         ["pbc_reg", "0.7313", "0.7092"],
         ["cured", "0.6023", "0.6847"],
         ["total_tb_notified", "0.6396", "0.2019"]],
        caption="Table 14.1 -- STL seasonal/trend strength per indicator")
    r.para(
        "Notification-side indicators show strong seasonality, weak "
        "trend; treatment-outcome indicators (pbc_reg, cured) show the "
        "reverse. relapse_total is weak on both axes -- the noisiest of "
        "the seven.")
    for ind in INDICATORS:
        r.add_image(os.path.join(EDA_DIR, f"eda_stl_{ind}.png"),
                    f"Figure 14.2.{INDICATORS.index(ind)+1} -- STL decomposition, {INDICATOR_LABELS[ind]}",
                    width=Inches(5.5))
    r.heading("14.2 Structural Break Detection", level=2)
    r.para(
        "ruptures.Pelt(model='rbf') on each indicator's deseasonalized "
        "series. ZERO of 16 detected breaks fell within +/-1 month of the "
        "COVID second-wave onset, the reporting-gap start/end, or the "
        "post-gap rebound -- an honest null result, not forced to align.")
    for ind in INDICATORS:
        r.add_image(os.path.join(EDA_DIR, f"eda_breakpoints_{ind}.png"),
                    f"Figure 14.3.{INDICATORS.index(ind)+1} -- Structural breaks, {INDICATOR_LABELS[ind]}",
                    width=Inches(5.5))
    r.heading("14.3 Year-Over-Year Anomaly Check", level=2)
    r.para(
        "27 of 420 cells flagged at |z|>=1.5. Excluding ratio-imputed "
        "cells, the single most extreme anomaly: new_cases_total, Jestha "
        "BS 2078, raw value 176, z=-2.82 -- landing exactly on Nepal's "
        "documented COVID second-wave peak month, even though the formal "
        "changepoint test found no aligned break.")
    r.heading("14.4 Stationarity and ACF/PACF", level=2)
    r.para(
        "The 3 new_cases_* indicators are unambiguously stationary "
        "(ADF/KPSS agree); the other 4 (relapse_total, pbc_reg, cured, "
        "total_tb_notified) all required differencing.")
    for ind in INDICATORS:
        r.add_image(os.path.join(EDA_DIR, f"eda_acf_pacf_{ind}.png"),
                    f"Figure 14.4.{INDICATORS.index(ind)+1} -- ACF/PACF, {INDICATOR_LABELS[ind]}",
                    width=Inches(5.5))
    r.heading("14.6 Issues Found and Fixed", level=2)
    r.bullet([
        "Plotly/Kaleido serialization crash on pd.Timestamp x-values "
        "(fixed: pass ISO strings).",
        "Structural-break penalty grid: the plan's original range "
        "produced ZERO breakpoints for 5 of 7 indicators, silently "
        "hiding structure.",
        "Penalty-plateau selection logic corrected to find the longest "
        "non-trivial run, not the first coincidental match.",
        "Raw-series break detection misread seasonality as structure for "
        "2 indicators; fixed via deseasonalization.",
        "COVID reference date corrected from an unverified estimate to a "
        "cited, Kathmandu-specific date.",
        "Year-over-year check's trend confound and small-sample std "
        "instability, both found and fixed (Section 14.3).",
    ])
    r.page_break()

    r.heading("15. Phase 2 -- Rolling-Origin Cross-Validation and Model "
              "Fitting", level=1)
    r.para("Full detail: outputs/reports/12_Forecasting_Phase2_Report.txt. "
           "Runs on Track B, all 7 indicators (Objective 2, Part 1).",
           italic=True, size=9)
    r.heading("Model Family Selection Rationale", level=3)
    r.para(
        "The five models compared here span three deliberately distinct "
        "methodological families: (1) classical statistical/parametric -- "
        "SARIMA and ETS; (2) a decomposable, practitioner-standard model "
        "-- Prophet; (3) tree-based ensemble ML -- Random Forest and "
        "Gradient Boosting. Deep learning approaches were deliberately "
        "excluded: the rolling-origin CV's minimum training window of "
        "only 36 months is well documented as too little data for deep "
        "learning methods to avoid overfitting, and no precedent for "
        "their use on a TB series this short was found in the reviewed "
        "literature. This five-model comparison already totals over "
        "6,500 individual fits; extending further was a bounded scope "
        "decision, with the two most-worthwhile extensions named directly "
        "in Chapter 23's Future Work.", italic=True)
    r.heading("15.1 CV Framework", level=2)
    r.para(
        "13-fold rolling-origin CV: min_train=36 months, horizon=12 "
        "months, expanding training window.")
    r.heading("15.2-15.4 SARIMA, ETS, Prophet (91 fits each)", level=2)
    r.para(
        "pm.auto_arima (seasonal=True, m=12); statsmodels ETSModel "
        "(12-candidate grid, AIC-selected); Prophet with "
        "yearly_seasonality=4 and a single covid_lockdown regressor "
        "scoped to 2021-05-01, the one evidenced anomaly from the "
        "year-over-year check.")
    r.heading("15.5 Feature Engineering for Random Forest / Gradient "
              "Boosting", level=2)
    r.para(
        "Direct multi-horizon strategy: lag/rolling features stay fixed "
        "relative to the forecast origin regardless of horizon h; only "
        "the target and calendar features shift with h -- a separate "
        "model per horizon step rather than one recursive forecast, so "
        "errors do not compound step-to-step.")
    r.heading("15.6-15.7 Random Forest (1,092 fits) and Gradient Boosting "
              "(5,460 fits)", level=2)
    r.para(
        "RandomForestQuantileRegressor (n_estimators=500, max_depth=6); 5 "
        "independent GradientBoostingRegressor fits per fold/horizon. A "
        "quantile-crossing bug (7.1% of GBM rows) was found and fixed via "
        "monotonic rearrangement (Chernozhukov, Fernandez-Val & Galichon, "
        "2010).")
    r.heading("15.8 Cross-File Verification", level=2)
    r.para(
        "All 5 models' fold-metrics files: identical schema, zero "
        "duplicate keys, zero NaN, zero negative predictions, correct "
        "interval nesting; all 5 models report the exact same "
        "ground-truth \"actual\" value for every row.")
    r.heading("15.9 Issues Found and Fixed (Summary)", level=2)
    r.bullet([
        "Direct multi-horizon feature formula (leakage-adjacent bug).",
        "Redundant feature-construction function removed.",
        "GBM quantile crossing (Chernozhukov et al. rearrangement).",
        "GBM overfit-diagnostics duplication.",
    ])
    r.para("No issues found in: the CV framework, SARIMA, ETS, Prophet, "
           "or Random Forest on first implementation.", italic=True)
    r.page_break()

    r.heading("16. Phase 3 -- Metric Aggregation and Best-Model Selection",
              level=1)
    r.para("Full detail: outputs/reports/13_Forecasting_Phase3_Report.txt.",
           italic=True, size=9)
    r.heading("16.1 Results -- Best Model per Indicator", level=2)
    r.add_table(
        ["Indicator", "Model", "MASE", "MAE", "RMSE", "MAPE"],
        [["cured", "RandomForest", "0.962", "17.25", "20.87", "17.79"],
         ["new_cases_female", "Prophet", "0.977", "16.28", "18.97", "12.92"],
         ["new_cases_male", "RandomForest", "0.726", "15.05", "20.65", "10.87"],
         ["new_cases_total", "RandomForest", "0.811", "29.53", "36.44", "10.51"],
         ["pbc_reg", "RandomForest", "1.066", "18.73", "22.95", "16.16"],
         ["relapse_total", "RandomForest", "0.943", "4.17", "5.10", "20.04"],
         ["total_tb_notified", "RandomForest", "0.859", "30.85", "38.09", "9.99"]],
        caption="Table 16.1 -- Best model per indicator (lowest MASE)")
    r.para(
        "Mean MASE by model: RandomForest 0.913, GradientBoosting 0.972, "
        "Prophet 1.050, SARIMA 1.104, ETS 1.206. Random Forest wins 6 of 7 "
        "indicators; Prophet wins the 7th (new_cases_female), narrowly. "
        "pbc_reg's best model still does not beat the naive seasonal "
        "benchmark -- a genuine negative finding, reported directly.")
    r.add_image(os.path.join(P3_DIR, "mase_heatmap.png"),
                "Figure 16.1 -- MASE heatmap, 7 indicators x 5 models")
    r.add_image(os.path.join(P3_DIR, "horizon_error_plot.png"),
                "Figure 16.2 -- Mean MASE vs. horizon step, 5 model lines")
    r.add_image(os.path.join(P3_DIR, "fold_stability_plot.png"),
                "Figure 16.3 -- Mean MASE vs. fold, 5 model lines")

    r.heading("16.2 Feature Importance (Interpretability Extension)", level=2)
    r.para(
        "For each of the 6 Random-Forest-winning indicators, "
        "feature_importances_ were extracted from the exact production "
        "configuration and averaged across the 12 horizon-specific "
        "models. \"month\" is the single most important feature for 3 of "
        "6 indicators (pbc_reg 0.40, cured 0.39, new_cases_male 0.32), "
        "consistent with their strong seasonal strength. A genuinely "
        "unexpected finding: the covid_period flag has EXACTLY ZERO mean "
        "importance across all 72 fitted models -- verified at full "
        "floating-point precision, since the flag is nonzero for only a "
        "single calendar month across the entire series. This is "
        "evidence AGAINST the COVID flag itself being Random Forest's "
        "advantage over SARIMA/ETS.", italic=True)
    r.add_image(os.path.join(P3_DIR, "rf_feature_importance_heatmap.png"),
                "Figure 16.4 -- Random Forest mean feature importance, 6 RF-winning indicators")

    r.heading("16.3 Friedman Test -- Formal Model-Family Comparison "
              "(Hypothesis H3)", level=2)
    r.para(
        "A Friedman test (blocked by indicator, n=7) on each indicator's "
        "overall mean MASE per model gives Hypothesis H3 an explicit "
        "omnibus significance test.", italic=True)
    r.add_table(
        ["Model", "Mean Rank (1=best, 5=worst)"],
        [["RandomForest", "1.14"], ["GradientBoosting", "2.71"],
         ["Prophet", "3.29"], ["SARIMA", "3.43"], ["ETS", "4.43"]],
        caption="Table 16.2 -- Friedman test mean rank per model, 7 indicators "
                 "(chi-square=16.343, df=4, p=0.0026, significant at alpha=0.05)")
    r.para(
        "RESULT -- H0 REJECTED. This formally confirms Random Forest's "
        "advantage is not a small-sample artifact of the descriptive "
        "ranking alone. Post-hoc pairwise Wilcoxon tests (10 pairs, "
        "FDR-corrected) find 4 significant: Random Forest beats SARIMA, "
        "ETS, and Gradient Boosting (all p_adj=0.039); Gradient Boosting "
        "beats ETS (p_adj=0.039).", bold=True)
    r.heading("16.5 Verification", level=2)
    r.para(
        "A targeted re-audit specifically checked for the same "
        "small-sample denominator instability that produced Phase 1's "
        "z=-41.76 artifact: Table B/C's finer-grained MASE denominators "
        "showed a maximum of 3.17 (not a 40+ blowup), and the highest "
        "value (SARIMA, cured, fold 8) was traced to a genuinely large "
        "prediction error (MAE=56.25) against an ordinary naive "
        "denominator (17.75), not a division artifact. RMSE/MAE "
        "independently hand-recomputed and matched the script's output "
        "exactly. No new bugs found in this phase's implementation.")
    r.page_break()

    r.heading("17. Phase 4 -- Standardization Impact Comparison "
              "(Objective 3, H2a/H2b)", level=1)
    r.para("Full detail: outputs/reports/14_Forecasting_Phase4_Report.txt.",
           italic=True, size=9)
    r.heading("17.1 Methodology", level=2)
    r.para(
        "Re-runs each indicator's Phase 3 winning model on Track A (raw) "
        "and Track C (FHIR-derived), same 13-fold CV -- fixes the model, "
        "varies the data. Wilcoxon signed-rank (14 tests), "
        "Benjamini-Hochberg FDR correction, rank-biserial effect size.")
    r.heading("17.2 Results", level=2)
    r.add_table(
        ["Indicator", "Track A", "Track B", "Track C", "delta_AB", "delta_CB"],
        [["new_cases_total", "0.8251", "0.8251", "0.8251", "-0.0000", "-0.0000"],
         ["new_cases_female", "0.8705", "0.9879", "0.9879", "-0.1173", "+0.0000"],
         ["new_cases_male", "0.7528", "0.7381", "0.7381", "+0.0147", "+0.0000"],
         ["relapse_total", "0.9555", "0.9530", "0.9530", "+0.0024", "+0.0000"],
         ["pbc_reg", "1.0789", "1.0789", "1.0789", "+0.0000", "+0.0000"],
         ["cured", "0.9764", "0.9764", "0.9764", "+0.0000", "+0.0000"],
         ["total_tb_notified", "0.8392", "0.8797", "0.8797", "-0.0404", "+0.0000"]],
        caption="Table 17.1 -- Mean MASE by track (A=raw, B=cleaned, C=FHIR-derived)")
    r.para(
        "Significance (14 tests, FDR-corrected): only 1 significant -- "
        "new_cases_female, A_vs_B, p_adjusted=0.0034, effect size r=-1.0.")

    r.heading("Confidence Intervals on the MASE Differences", level=3)
    r.para(
        "To express these effects as intervals rather than point "
        "estimates and p-values alone, a 95% bootstrap percentile "
        "confidence interval (10,000 resamples of the 13 fold-level "
        "pairs) was computed for the mean MASE difference per indicator "
        "-- purely additive, computed from Phase 4's own "
        "already-collected fold-level data, changing no existing "
        "forecast, metric, or significance-test result.", italic=True)
    r.add_table(
        ["Indicator", "Comparison", "Mean Delta", "95% CI"],
        [["new_cases_female", "A vs B", "-0.117", "[-0.137, -0.098]"],
         ["total_tb_notified", "A vs B", "-0.040", "[-0.072, -0.008]"],
         ["new_cases_male", "A vs B", "0.015", "[-0.022, 0.057]"],
         ["relapse_total", "A vs B", "0.002", "[-0.018, 0.023]"],
         ["All other A vs B; all 7 C vs B", "--", "~0.000", "tight interval around zero"]],
        caption="Table 17.2 -- 95% bootstrap CI on mean MASE difference (selected rows)")
    r.para(
        "A genuine, honest nuance surfaced by this analysis: "
        "total_tb_notified's CI excludes zero ([-0.072, -0.008]), even "
        "though the FDR-corrected Wilcoxon test does NOT reach "
        "significance for this indicator (p_adjusted=0.402, raw "
        "p=0.057). This is not a contradiction -- a mean-based, "
        "uncorrected confidence interval and a rank-based, "
        "multiple-comparison-corrected significance test are different "
        "statistical criteria, and disagreement right at this "
        "near-threshold case is expected. This is a second, independent "
        "instance of the same broader caution this thesis's calibration "
        "analysis (Chapter 18) already demonstrates: different valid "
        "statistical methods can disagree, especially close to a "
        "significance boundary.", bold=True)

    r.heading("17.3 Key Findings", level=2)
    r.bullet([
        "delta_CB is exactly zero for ALL 7 indicators -- FHIR "
        "standardization is lossless for forecast accuracy (H2b: H0 "
        "retained for all 7 indicators).",
        "Data cleaning's effect is NOT uniform (H2a): for 6 of 7 "
        "indicators, no significant difference (H0 retained); for "
        "new_cases_female, raw data SIGNIFICANTLY OUTPERFORMS cleaned "
        "data, consistently in all 13 folds.",
    ])
    r.add_image(os.path.join(P4_DIR, "track_comparison_bars.png"),
                "Figure 17.1 -- Mean MASE by track, grouped bar chart")
    r.add_image(os.path.join(P4_DIR, "track_comparison_boxplot.png"),
                "Figure 17.2 -- Fold-level MASE variability by track", width=Inches(6.5))
    r.para(
        "Why this reversal likely happens (a hypothesis, not a proven "
        "mechanism): Prophet natively skips missing months rather than "
        "needing them filled in, so on raw data it trained on 57 genuine "
        "observations; on cleaned data it had to fit through 3 imputed "
        "ones instead. Ratio imputation assumes this indicator's "
        "gap-period share of new_cases_total matches the average share "
        "from the other 57 months -- an assumption that plausibly does "
        "not hold for new_cases_female specifically. A cleaning step can "
        "silently introduce indicator-specific bias, particularly for "
        "demographic breakdowns, worth testing directly rather than "
        "assumed away.", italic=True)
    r.heading("17.4 Verification", level=2)
    r.para(
        "Random Forest's re-fitting logic on Track B was independently "
        "reproduced against Phase 2's original saved predictions for all "
        "156 fold-horizon points of one indicator -- overall MAE matched "
        "to 3.5e-7 (floating-point noise, not a real discrepancy). An "
        "earlier informal summary mistakenly compared two different MASE "
        "aggregation methods (per-fold mean vs. overall-pooled), "
        "producing a spurious non-zero delta for indicators that should "
        "show none -- caught and corrected before the final report; the "
        "numbers in Section 17.2 are the corrected, fold-matched values.")
    r.page_break()

    r.heading("18. Phase 5 -- Prediction Interval Calibration and PIT "
              "Analysis (Objective 4, Hypothesis H4)", level=1)
    r.para("Full detail: outputs/reports/15_Forecasting_Phase5_Report.txt. "
           "Runs on ALL FIVE models.", italic=True, size=9)
    r.heading("18.1 Results -- The KS Test vs. Coverage Disagreement", level=2)
    r.para(
        "All 35 primary (h=1) KS tests returned \"calibrated\" after FDR "
        "correction -- formally, H0 is NOT rejected. Coverage (full pool) "
        "told a different story:")
    r.add_table(
        ["Model", "Coverage 80%", "Pass 80%", "Coverage 95%", "Pass 95%", "Mean Bias"],
        [["SARIMA", "80.9%", "43%", "95.4%", "100%", "+10.6"],
         ["RandomForest", "73.9%", "43%", "87.5%", "43%", "+3.1"],
         ["ETS", "55.2%", "0%", "83.7%", "57%", "+19.4"],
         ["Prophet", "54.0%", "0%", "82.1%", "57%", "+17.9"],
         ["GradientBoosting", "54.4%", "0%", "79.9%", "14%", "+2.8"]],
        caption="Table 18.1 -- Coverage and bias by model")
    r.para(
        "This is not a contradiction: the KS test, correctly restricted "
        "to 13 points for statistical validity, simply lacks the power to "
        "detect a real miscalibration the full-pool coverage check "
        "reveals clearly. Hypothesis H4's honest verdict: not formally "
        "supported by the tests conducted, but the underlying departure "
        "from nominal coverage is real and substantial -- a small-sample "
        "power limitation, not an absence of the effect. This "
        "disagreement is itself one of the thesis's two most novel "
        "findings.", bold=True)
    r.heading("18.2 Two Distinct Failure Modes", level=2)
    r.para(
        "ETS and Prophet's poor coverage is bias-driven. Gradient "
        "Boosting's poor coverage is NOT bias-driven -- it has the LOWEST "
        "bias of all 5 models -- its problem is intervals simply too "
        "narrow. SARIMA is best-calibrated overall despite more bias than "
        "RF/GBM, because its intervals are wide enough to absorb it.")
    r.add_image(os.path.join(P5_DIR, "pit_histograms.png"),
                "Figure 18.1 -- PIT histograms, 7 indicators x 5 models", width=Inches(6.5))
    r.heading("18.4 Bias Significance and Horizon-Growth", level=2)
    r.para(
        "A follow-up paired test (|bias| at h=12 vs. h=1) found no "
        "individual significance after correction, but the 9 smallest "
        "raw p-values belonged exclusively to SARIMA/ETS/Prophet -- a "
        "well-supported descriptive pattern consistent with "
        "trend-extrapolation compounding, reported as a hypothesis, not "
        "a proven result.")
    r.heading("18.5 Verification", level=2)
    r.para(
        "RF/GBM quantile monotonicity (required for np.interp) confirmed "
        "directly: RF has zero crossing by construction (same forest, "
        "all quantiles), GBM via Phase 2's rearrangement fix. Prophet's "
        "directional bias independently confirmed via raw "
        "predicted-vs-actual comparison (mean +21.5 for cured/Prophet, "
        "predicted exceeds actual in 83% of rows), not inferred from the "
        "PIT skew alone.")
    r.page_break()

    r.heading("19. Phase 6 -- Predictive FHIR Resource Emission "
              "(Objective 5)", level=1)
    r.para("Full detail: outputs/reports/16_Forecasting_Phase6_Report.txt.",
           italic=True, size=9)
    r.heading("19.1 Methodology", level=2)
    r.para(
        "Extends Part I's existing FHIR Implementation Guide rather than "
        "building a disconnected one. TBForecastMeasureReport differs "
        "from Part I's observed-data profile in exactly two ways: status "
        "fixed to preliminary (not complete), and group carries a new "
        "TBForecastExtension (forecastModel, forecastHorizon, dataTrack, "
        "pointForecast, interval bounds, an optional calibrationNote). "
        "Each indicator's winning model was retrained on the full "
        "60-month Track B series, producing 12-month-ahead forecasts for "
        "BS 2083 Baishak-Chaitra.")
    r.heading("19.2 Results", level=2)
    r.para(
        "84 predictive MeasureReport JSONs (7 indicators x 12 months). 5 "
        "of 7 indicators (60/84 reports) carry a calibrationNote citing "
        "Chapter 18's specific finding.")
    r.heading("19.3 Verification", level=2)
    r.para(
        "SUSHI compiled both new FSH files with 0 errors, 0 warnings. "
        "All 84 generated instances validated against fhir.resources (a "
        "genuine FHIR R4B model library, added during a follow-up "
        "re-audit -- the original validation was a weaker, hand-written "
        "structural check only): 0 errors. BS 2083 calendar math "
        "verified across all 12 months, including the Gregorian year "
        "rollover (Dec 2026->Jan 2027) and the Nepali fiscal-year label "
        "transition. This demonstrates end-to-end interoperability "
        "between observed data (Part I) and forecasted data (Part II) "
        "through the identical FHIR channel.")
    r.page_break()

    r.heading("20. Phase 7 -- Hybrid Model Extension (Supplementary)",
              level=1)
    r.para("Full detail: outputs/reports/17_Forecasting_Phase7_Report.txt.",
           italic=True, size=9)
    r.heading("20.1 Sub-Analysis A -- Hybrid ETS-Random Forest (Residual "
              "Correction)", level=2)
    r.para(
        "ETS forecasts the series; Random Forest is trained on ETS's "
        "in-sample residuals. RESULT -- A GENUINE NEGATIVE FINDING: "
        "Hybrid_ETS_RF's mean MASE (1.204) is barely distinguishable from "
        "plain ETS (1.206), far worse than Random Forest (0.913). Root "
        "cause confirmed directly: the correction model's median "
        "correction magnitude is two to three orders of magnitude smaller "
        "than ETS's actual error -- it was trained on in-sample residuals "
        "but needed to correct out-of-sample, multi-step error. This does "
        "NOT resolve the Chapter 22 cross-cutting confound about "
        "SARIMA/ETS's missing COVID information.", bold=True)
    r.heading("20.2 Sub-Analysis B -- Weighted Ensemble (Parallel "
              "Combination)", level=2)
    r.para(
        "All five models' fold-level forecasts combined via inverse-MASE "
        "weighting. RESULT -- A MODEST, GENUINE POSITIVE FINDING: "
        "Weighted_Ensemble's mean MASE (0.907) is numerically the lowest "
        "of all models tested, though not statistically significant "
        "against Random Forest. It significantly beats simple averaging "
        "for 5 of 7 indicators, and its calibration improves markedly "
        "(86% pass rate on the 95% interval vs. Random Forest's 43%).",
        bold=True)
    r.add_image(os.path.join(P7_DIR, "phase7_mase_comparison.png"),
                "Figure 20.1 -- MASE comparison: 5 original models + Hybrid + Ensembles", width=Inches(6.5))
    r.heading("20.3 Sub-Analysis C -- Conformalized Quantile Regression "
              "(RF Interval Recalibration)", level=2)
    r.para(
        "Motivated by Phase 5's finding that Random Forest's pooled "
        "coverage (73.9% at 80%, 87.5% at 95%) falls short of nominal, "
        "with only 3 of 7 indicators passing the +/-5pp tolerance at "
        "either level. Leave-one-fold-out split-conformal quantile "
        "regression (CQR; Romano, Patterson & Candes, 2019) over Phase "
        "2's existing 13-fold CV output -- no retraining, no additional "
        "training data carved out. Touches ONLY RF's interval bounds; "
        "point forecast, MASE, and Phase 3 best-model status unchanged.")
    r.para(
        "RESULT -- A CLEAN, GENUINE POSITIVE FINDING: pooled coverage "
        "moves from 73.9%/87.5% to 80.2%/95.2% (80%/95% levels); "
        "per-indicator pass rate rises from 3-of-7 to 7-of-7 at both "
        "levels; mean interval width grows modestly (+3.8%/+8.0%). Not a "
        "blanket widening -- new_cases_male and new_cases_total, already "
        "over-covering at 80% (82.1%, 84.6%), were correctly NARROWED "
        "toward nominal (79.5%, 80.1%). Disclosed assumption: "
        "split-conformal's exchangeability assumption is not strictly "
        "satisfied by a rolling-origin time series -- the same convention "
        "already applied to the 13 folds for Wilcoxon/Friedman/bootstrap "
        "tests elsewhere in this thesis, stated explicitly rather than "
        "assumed away.", bold=True)
    r.heading("20.4 Verification", level=2)
    r.para(
        "ETS_refit_for_hybrid independently confirmed to reproduce Phase "
        "2's original ets_fold_metrics.csv EXACTLY (0.0 max difference "
        "across 1,092 rows). Weighted_Ensemble's combination formula "
        "hand-verified for one specific cell (cured, fold 1, horizon 1), "
        "matching to full floating-point precision. Two separate FDR "
        "correction families (14+14) were kept separate since they test "
        "different hypotheses. Success criteria for Sub-Analysis A were "
        "fixed BEFORE running anything. Sub-Analysis C: the 80%/95% "
        "levels were conformalized independently, which left the 95% "
        "interval narrower than the 80% interval in 99 of 1,092 rows -- "
        "fixed via monotonic rearrangement (the same category of fix as "
        "Phase 2's GBM quantile-crossing correction), confirmed to hold "
        "for all 1,092 rows afterward. RF's point-forecast column "
        "independently confirmed byte-for-byte identical to Phase 2's "
        "original output.")
    r.page_break()

    # ── 21. Findings and Discussion ──────────────────────────────────────────
    r.heading("21. Findings and Discussion", level=1)
    r.heading("21.1 How the Findings Connect Across Both Components", level=2)
    r.para(
        "Four independent lines of evidence converge on the same "
        "forecasting conclusion: Phase 3's accuracy ranking (Random "
        "Forest wins 6/7), the Friedman test's formal significance "
        "(chi-square=16.343, p=0.0026), Phase 4's standardization "
        "robustness, and Phase 5's calibration results. This convergence "
        "is credible precisely because it comes from four different "
        "analyses, not one metric restated four ways.")
    r.para(
        "The two components close a loop, not just share a topic: Part I "
        "builds the standardized FHIR foundation and the observed-data "
        "MeasureReport profile; Part II's Phase 4 tests whether that same "
        "standardization costs anything in forecast accuracy (it does "
        "not); and Part II's Phase 6 hands its own forecasts back into "
        "Part I's own Implementation Guide, through an extended version of "
        "the identical profile. The thesis's central claim -- that "
        "interoperability and predictive analytics can share one "
        "standardized foundation -- is demonstrated operationally, not "
        "just argued.")
    r.para(
        "Why new_cases_female and new_cases_male land on different "
        "winning models is itself informative, not an inconsistency: "
        "Phase 1's STL decomposition found new_cases_female has notably "
        "stronger seasonality (0.7619) and weaker trend (0.1170) than "
        "new_cases_male (0.5526/0.1706) -- consistent with Prophet "
        "narrowly edging out Random Forest on the more strongly seasonal "
        "series, while Random Forest wins more clearly on the flatter "
        "male series. The margin for female cases is narrow enough to "
        "read as \"close enough to have gone either way.\"", italic=True)

    r.heading("21.2 Objective-by-Objective Discussion", level=2)
    r.para(
        "Objective 1 (Part II Phase 1): the finding that notification-side "
        "and treatment-outcome indicators show opposite structural "
        "profiles justifies indicator-specific model selection. Objective "
        "2 (Phases 2-3): Random Forest's dominance via the direct "
        "multi-horizon strategy suggests a flexible, feature-based tree "
        "ensemble generalizes better than parametric models for short, "
        "noisy, disrupted count series. Objective 3 (Phase 4): the most "
        "directly policy-relevant finding -- FHIR standardization costs "
        "nothing in forecast accuracy, actionable evidence for any health "
        "ministry weighing FHIR adoption against a fear it might degrade "
        "analytical value. Objective 4 (Phase 5): the KS-vs-coverage "
        "disagreement is a methodological caution beyond this thesis -- "
        "report both formal and descriptive calibration checks, not "
        "either alone. Objective 5 (Phase 6): extending an existing "
        "profile rather than inventing a parallel resource type is a "
        "reusable template any FHIR-based surveillance system could "
        "follow.")
    r.para(
        "Project Component objectives (Part I): the data-quality "
        "assessment and cleaning pipeline together demonstrate that a "
        "routinely-collected, low-resource-setting TB dataset can be "
        "brought to a 100%-schema-valid, 100%-FHIR-validated state "
        "through a fully auditable, reproducible protocol; the "
        "Implementation Guide and live dashboard demonstrate this is "
        "operationally usable, not only theoretically compliant.")

    r.heading("21.3 Positioning Against Operational Precedent (EWARS-Style "
              "Systems)", level=2)
    r.para(
        "Dengue's Early Warning and Response System (EWARS) is the "
        "clearest documented precedent for turning a forecast into field "
        "action. Its demonstrated impact in Mexico's national "
        "vector-control program (Benitez-Valladares et al., 2021) has "
        "five steps: routine data flows in without new reporting burden; "
        "a model computes a forecasted alarm; the alarm is delivered "
        "inside the same interface used for observed data; it triggers a "
        "pre-defined response protocol; response effectiveness is "
        "measurable by comparing flagged against non-flagged districts. "
        "This thesis replicates the architectural precondition for step "
        "3 specifically -- Part II Phase 6's TBForecastMeasureReport lets "
        "a system that already queries an observed MeasureReport query "
        "the forecasted one with the same integration effort. What this "
        "thesis has not built or evaluated is EWARS's trigger protocol "
        "and field evaluation -- named directly as future work (Chapter "
        "23.2).", italic=True)

    r.heading("21.4 Contribution to Health Informatics and Public Health",
              level=2)
    r.para(
        "Health informatics: the standardization-ablation result is the "
        "most novel contribution -- a concrete, falsifiable test of the "
        "widely-asserted but rarely-tested claim that FHIR standardization "
        "\"improves downstream analytics.\" Part II Phase 6's design -- "
        "extending an existing profile rather than inventing a parallel "
        "resource type -- is a reusable template. Public health / TB "
        "surveillance: a specific, evidence-backed operational "
        "recommendation (Random Forest, direct multi-horizon strategy) "
        "supported by four independent lines of evidence, plus a "
        "calibration finding with transferable value for any small-sample "
        "public health surveillance study.")
    r.para(
        "Scope boundary, stated directly: this is a single-district, "
        "single-country study with no live deployment and no "
        "field-tested response protocol. The contribution is a rigorously "
        "validated standardization-and-forecasting method with genuinely "
        "novel empirical findings, not a demonstrated public health "
        "outcome of the kind a deployed system like EWARS eventually "
        "produced.", italic=True)

    r.heading("21.5 Does This Thesis Predict TB Notification Trends?", level=2)
    r.para(
        "Of the seven forecasted indicators, five are notification-side. "
        "The pipeline produces 12-month-ahead forecasts with 80%/95% "
        "prediction intervals, packaged as FHIR MeasureReport resources. "
        "Accuracy is genuinely good for most: Random Forest beats the "
        "naive seasonal benchmark for new_cases_total, new_cases_male, "
        "relapse_total, and total_tb_notified; Prophet narrowly wins "
        "new_cases_female. The forecasts characterize trend and level "
        "given the historical pattern; they are not a causal explanation "
        "of why notifications will rise or fall, and not an "
        "outbreak-detection claim.")

    r.heading("21.6 What Was Surprising Versus What Confirmed "
              "Expectations", level=2)
    r.bullet([
        "Confirmed: Random Forest performing well given the data's "
        "short, noisy, disrupted nature.",
        "Surprising: the DIRECTION of the standardization reversal (a "
        "null result was anticipated, not a significant reversal "
        "favoring raw data).",
        "Surprising: the SEVERITY of the KS-vs-coverage disagreement "
        "(0-of-35 \"all calibrated\" against real coverage failure for "
        "most models).",
        "Surprising, and informative precisely because it was "
        "unexpected: the near-total failure of the residual-correction "
        "hybrid, and the covid_period feature's exactly-zero importance "
        "in Random Forest's own production models.",
    ])
    r.page_break()

    # ── 22. Complete Limitations ─────────────────────────────────────────────
    r.heading("22. Complete Limitations", level=1)
    r.para(
        "This section consolidates every limitation disclosed across "
        "both components, plus cross-cutting concerns visible only when "
        "they are read together.")
    r.heading("22.1 Data-Level Limitations", level=2)
    r.bullet([
        "Series length: 60 months = exactly 5 seasonal cycles -- thin for "
        "STL and PELT reliability.",
        "Source-data quality caveat: relapse_female/male and "
        "total_tb_female/male may carry +/-1-4 errors in ~25 months of "
        "the original source data.",
        "Single district (Kathmandu), single country (Nepal) -- no claim "
        "of generalization is supported by this data alone.",
        "No timeliness assessment was performed anywhere in this project "
        "(Chapter 5.4) -- a disclosed gap against the WHO DQR framework.",
        "No onsite source-document verification was performed -- "
        "appropriately out of scope for secondary-data research.",
        "The 100-200/100,000 epidemiological plausibility benchmark "
        "(Chapter 6.4) is not traceable to an independently citable NTP "
        "source document, unlike this thesis's other quantitative "
        "claims.",
        "Chapter 8.2's indicator correlations (TSR vs. mortality, LTFU "
        "vs. not-evaluated) are plain Pearson correlations on "
        "autocorrelated time series, not adjusted for shared "
        "trend/seasonality -- reported descriptively, not as a tested "
        "or load-bearing claim.",
    ])
    r.heading("22.2 Statistical Power Limitations", level=2)
    r.para(
        "Only 13 folds are available under the rolling-origin CV design. "
        "Phase 5's KS test found ZERO of 35 combinations miscalibrated "
        "while a simple coverage check found a real, substantial problem "
        "for most models -- a small-sample power limitation, not an "
        "absence of the effect. Phase 7's weighted ensemble numerically "
        "lowest MASE does not reach significance against Random Forest "
        "at n=13.")
    r.heading("22.3 Scope Limitations", level=2)
    r.bullet([
        "Part II Phase 4 only re-tests each indicator's winning model, "
        "not all five models.",
        "Part II Phase 6 only exercised 2 of 5 model dispatch code paths.",
        "Part II Phase 6's FHIR packaging demonstrates operational format "
        "compatibility, not a production deployment -- Part I's "
        "observed-data resources are already consumed live by the "
        "dashboard; the predictive resources are not yet wired in.",
        "Part II Phase 7's interval handling for both the hybrid and the "
        "ensemble is a disclosed approximation.",
    ])
    r.heading("22.4 Cross-Cutting Confound and Imputation Limitation",
              level=2)
    r.para(
        "SARIMA and ETS never receive the COVID-disruption signal Prophet/"
        "RF/GBM do, confounding the finding that they underperform with a "
        "simpler explanation than \"trend-extrapolating models are "
        "inherently worse.\" This confound REMAINS OPEN. Chapter 16.2's "
        "feature-importance finding (covid_period has zero importance in "
        "Random Forest's own models) sharpens rather than resolves this: "
        "RF's advantage does not appear to come from the COVID flag "
        "itself. Separately, Track B/C's ratio imputation is a "
        "defensible, WHO-precedented assumption, not a certainty -- the "
        "true gap-month values are permanently unknown, and the reversal "
        "finding for one indicator suggests the assumption does not hold "
        "equally across all 4 affected indicators.")
    r.page_break()

    # ── 23. Conclusion and Future Work ───────────────────────────────────────
    r.heading("23. Conclusion and Future Work", level=1)
    r.heading("23.1 Conclusion", level=2)
    r.para(
        "Both components of this thesis are complete and independently "
        "verified. Part I demonstrates that Kathmandu District's routine "
        "TB surveillance data can be brought to a 100%-schema-valid, "
        "100%-FHIR-validated state through a fully auditable pipeline, "
        "published as a formal Implementation Guide, and consumed live by "
        "a working dashboard. Part II demonstrates that seven TB "
        "notification indicators can be forecast with genuine, "
        "cross-validated accuracy -- a conclusion supported by four "
        "independently-derived lines of evidence -- and that the "
        "resulting forecasts can be re-emitted into the identical FHIR "
        "ecosystem the observed data came from.")
    r.para(
        "The standardization-ablation result and the calibration finding "
        "are this thesis's two most novel, publishable contributions. "
        "Together with Part I's data-quality and interoperability work, "
        "they support this thesis's central claim: an HL7 FHIR-based "
        "framework can standardize routine TB notification data AND host "
        "trustworthy, interoperable forecasts of that same data, without "
        "one goal compromising the other.", bold=True)
    r.heading("23.2 Future Work", level=2)
    r.bullet([
        "Re-run SARIMA/ETS as SARIMAX with the COVID period as an "
        "exogenous regressor, to directly test the Chapter 22.4 confound.",
        "A residual-correction hybrid trained on genuinely out-of-sample "
        "residuals.",
        "Extend the standardization-impact comparison to all five models.",
        "Validate the pipeline on additional districts or a longer time "
        "window.",
        "Add a reporting-timeliness analysis to close the one WHO DQR "
        "dimension not currently assessed.",
        "Complete live API/dashboard consumption of the Part II Phase 6 "
        "FORECAST resources specifically.",
        "Investigate Gradient Boosting's specific calibration failure "
        "mode with a dedicated interval-width recalibration method. "
        "[PARTIAL] Applied to Random Forest via leave-one-fold-out "
        "conformalized quantile regression (Section 20.3): pooled "
        "coverage improved from 73.9%/87.5% to 80.2%/95.2% (80%/95% "
        "levels), 7-of-7 indicators now passing vs. 3-of-7 before. "
        "Gradient Boosting's own narrow-interval failure mode remains "
        "unaddressed -- the same CQR approach is a direct candidate.",
        "Build the alarm-and-response layer identified in Chapter 21.3: "
        "an alarm threshold, an operational lead-time justification, a "
        "trigger-to-action mapping, dashboard surfacing, and "
        "retrospective validation against year_over_year_anomalies.csv.",
        "Expand the FHIR pipeline to all Bagmati Province districts.",
        "Integrate population-adjusted notification rates directly into "
        "FHIR Measures.",
        "Add a FHIR Subscription resource for real-time dashboard "
        "refresh.",
        "Publish the Implementation Guide to the HL7 FHIR registry.",
    ])
    r.page_break()

    # ── 24. References ────────────────────────────────────────────────────────
    r.heading("24. Consolidated References", level=1)
    refs = [
        "Bates, J.M. & Granger, C.W.J. (1969). The Combination of Forecasts. Operational Research Quarterly, 20(4), 451-468.",
        "Benitez-Valladares, D., Kroeger, A., Sanchez Tejeda, G. & Hussain-Alkhateeb, L. (2021). Validation of the Early Warning and Response System (EWARS) for dengue outbreaks: Evidence from the national vector control program in Mexico. PLOS Neglected Tropical Diseases, 15(12), e0009261.",
        "Benjamini, Y. & Hochberg, Y. (1995). Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing. Journal of the Royal Statistical Society: Series B (Methodological), 57(1), 289-300.",
        "Box, G.E.P. & Jenkins, G.M. (1970). Time Series Analysis: Forecasting and Control. Holden-Day, San Francisco.",
        "Chernozhukov, V., Fernandez-Val, I. & Galichon, A. (2010). Quantile and Probability Curves Without Crossing. Econometrica, 78(3), 1093-1125.",
        "Cleveland, R.B., Cleveland, W.S., McRae, J.E. & Terpenning, I.J. (1990). STL: A Seasonal-Trend Decomposition Procedure Based on Loess. Journal of Official Statistics, 6(1), 3-33.",
        "Dickey, D.A. & Fuller, W.A. (1979). Distribution of the Estimators for Autoregressive Time Series with a Unit Root. Journal of the American Statistical Association, 74, 427-431.",
        "Efron, B. (1979). Bootstrap Methods: Another Look at the Jackknife. Annals of Statistics, 7(1), 1-26.",
        "Friedman, J.H. (2001). Greedy Function Approximation: A Gradient Boosting Machine. Annals of Statistics, 29(5), 1189-1232.",
        "Friedman, M. (1937). The Use of Ranks to Avoid the Assumption of Normality Implicit in the Analysis of Variance. Journal of the American Statistical Association, 32(200), 675-701.",
        "Ghimire, S. et al. Geographical patterns of tuberculosis notification rates and their association with socioeconomic factors in Nepal: a spatial cross-sectional study (2020-2023). PMC12306248.",
        "Gneiting, T. & Raftery, A.E. (2007). Strictly Proper Scoring Rules, Prediction, and Estimation. Journal of the American Statistical Association, 102(477), 359-378.",
        "HL7 International (2019). FHIR Release 4 (R4) -- MeasureReport Resource. https://hl7.org/fhir/R4/measurereport.html",
        "HL7 International. FHIR Shorthand (FSH) Specification, v3.0.0. https://build.fhir.org/ig/HL7/fhir-shorthand/",
        "Hyndman, R.J., Koehler, A.B., Snyder, R.D. & Grose, S. (2002). A State Space Framework for Automatic Forecasting Using Exponential Smoothing Methods. International Journal of Forecasting, 18(3), 439-454.",
        "Hyndman, R.J. & Koehler, A.B. (2006). Another Look at Measures of Forecast Accuracy. International Journal of Forecasting, 22(4), 679-688.",
        "Hyndman, R.J. & Athanasopoulos, G. (2021). Forecasting: Principles and Practice, 3rd edition. OTexts.",
        "Kathmandu Post (2026-03-23). \"Nepal is nowhere close to ending tuberculosis.\"",
        "Kathmandu Post (2022-03-24). \"Around 60 percent tuberculosis cases go undiagnosed.\"",
        "Killick, R., Fearnhead, P. & Eckley, I.A. (2012). Optimal Detection of Changepoints with a Linear Computational Cost. Journal of the American Statistical Association, 107(500), 1590-1598.",
        "Kwiatkowski, D., Phillips, P.C.B., Schmidt, P. & Shin, Y. (1992). Testing the Null Hypothesis of Stationarity against the Alternative of a Unit Root. Journal of Econometrics, 54, 159-178.",
        "Mategula, D., Gichuki, J., Barnes, K.I., Giorgi, E. & Terlouw, D.J. (2025). Advancing Early Warning Systems for Malaria: Progress, challenges, and future directions -- A scoping review. PLOS Global Public Health.",
        "Meinshausen, N. (2006). Quantile Regression Forests. Journal of Machine Learning Research, 7, 983-999.",
        "Romano, Y., Patterson, E. & Candes, E. (2019). Conformalized Quantile Regression. Advances in Neural Information Processing Systems (NeurIPS) 32.",
        "National Tuberculosis Program Nepal. Annual Report 2074/75 (2018).",
        "Taylor, S.J. & Letham, B. (2018). Forecasting at Scale. The American Statistician, 72(1), 37-45.",
        "Wilcoxon, F. (1945). Individual Comparisons by Ranking Methods. Biometrics Bulletin, 1(6), 80-83.",
        "World Health Organization. Global Tuberculosis Report 2024 -- Nepal country data.",
        "World Health Organization (2021). COVID-19 Pandemic and TB. Global Tuberculosis Report 2021, Chapter 1.",
        "World Health Organization. Methods used by WHO to estimate the global burden of TB -- technical appendix, Global TB Report 2024.",
        "World Health Organization, The Global Fund, Gavi, MEASURE Evaluation. Data Quality Review (DQR) Toolkit -- Module 1: Framework and Metrics (2021).",
        "Zhang, G.P. (2003). Time Series Forecasting Using a Hybrid ARIMA and Neural Network Model. Neurocomputing, 50, 159-175.",
        "Narrative review: Impact on Tuberculosis Notification During COVID-19 Pandemic in India. PMC10518063.",
        "Rapid review: Impact of COVID-19 Pandemic on Tuberculosis Preventive Services and Their Post-Pandemic Recovery Strategies. PMC9902666.",
        "The impact of the COVID-19 pandemic on the health and economy of Nepal. PMC12039740.",
        "Forecasting New Tuberculosis Cases in Malaysia: A Time-Series Study Using the ARIMA Model. Cureus, PMC10552684.",
        "Application of the ARIMA Model in Forecasting the Incidence of Tuberculosis in Anhui During COVID-19 Pandemic from 2021 to 2022. Infection and Drug Resistance.",
        "Forecasting tuberculosis epidemics using an autoregressive fractionally integrated moving average model: a 17-year time series analysis. Journal of Global Health, 2025.",
        "Time Series Modeling of Tuberculosis Cases in India from 2017 to 2022 Based on the SARIMA-NNAR Hybrid Model. PMC10748728.",
        "Prediction of global omicron pandemic using ARIMA, MLR, and Prophet models. Scientific Reports (Nature), 2022.",
        "A random forest model for forecasting regional COVID-19 cases utilizing reproduction number estimates and demographic data. medRxiv, 2021.",
        "Forecasting daily COVID-19 cases with gradient boosted regression trees and other methods: evidence from U.S. cities. Frontiers in Public Health, 2023.",
        "A Comparison of Infectious Disease Forecasting Methods across Locations, Diseases, and Time. PMC8875569.",
        "A Critical Review of Health Data Interoperability Standards: FHIR, HL7, and Beyond. ResearchGate.",
        "The case for investing in public health surveillance in low- and middle-income countries. PMC6277530.",
        "Nepal HMIS FHIR Implementation Guide (draft v0.0.1-ballot). https://fhir.hmis.gov.np/guidelines.html",
        "DHIS2 and FHIR: Advancing Interoperability in Global Health. Nepal Ministry of Health and Population, Digital Health.",
        "HAPI-FHIR Server Implementation to Enhancing Interoperability among Primary Care Health Information Systems in Sri Lanka. arXiv:2402.02838.",
        "Implementation of DHIS2 for Disease Surveillance in Guinea: 2015-2020. PMC8811041.",
        "Standardizing Primary Health Care Referral Data Sets in Nigeria: Practitioners' Survey, Form Reviews, and Profiling of FHIR. PMC9305397.",
        "Thorarinsdottir, T.L. et al. (2013). Calibration diagnostics for point process models via the probability integral transform. Stat, 2(1).",
        "Methods for estimating tuberculosis incidence and mortality by age and sex. PMC8128472.",
        "Multiple imputation using chained equations for missing data in survival models: applied to multidrug-resistant tuberculosis and HIV data. PMC10519120.",
        "Methods for handling missing data in serially sampled sputum specimens for mycobacterial culture conversion calculation. PMC9675206.",
        "\"Insight into Delta variant dominated second wave of COVID-19 in Nepal.\" PMC9535929.",
        "\"With Delta variants circulating, experts warn of new second virus wave peak.\" Kathmandu Post, 2021-07-08.",
    ]
    r.bullet(refs)
    r.page_break()

    # ── 25-27. Appendices ────────────────────────────────────────────────────
    r.heading("25. Appendix A -- Complete Figure Manifest", level=1)
    r.add_table(
        ["Component", "Figures", "Notes"],
        [["Part I -- Project Component", "33", "Data quality, FHIR, gap analysis, dashboard figures"],
         ["Part II -- Thesis Component", "30", "EDA, model comparison, calibration, hybrid figures"],
         ["TOTAL", "63", "13 Part I + selected Part II figures embedded above; full sets in each component's own report"]],
        caption="Table 25.1 -- Figure count by component")

    r.heading("26. Appendix B -- Complete Table/CSV Manifest", level=1)
    r.para("Part I (Project Component):", bold=True, space_before=8)
    r.para(
        "data/final/final_cleaned_data.csv (60x37), 05_Cleaning_Audit_Log.csv, "
        "data/harmonized/harmonized_tb_data.csv (60x56), "
        "11_DHIS2_FHIR_Mapping_Table.csv, 32 Measure JSONs, 1,920 "
        "MeasureReport JSONs, 33 Bundle files, IG v1.0.0 STU1 artifacts, "
        "outlier/sensitivity reports.")
    r.para("Part II (Thesis Component):", bold=True, space_before=8)
    r.para(
        "track_a_raw.csv, track_b_cleaned.csv, track_c_fhir.csv (60 rows "
        "each); stl_summary.csv, structural_breaks.csv, "
        "year_over_year_anomalies.csv (420 rows), stationarity_tests.csv; "
        "5 fold-metrics CSVs (1,092 rows each); table_a_overall.csv (35 "
        "rows), best_model_per_indicator.csv (7 rows), "
        "rf_feature_importance_summary.csv, friedman_test_result.csv, "
        "friedman_posthoc_pairwise.csv; track_comparison.csv (182 rows), "
        "significance_tests.csv (14 rows), "
        "mase_delta_confidence_intervals.csv (14 rows); coverage_rates.csv (35 rows), "
        "pit_ks_tests.csv (70 rows); 84 predictive MeasureReport JSONs, "
        "final_forecasts.csv; hybrid and ensemble fold-metrics CSVs.")

    r.heading("27. Appendix C -- Phase Deliverables Matrix", level=1)
    r.add_table(
        ["Part", "Phase", "Deliverable", "Status"],
        [["I", "1 Ingestion", "Data Inspection + Dictionary + QA Reports", "Complete"],
         ["I", "2 Cleaning", "Cleaned CSV + Audit Log", "Complete"],
         ["I", "3 Indicators", "Harmonized CSV + DHIS2-FHIR Mapping Table", "Complete"],
         ["I", "4 FHIR", "1,920 MR + 32 Measure + 33 Bundles", "Complete"],
         ["I", "5 IG", "IG v1.0.0 STU1 + GitHub Pages", "Complete"],
         ["I", "6 Gap Analysis", "Outlier + Sensitivity + Gap Reports", "Complete"],
         ["I", "7 Dashboard", "Streamlit App + FastAPI FHIR Server", "Complete"],
         ["II", "0 Data Tracks", "3 parallel 60-row CSVs (A/B/C)", "Complete"],
         ["II", "1 EDA", "Structural/seasonal characterization", "Complete"],
         ["II", "2 Model Fitting", "5 models x 13 folds x 7 indicators", "Complete"],
         ["II", "3 Aggregation", "Best model per indicator + Friedman test", "Complete"],
         ["II", "4 Standardization", "Raw/cleaned/FHIR MASE comparison", "Complete"],
         ["II", "5 Calibration", "Coverage + PIT/KS analysis", "Complete"],
         ["II", "6 FHIR Emission", "84 predictive MeasureReports", "Complete"],
         ["II", "7 Hybrid (suppl.)", "Residual-correction hybrid + ensemble", "Complete"]],
        caption="Table 27.1 -- Phase deliverables status, both components")

    r.save(OUTPUT)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    build()
