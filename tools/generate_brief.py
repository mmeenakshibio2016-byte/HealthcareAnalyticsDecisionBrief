import csv
from collections import Counter
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parents[1]
PATIENT_PATH = ROOT / "data" / "patient_sample.csv"
CASE_PATH = ROOT / "data" / "pv_cases.csv"
OUTPUT_PATH = ROOT / "executive-brief.pdf"
NAVY = colors.HexColor("#12364a")
TEAL = colors.HexColor("#007f78")
INK = colors.HexColor("#142d3c")
MUTED = colors.HexColor("#526773")
PALE = colors.HexColor("#eaf5f3")
AMBER = colors.HexColor("#fff2d6")


def load_rows(path):
    with path.open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def summarize():
    patients = load_rows(PATIENT_PATH)
    cases = load_rows(CASE_PATH)
    required_patient_fields = {
        "PatientID", "Age", "Gender", "Diagnosis", "PrimaryMedication",
        "DosageMg", "TreatmentDurationDays", "Readmitted", "BloodPressure",
        "CholesterolLevel",
    }
    if not patients or not required_patient_fields.issubset(patients[0]):
        raise ValueError("Patient CSV is empty or missing required columns.")
    if len({row["PatientID"] for row in patients}) != len(patients):
        raise ValueError("Patient CSV contains duplicate IDs.")
    if any(not all(row.values()) for row in patients):
        raise ValueError("Patient CSV contains missing values.")
    if len(cases) != 4 or any(not row["CaseID"] for row in cases):
        raise ValueError("Expected four complete fictional safety case rows.")

    readmitted = [row for row in patients if row["Readmitted"].strip().lower() == "yes"]
    meds = Counter(row["PrimaryMedication"] for row in patients)
    readmitted_by_med = Counter(row["PrimaryMedication"] for row in readmitted)
    admission_mentions = [
        row for row in cases
        if "hospitalisation required" in row["OutcomeOrAdmission"].lower()
        or "hospitalization required" in row["OutcomeOrAdmission"].lower()
        or "emergency admission" in row["OutcomeOrAdmission"].lower()
    ]
    return {
        "patients": patients,
        "cases": cases,
        "readmitted": readmitted,
        "meds": meds,
        "readmitted_by_med": readmitted_by_med,
        "admission_mentions": admission_mentions,
    }


def wrap_text(pdf, text, x, y, width, font="Helvetica", size=10, leading=14, color=INK):
    style = ParagraphStyle(
        "brief", fontName=font, fontSize=size, leading=leading,
        textColor=color, alignment=TA_LEFT, spaceAfter=0,
    )
    paragraph = Paragraph(text, style)
    _, height = paragraph.wrap(width, 10 * inch)
    paragraph.drawOn(pdf, x, y - height)
    return y - height


def section_title(pdf, title, x, y):
    pdf.setFillColor(TEAL)
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(x, y, title)
    return y - 18


def metric_box(pdf, x, y, width, number, label):
    pdf.setFillColor(PALE)
    pdf.roundRect(x, y - 58, width, 58, 8, fill=1, stroke=0)
    pdf.setFillColor(TEAL)
    pdf.setFont("Helvetica-Bold", 21)
    pdf.drawString(x + 12, y - 27, number)
    wrap_text(pdf, label, x + 12, y - 34, width - 24, size=8.5, leading=10, color=MUTED)


def draw_header(pdf, page, subtitle):
    width, height = letter
    pdf.setFillColor(NAVY)
    pdf.rect(0, height - 90, width, 90, fill=1, stroke=0)
    pdf.setFillColor(colors.white)
    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(48, height - 48, "Healthcare Analytics Decision Brief")
    pdf.setFont("Helvetica", 9.5)
    pdf.drawString(48, height - 68, subtitle)
    pdf.setFillColor(MUTED)
    pdf.setFont("Helvetica", 8)
    pdf.drawString(48, 28, "Synthetic training data only • Not medical advice or real-world safety reporting")
    pdf.drawRightString(width - 48, 28, f"{page} / 2")


