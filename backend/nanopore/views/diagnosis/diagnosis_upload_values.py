from utils import access
from utils.access_mixins import FeatureAccessMixin
import csv
import io
from django.contrib import messages
from django.shortcuts import render, redirect
from django.views import View
from django.utils.dateparse import parse_date
from django.core.exceptions import ValidationError

from nanopore.forms.diagnosis.diagnosis_upload_form import DiagnosisUploadForm
from nanopore.models.diagnosis import Diagnosis
from nanopore.models.screening import Screening
from options.models import (
    YesNo,
    TBDiagnosisMade,
    DiagnosisBacteriological,
    DiagnosedClinically,
    TBTreatmentStarted,
    RegimenPrescribed,
    TBTreatmentOutcome,
)


# --- helpers ---

def safe_int(val, required=False, field_name=None):
    """Convert to int if possible, else raise error if required."""
    if val in [None, "", "None", "nan", "NaN"]:
        if required:
            raise ValidationError(f"Missing required value for {field_name}")
        return None
    try:
        return int(float(val))
    except (ValueError, TypeError):
        raise ValidationError(f"Invalid integer value for {field_name}: {val}")


def safe_decimal(val, required=False, field_name=None):
    """Convert to float if possible, else raise error if required."""
    if val in [None, "", "None", "nan", "NaN"]:
        if required:
            raise ValidationError(f"Missing required value for {field_name}")
        return None
    try:
        return float(val)
    except (ValueError, TypeError):
        raise ValidationError(f"Invalid decimal value for {field_name}: {val}")


def parse_date_field(val, required=False, field_name=None):
    """Safely parse date string into YYYY-MM-DD, raise error if required."""
    if val in [None, "", "None", "nan", "NaN"]:
        if required:
            raise ValidationError(f"Missing required date for {field_name}")
        return None
    parsed = parse_date(str(val))
    if not parsed and required:
        raise ValidationError(f"Invalid date format for {field_name}: {val}")
    return parsed


def get_foreign(obj_class, val, required=False, field_name=None):
    """
    Safely get foreign key object by its `value` field only (not pk).
    Always shows the field name in errors.
    """
    if val in [None, "", "None", "nan", "NaN"]:
        if required:
            raise ValidationError(f"Missing required value for {field_name}")
        return None

    # normalize "2.0" → "2"
    val_str = str(val).strip()
    if val_str.replace(".", "", 1).isdigit():
        if "." in val_str:
            val_str = str(int(float(val_str)))  # convert 2.0 -> 2

    try:
        obj = obj_class.objects.filter(value=val_str).first()
    except Exception as e:
        raise ValidationError(f"Error while looking up {field_name}={val_str}: {str(e)}")

    if required and not obj:
        raise ValidationError(f"Invalid value for {field_name}: {val_str}")

    return obj




def split_m2m(obj_class, val, required=False, field_name=None):
    """
    Split comma-separated values and fetch objects by their `value` field.
    Normalizes numbers like '2.0' → '2'.
    Always includes field_name in error messages.
    """
    if not val or str(val).lower() in ["none", "nan", ""]:
        if required:
            raise ValidationError(f"Missing required M2M values for {field_name}")
        return []

    result = []
    for raw in str(val).split(","):
        v = raw.strip()
        if not v:
            continue

        # normalize "2.0" → "2"
        if v.replace(".", "", 1).isdigit():
            if "." in v:
                v = str(int(float(v)))

        try:
            obj = obj_class.objects.filter(value=v).first()
        except Exception as e:
            raise ValidationError(f"Error while looking up {field_name}={v}: {str(e)}")

        if not obj:
            raise ValidationError(f"Invalid value for {field_name}: {v}")

        result.append(obj)

    return result


def to_bool(val):
    """Convert 1 / 1.0 / '1' / 'on' → True, else False."""
    if val is None:
        return False

    if isinstance(val, str) and val.strip().lower() == "on":
        return True

    try:
        return int(float(str(val).strip())) == 1
    except (ValueError, TypeError):
        return False

