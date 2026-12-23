"""
Zonal Lab 1(a)-(c): was the sputum sample received in the laboratory? (added Dec 2026)

  1(a) sputum_received              Yes / No, always asked
  1(b) sputum_not_received_reason   when No: Options > Sputum Not Received Reason Options
  1(c) sputum_not_received_other    when the reason is Other (value 96)

No means nothing else on the Zonal Lab form is asked: every other answer is cleared on
save and raises no query (reports/services/zonal_dq/filters.py). A record that already
has results can't be set to No until they are removed. The same answers are copied to
the EDCS/TBLIS record by the nightly sync.
"""
from django import forms

YES, NO = 1, 2          # options.YesNo primary keys
OTHER = 96              # SputumNotReceivedReason value "Other, specify"
RECEIPT_FIELDS = ("sputum_received", "sputum_not_received_reason", "sputum_not_received_other")
# Kept whatever 1(a) says: the record's link, its remarks and bookkeeping
KEPT = {"screening", "remarks", "reason_for_change", "nanopore_rerun_not_planned", "nanopore_rerun_not_planned_reason",
        "id", "created_at", "updated_at", "created_by", "updated_by", *RECEIPT_FIELDS}


def is_no(value):
    return getattr(value, "pk", value) == NO


def result_fields(model):
    """The Zonal Lab / EDCS answers 1(a) = No leaves unasked."""
    return [f.name for f in model._meta.get_fields()
            if (getattr(f, "concrete", False) or f.many_to_many) and not f.auto_created and f.name not in KEPT]


def recorded_results(record, skip=()):
    """Names of the answers already saved on record (outside skip): No can't hide them."""
    if record is None or record.pk is None:
        return []
    found = []
    for name in result_fields(type(record)):
        if name in skip:
            continue
        field = type(record)._meta.get_field(name)
        if field.many_to_many:
            if getattr(record, name).exists():
                found.append(name)
        elif getattr(record, field.attname) not in (None, ""):
            found.append(name)
    if hasattr(record, "nanopore_runs") and record.nanopore_runs.exists():
        found.append("nanopore_runs")
    return found


def settle(form, cleaned):
    """Form clean step for 1(a)-(c). The form's other answers are cleared when 1(a) = No."""
    if "sputum_received" not in form.fields:
        return cleaned
    received = cleaned.get("sputum_received")
    reason = cleaned.get("sputum_not_received_reason")
    if is_no(received):
        if not reason and "sputum_not_received_reason" not in form.errors:
            form.add_error("sputum_not_received_reason", "Required when the sample was not received.")
        if getattr(reason, "value", None) == OTHER:
            if not (cleaned.get("sputum_not_received_other") or "").strip() and "sputum_not_received_other" not in form.errors:
                form.add_error("sputum_not_received_other", "Required when the reason is Other.")
        else:
            cleaned["sputum_not_received_other"] = ""
        # Answers this form doesn't show (other sections, Nanopore runs) must not be hidden by No
        saved = recorded_results(form.instance, skip=set(form.fields))
        if saved:
            form.add_error("sputum_received", "Results are already recorded for this sample (e.g. "
                           f"{', '.join(saved[:3])}). Remove them first, or answer Yes.")
        for name, field in form.fields.items():
            if name in KEPT:
                continue
            form.errors.pop(name, None)
            cleaned[name] = (field.queryset.none() if isinstance(field, forms.ModelMultipleChoiceField)
                             else "" if isinstance(field, forms.CharField) and not getattr(field, "queryset", None) else None)
    else:
        cleaned["sputum_not_received_reason"], cleaned["sputum_not_received_other"] = None, ""
        form.errors.pop("sputum_not_received_reason", None)
        form.errors.pop("sputum_not_received_other", None)
    return cleaned


def receipt_widgets():
    return {
        "sputum_received": forms.Select(attrs={"class": "form-select", "data-receipt": "received"}),
        "sputum_not_received_reason": forms.Select(attrs={"class": "form-select", "data-receipt": "reason"}),
        "sputum_not_received_other": forms.TextInput(attrs={"class": "form-control"}),
    }


def setup(form):
    """Order the options, make 1(a) required and 1(b)-(c) optional (settle() checks them)."""
    from options.models import SputumNotReceivedReason, YesNo
    if "sputum_received" not in form.fields:
        return
    form.fields["sputum_received"].queryset = YesNo.objects.filter(pk__in=(YES, NO)).order_by("pk")
    form.fields["sputum_received"].required = True
    current = getattr(form.instance, "sputum_not_received_reason_id", None)
    form.fields["sputum_not_received_reason"].queryset = SputumNotReceivedReason.objects.filter(
        is_active=True).order_by("value") | SputumNotReceivedReason.objects.filter(pk=current)
    form.fields["sputum_not_received_reason"].required = False
    form.fields["sputum_not_received_other"].required = False
    form.receipt_other_pk = other_pk()  # the template's show/hide of 1(c)


def other_pk():
    from options.models import SputumNotReceivedReason
    return SputumNotReceivedReason.objects.filter(value=OTHER).values_list("pk", flat=True).first() or ""
