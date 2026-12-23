from django.db.models import Q
from reports.constants.zona_mapping import CTRL_QUERIES, WAITING_FOR_DST, ZONAL_DQ_FIELD_MAPPING
from nanopore.models import EdcsTblisZonal, ZonalLaboratory
from nanopore.zonal_rules import LAB_NUMBER_ONLY_Q, NANOPORE_PREFIXES

from nanopore.sample_receipt import NO as NOT_RECEIVED, OTHER as OTHER_REASON

# Asked on every Zonal Lab form, Dar es Salaam's too (CTRL answers 1(a)-(c) with the lab number)
RECEIPT_KEYS = ("missing_unique_lab_no", "missing_sputum_received", "missing_sputum_not_received_reason",
                "missing_sputum_not_received_other")

DST_AFTER_12A = (
    "missing_first_line_dst_performed", "missing_first_line_dst_performed_date", "missing_first_line_dst_results_date",
    "missing_first_line_dst_results", "missing_second_line_dst_performed", "missing_second_line_dst_performed_date",
    "missing_second_line_dst_results_date", "missing_second_line_dst_results",
)


def is_ctrl_dar_query(key):
    """What CTRL enters for Dar es Salaam on its own forms: Nanopore, and the LPA band checkboxes."""
    return key in ("missing_first_line_drugs", "missing_second_line_drugs") or \
        ZONAL_DQ_FIELD_MAPPING[key][0].startswith(NANOPORE_PREFIXES)


def get_zonal_dq_filters(model):
    """
    Q objects for the queries of a form's page: the single source of truth for
    stats.py and problem_lists.py. What CTRL answers for other zones is counted
    once, on the CTRL isolates page, not on these forms.
    """
    filters = _all_filters(model)
    del filters[WAITING_FOR_DST]  # information, not a query: waiting_for_dst_filter()
    if model is ZonalLaboratory:
        return {key: q for key, q in filters.items() if key not in CTRL_QUERIES}
    # 1(a)-(c) are answered on the Zonal Lab form: counted there once
    for key in RECEIPT_KEYS[1:]:
        del filters[key]
    # Dar es Salaam has no isolate questions (question 11 is Na)
    for key in ("missing_culture_isolate", "missing_isolate_date", "missing_isolate_unique_lab_no", "isolate_no_not_submitted"):
        del filters[key]
    # CTRL's own Dar es Salaam forms answer these: counted once, under CTRL work (Dar)
    return {key: q for key, q in filters.items() if not is_ctrl_dar_query(key)}


def get_ctrl_dar_filters():
    """The Dar es Salaam queries CTRL answers on its Nanopore and LPA forms (CTRL work, Dar)."""
    return {key: q for key, q in _all_filters(EdcsTblisZonal).items() if is_ctrl_dar_query(key)}


def waiting_for_dst_filter(dar):
    """Positive culture (Dar es Salaam) or isolate sent to CTRL (other zones) with no DST yet: information only."""
    positive = Q(lj_results__in=[1, 2, 3, 4]) | Q(mgit_results=1)
    return (positive if dar else Q(culture_isolate=1)) & ~Q(phenotypic_performed=1)


def get_ctrl_isolate_filters():
    filters = _all_filters(ZonalLaboratory)
    return {key: filters[key] for key in CTRL_QUERIES}