def generate():
    summary = summarize()
    pdf = canvas.Canvas(str(OUTPUT_PATH), pagesize=letter)
    width, height = letter
    left = 48
    content_width = width - 96

    draw_header(pdf, 1, "Leadership summary | Descriptive evidence with explicit limits")
    y = height - 118
    y = section_title(pdf, "Operational question", left, y)
    y = wrap_text(
        pdf,
        "<b>Should follow-up target a specific medicine, or should the pilot use universal "
        "medication reconciliation for readmitted cases?</b>",
        left, y, content_width, size=11, leading=15,
    ) - 14

    gap = 10
    box_width = (content_width - 3 * gap) / 4
    metric_box(pdf, left, y, box_width, str(len(summary["patients"])), "patient records")
    metric_box(pdf, left + box_width + gap, y, box_width,
               f'{len(summary["readmitted"])} / {len(summary["patients"])}',
               "marked readmitted (30%)")
    metric_box(pdf, left + 2 * (box_width + gap), y, box_width,
               str(len(summary["cases"])), "separate safety cases")
    metric_box(pdf, left + 3 * (box_width + gap), y, box_width,
               f'{len(summary["admission_mentions"])} / {len(summary["cases"])}',
               "reports mention hospital/emergency admission")
    y -= 78

    y = section_title(pdf, "Recommendation", left, y)
    y = wrap_text(
        pdf,
        "<b>Pilot universal medication reconciliation for every eligible readmission; do not "
        "target a medicine from this sample.</b> The 3 readmission records each list a different "
        "medicine (n=1 each). The separate safety cases provide a reason to measure review and "
        "data capture, not evidence that any listed patient medicine caused an event.",
        left, y, content_width, size=10, leading=14,
    ) - 12

    y = section_title(pdf, "Proposed success measures · 4-week pilot", left, y)
    y = wrap_text(
        pdf,
        "1. Review at least <b>90% of eligible readmissions within 2 business days</b>.<br/>"
        "2. Capture at least <b>95% of required fields</b>: medicine, timing, concomitant products, "
        "outcome/admission status, and follow-up status.<br/>"
        "3. Establish a baseline for unresolved medication discrepancies, then track their count "
        "and time to resolution. Targets are proposed operational measures and require local approval.",
        left, y, content_width, size=9.5, leading=13,
    ) - 12

    y = section_title(pdf, "Two-source evidence", left, y)
    evidence = [
        ("Patient sample", "10 records; 3 marked readmitted. All three readmission records list different medicines. "
         "All patient IDs are unique and all 10 fields are populated."),
        ("Safety case set", "4 fictional reports. Hospitalization is explicit in PV-202; PV-204 reports emergency "
         "admission, but inpatient status needs confirmation. Two events are not listed in the fictional expectedness reference."),
    ]
    for label, text in evidence:
        y = wrap_text(pdf, f"<b>{label}:</b> {text}", left, y, content_width, size=9.2, leading=12.4) - 7

    pdf.showPage()
    draw_header(pdf, 2, "Evidence notes | Data governance, quality, and interpretation")
    y = height - 118
    y = section_title(pdf, "Why the sources remain separate", left, y)
    y = wrap_text(
        pdf,
        "The patient CSV and safety-case set have no shared patient or product identifiers. They are "
        "not joined and their counts are not pooled. The patient medications do not provide a matching "
        "key to the fictional Velunex safety reference. This is a workflow comparison across two "
        "evidence sources, not an individual-level association.",
        left, y, content_width, size=10, leading=14,
    ) - 14

    y = section_title(pdf, "Privacy, bias, quality & interpretation limits", left, y)
    limitations = [
        "<b>Privacy:</b> Only supplied synthetic training records are used. No real patient data were added and no re-identification was attempted. The PDF reports aggregate counts.",
        "<b>Scope:</b> The patient file has 10 rows and no readmission timeframe, comparator cohort, dispensing/fill history, adherence, or validated clinical context.",
        "<b>Missing source:</b> No pharmacy-sales dataset was supplied. Sales volume, dispensing, cost, and utilization analyses cannot be made.",
        "<b>Safety cases:</b> Four selected reports are not a complete registry or population denominator. PV-204's admission details and other clinical context are incomplete.",
        "<b>Bias and uncertainty:</b> Very small, selected samples and possible recording bias make subgroup comparisons unstable. No rates, predictions, causal claims, or medicine-effect conclusions are supported.",
        "<b>Interpretation:</b> Expectedness only means alignment with the exercise's fictional reference. It does not mean common, harmless, or caused by the product. Severity and seriousness are distinct.",
        "<b>Clinical fields:</b> Diagnoses, doses, blood pressure, and cholesterol are not clinically interpreted here; units, timing, and reference context are incomplete.",
    ]
    for item in limitations:
        y = wrap_text(pdf, f"• {item}", left + 2, y, content_width - 2, size=9.2, leading=12.4) - 5

    y -= 5
    y = section_title(pdf, "Next action and follow-up", left, y)
    y = wrap_text(
        pdf,
        "Run the four-week universal-reconciliation workflow on consecutive eligible readmissions, "
        "record the eligible-case denominator, and compare timeliness, field completeness, unresolved "
        "discrepancies, and resolution time with a baseline. Review results with local operational and "
        "privacy owners before scaling.",
        left, y, content_width, size=9.5, leading=13,
    ) - 14

    y = section_title(pdf, "Sources", left, y)
    wrap_text(
        pdf,
        'Synthetic patient sample: edvyro.in/datasets/healthcare_patients_sample.csv<br/>'
        'Healthcare governance pack and fictional PV cases: '
        'edvyro.in/datasets/source-materials/task-source-library#healthcare<br/>'
        'Reproducible files: data/patient_sample.csv and data/pv_cases.csv; '
        'generator: tools/generate_brief.py.',
        left, y, content_width, size=8.5, leading=11, color=MUTED,
    )
    pdf.save()


if __name__ == "__main__":
    generate()
