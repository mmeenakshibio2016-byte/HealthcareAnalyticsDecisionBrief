# Healthcare Analytics Decision Brief

## Executive decision

**Should this small synthetic sample trigger medication-specific follow-up, or should the pilot use universal medication reconciliation for readmitted cases?**

**Recommendation:** Pilot universal medication reconciliation for every readmission rather than targeting a particular medicine. The sample contains 3 readmissions among 10 records, each with a different listed medicine; the separate safety pack contains 4 fictional reports, including 2 admission-related reports. These sources have no shared patient or product identifiers and cannot be joined. They do not establish medication risk or causation.

## One-link submission

- [Executive PDF](executive-brief.pdf)
- [Supporting dashboard](dashboard.html)
- [Three-minute presentation](presentation.html)
- [Reproducible PDF generator](tools/generate_brief.py)
- [Synthetic patient sample](data/patient_sample.csv)
- [Fictional safety case sample](data/pv_cases.csv)

## Regenerate the PDF

Install the Python dependency with `python -m pip install -r requirements.txt`, then run `python tools/generate_brief.py` from the repository root.

## Evidence and success measures

- Patient sample: 10 records; 3 marked readmitted (30%). Each of those three records lists a different medicine (n=1 per medicine).
- Safety cases: 4 fictional case reports; hospitalization is explicitly reported for one, and an emergency admission is reported for another (inpatient status needs confirmation).
- Proposed 4-week pilot: review at least 90% of eligible readmissions within 2 business days; capture at least 95% of the required medication-reconciliation fields (medicine, timing, concomitant products, outcome, and follow-up status). Establish the actual baseline before judging performance. These are operational targets, not clinical advice.

## Important limitations

This is a training-only analysis of a tiny synthetic patient file and a separate fictional pharmacovigilance case set. They are not linkable; no medication-level risk, causal effect, or population rate can be inferred. No pharmacy-sales dataset was provided, so dispensing, adherence, volume, and cost are out of scope. See the PDF and dashboard for privacy, bias, quality, and interpretation notes.

## Sources

- [Healthcare patient records](https://edvyro.in/datasets/healthcare_patients_sample.csv) (also copied to `data/patient_sample.csv` for reproducibility).
- [Healthcare / Pharmacy Analytics governance pack and fictional safety cases](https://edvyro.in/datasets/source-materials/task-source-library#healthcare) (case content under “Pharmacovigilance”; source case set is reproduced in `data/pv_cases.csv`).

Everything in this project is synthetic and for training only. It is not medical advice, clinical guidance, or real-world safety reporting.