def _all_filters(model):
    filters = {}

    for key, fields in ZONAL_DQ_FIELD_MAPPING.items():
        if key == "duplicate_unique_lab_no":
            continue

        q = Q()

        # Build missing fields logic
        for f in fields:
            try:
                field_obj = model._meta.get_field(f)
            except Exception:
                continue

            field_type = field_obj.get_internal_type()

            if field_type in ("CharField", "TextField"):
                q |= Q(**{f + "__isnull": True}) | Q(**{f + "__exact": ""})
            else:
                q |= Q(**{f + "__isnull": True})

        # CONDITIONAL GUARDS

        # CULTURE
        if key in [
            "missing_culture_method",
            "missing_microscopy_type",
            "missing_microscopy_date",
            "missing_microscopy_results",
        ]:
            q &= Q(culture_performed=1)

        # LJ
        if key in [
            "missing_lj_inoculation_date",
            "missing_lj_results_date",
            "missing_lj_results",
        ]:
            q &= Q(culture_performed=1, culture_method=1)

        # MGIT
        if key in [
            "missing_mgit_inoculation_date",
            "missing_mgit_results_date",
            "missing_mgit_results",
        ]:
            q &= Q(culture_performed=1, culture_method=2)

        # ISOLATE
        if key == "isolate_no_not_submitted":  # a number, though question 11 doesn't say it went to CTRL
            q = ~Q(isolate_unique_lab_no__isnull=True) & ~Q(isolate_unique_lab_no="") & ~Q(culture_isolate=1)

        if key == "missing_culture_isolate":
            q &= (Q(lj_results__in=[1, 2, 3, 4]) | Q(mgit_results=1)) & Q(culture_isolate__isnull=True)

        if key == "missing_isolate_date":
            q &= Q(culture_isolate=1)

        if key == "missing_isolate_unique_lab_no":
            q &= Q(culture_isolate=1)

        # PHENOTYPIC DST: an isolate sent to CTRL stays a query until its DST is Yes (blank or No)
        if key == "missing_phenotypic_performed":
            q = Q(culture_isolate=1) & ~Q(phenotypic_performed=1)

        if key == "missing_first_line_dst_performed":
            q &= Q(phenotypic_performed=1)

        if key in [
            "missing_first_line_dst_performed_date",
            "missing_first_line_dst_results_date",
            "missing_first_line_dst_results"
        ]:
            q &= Q(first_line_dst_performed=1)

        if key == "missing_second_line_dst_performed":
            q &= Q(rifampicin=1) | Q(isoniazid=1) | Q(ethambutol=1)

        if key in [
            "missing_second_line_dst_performed_date",
            "missing_second_line_dst_results_date",
            "missing_second_line_dst_results"
        ]:
            q &= Q(second_line_dst_performed=1)

        # 12a = No: none of the DST questions after it are asked (12a itself stays a query above).
        # Other zones are asked about DST only for an isolate sent to CTRL; Dar es Salaam always (its isolate answer is Na).
        if key in DST_AFTER_12A:
            q &= Q(phenotypic_performed=1)
            if model is ZonalLaboratory:
                q &= Q(culture_isolate=1)

        # XPERT XDR
        if key in ["missing_xpert_xdr_date_performed", "missing_xpert_xdr_results"]:
            q &= Q(xpert_xdr_performed=1)

        # LPA
        if key == "missing_first_line_lpa":
            q &= Q(lpa=1)

        if key in [
            "missing_first_line_lpa_date",
            "missing_first_line_drugs",
            "missing_lpa1_mtb",
        ]:
            q &= Q(first_line_lpa=1)

        if key in [
            "missing_lpa1_rif",
            "missing_lpa1_inh",
        ]:
            q &= Q(lpa1_mtb=1)

        if key == "missing_second_line_lpa":
            q &= Q(lpa=1)

        if key in [
            "missing_second_line_lpa_date",
            "missing_second_line_drugs",
            "missing_lpa2_mtb",
        ]:
            q &= Q(second_line_lpa=1)

        if key in [
            "missing_lpa2_rfluoroquinolones",
            "missing_lpa2_aminoglycosides",
            "missing_lpa2_kanamycin",
        ]:
            q &= Q(lpa2_mtb=1)

        # NANOPORE
        if key in [
            "missing_nanopore_sequencing_date",
            "missing_epi_to_me",
            "missing_nanopore_results",
            "missing_sequencing_delayed",
        ]:
            q &= Q(nanopore_done=1)

        # EPI TO ME
        if key in [
            "missing_epi_to_me_date",
            "missing_epi_to_me_version",
            "missing_sequencing_results",
        ]:
            q &= Q(epi_to_me=1)

        # DELAYED SEQUENCING
        if key in [
            "missing_sequencing_delayed_days",
            "missing_sequencing_delayed_reasons",
        ]:
            q &= Q(sequencing_delayed=1)

        if key == "missing_sequencing_delayed_others":
            q &= Q(sequencing_delayed_reasons__value=96)

        # Nanopore: answered No is fine, so nothing behind it is asked (only a blank answer is a query)
        if fields[0].startswith(NANOPORE_PREFIXES) and key != "missing_nanopore_done":
            q &= Q(nanopore_done=1)

        # Nanopore drug results
        if key == "missing_nanopore_drug_results":
            q &= Q(nanopore_results=1)

        # 1(a) sample received? A receipt date says it was (TB-LIS gives Dar es Salaam's)
        if key == "missing_sputum_received":
            q &= Q(date_sputum_received__isnull=True)
        elif key == "missing_sputum_not_received_reason":
            q &= Q(sputum_received=NOT_RECEIVED)
        elif key == "missing_sputum_not_received_other":
            q &= Q(sputum_received=NOT_RECEIVED, sputum_not_received_reason__value=OTHER_REASON)
        else:
            # 1(a) = No: the sample never reached the lab, so nothing else is asked
            q &= ~Q(sputum_received=NOT_RECEIVED)

        # Dar es Salaam Zonal Lab records only hold 1(a)-(c) and the lab number; their results
        # are checked on the merged EDCS/TBLIS records instead.
        if model is ZonalLaboratory and key not in RECEIPT_KEYS:
            q &= ~LAB_NUMBER_ONLY_Q

        filters[key] = q

    return filters
