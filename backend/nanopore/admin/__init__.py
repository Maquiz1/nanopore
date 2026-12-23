from .screening_admin import *
from .enrollment_admin import *
from .clinic_lab_admin import *
from .zonal_lab_admin import *
from .diagnosis_admin import *
from .regimen_changes import *
from .tblis_raw_admin import *


# Form records are corrected on their forms, where a changed answer needs a reason (nanopore/forms/
# reason_for_change.py) and the study / form / record locks apply. The admin site only shows them.
def _read_only(model_admin):
    model_admin.has_add_permission = lambda request, *args: False
    model_admin.has_change_permission = lambda request, obj=None: False
    model_admin.has_delete_permission = lambda request, obj=None: False


def _make_form_records_read_only():
    from django.contrib import admin
    from nanopore.models import (ClinicLaboratory, Diagnosis, EdcsTblisZonal, Enrollment, NanoporeRun, RegimenChanges,
                                 Screening, ZonalLaboratory)
    for model in (Screening, Enrollment, ClinicLaboratory, ZonalLaboratory, EdcsTblisZonal, Diagnosis, RegimenChanges,
                  NanoporeRun):
        model_admin = admin.site._registry.get(model)
        if model_admin is not None:
            _read_only(model_admin)


_make_form_records_read_only()