class DiagnosisCsvUploadView(FeatureAccessMixin, View):
    access_feature = access.BULK_UPLOAD
    template_name = "nanopore/diagnosis/diagnosis_upload_values.html"

    def get(self, request, *args, **kwargs):
        form = DiagnosisUploadForm()
        return render(request, self.template_name, {"form": form})

    def post(self, request, *args, **kwargs):
        form = DiagnosisUploadForm(request.POST, request.FILES)
        if not form.is_valid():
            return render(request, self.template_name, {"form": form})

        file = form.cleaned_data["file"]
        if not file.name.endswith(".csv"):
            messages.error(request, "Please upload a CSV file.")
            return render(request, self.template_name, {"form": form})

        data_set = file.read().decode("utf-8")
        io_string = io.StringIO(data_set)
        reader = csv.DictReader(io_string)

        count_created = 0
        count_updated = 0
        row_errors = []

        for idx, row in enumerate(reader, start=2):
            pid = row.get("PID") or row.get("pid")
            if not pid:
                row_errors.append(f"Row {idx}: Missing PID")
                continue

            try:
                # --- Link to existing Screening ---
                screening = Screening.objects.filter(pid=pid).first()
                if not screening:
                    raise ValueError(f"No Screening found with PID={pid}")

                # --- Foreign Keys ---
                tb_diagnosis = get_foreign(YesNo, row.get("TbDiagnosis"))
                tb_diagnosis_date = parse_date_field(row.get("TbDiagnosisDate"))
                tb_diagnosis_made = get_foreign(TBDiagnosisMade, row.get("TbDiagnosisMade"))
                diagnosis_made_other = row.get("DiagnosisMadeOther") or None
                bacteriological_diagnosis = get_foreign(DiagnosisBacteriological, row.get("BacteriologicalDiagnosis"))
                tb_clinically_other = row.get("TbClinicallyOther") or None
                clinician_received_date = parse_date_field(row.get("ClinicianReceivedDate"))
                tb_treatment = get_foreign(TBTreatmentStarted, row.get("TbTreatment"))
                tb_treatment_date = parse_date_field(row.get("TbTreatmentDate"))
                tb_facility = row.get("TbFacility") or None
                tb_reason = row.get("TbReason") or None
                tb_register_number = row.get("TbRegisterNumber") or None
                tb_regimen = get_foreign(RegimenPrescribed, row.get("TbRegimen"))
                tb_regimen_other = row.get("TbRegimenOther") or None
                regimen_changed = get_foreign(YesNo, row.get("RegimenChanged"))
                tb_outcome2 = get_foreign(TBTreatmentOutcome, row.get("TbOutcome2"))
                tb_outcome2_date = row.get("TbOutcome2Date") or None
                remarks = row.get("Remarks") or None
                
                # --- Create or update Diagnosis ---
                diagnosis, created = Diagnosis.objects.update_or_create(
                    screening=screening,
                    defaults={
                        "tb_diagnosis": tb_diagnosis,
                        "tb_diagnosis_date": tb_diagnosis_date,
                        "tb_diagnosis_made": tb_diagnosis_made,
                        "diagnosis_made_other": diagnosis_made_other,
                        "bacteriological_diagnosis": bacteriological_diagnosis,
                        "tb_clinically_other": tb_clinically_other,
                        "clinician_received_date": clinician_received_date,
                        "tb_treatment": tb_treatment,
                        "tb_treatment_date": tb_treatment_date,
                        "tb_facility": tb_facility,
                        "tb_reason": tb_reason,
                        "tb_register_number": tb_register_number,
                        "tb_regimen": tb_regimen,
                        "tb_regimen_other": tb_regimen_other,
                        "regimen_changed": regimen_changed,
                        "tb_outcome2": tb_outcome2,
                        "tb_outcome2_date": tb_outcome2_date,
                        "remarks": remarks,
                    },
                )
                
                # ManyToMany
                diagnosis.tb_diagnosed_clinically.set(
                    split_m2m(DiagnosedClinically, row.get("TbDiagnosedClinically"))
                )
                if created:
                    count_created += 1
                else:
                    count_updated += 1

            except Exception as e:
                row_errors.append(f"Row {idx} (PID={pid}): {str(e)}")

        # --- Display results ---
        if row_errors:
            messages.error(
                request,
                "Some rows had errors. Please fix them and re-upload the CSV."
            )
            return render(
                request,
                self.template_name,
                {
                    "form": DiagnosisUploadForm(),
                    "row_errors": row_errors,
                    "count_created": count_created,
                    "count_updated": count_updated,
                },
            )

        if count_created or count_updated:
            messages.success(
                request,
                f"Imported {count_created} new and updated {count_updated} diagnosis."
            )
        return redirect("nanopore:form-status-list")


# Every change this upload saves is recorded with the file it came from (nanopore/history.py)
from nanopore.history import csv_upload as _csv_upload  # noqa: E402
DiagnosisCsvUploadView.post = _csv_upload(DiagnosisCsvUploadView.post, "Diagnosis CSV upload")
