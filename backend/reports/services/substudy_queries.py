"""
Substudy queries: participants whose forms don't fit their substudy (nanopore/substudy.py).

  ss2_no_zonal                Substudy 2 without a Zonal Lab form (every Substudy 2 needs one)
  ss4_with_zonal              Substudy 4 with a Zonal Lab form (Substudy 4 never goes to the zonal lab)
  ss2_no_outcome              Substudy 2 enrolled without a treatment outcome
  ss4_with_outcome            Substudy 4 with a treatment outcome (only Substudy 2 is followed up)
  uncategorized               No Xpert result yet, so the substudy can't be decided
  uncategorized_with_outcome  No Xpert result yet, but a treatment outcome is recorded

Usually either the Clinic Lab Xpert result is wrong (it decides the substudy), or the
Zonal Lab / Diagnosis form doesn't belong. The list page links to each form to fix it.
"""
from dataclasses import dataclass

from django.apps import apps
from django.db.models import Q

from nanopore.substudy import OUTCOMES, SUBSTUDY_2, SUBSTUDY_4, UNCATEGORIZED, substudy_q
from utils import access
from utils.access import can_see_queries, scope_queryset

HAS_OUTCOME = Q(diagnosis__tb_outcome2__in=OUTCOMES)


@dataclass(frozen=True)
class SubstudyQuery:
    key: str
    title: str
    help: str
    forms: tuple              # shown to users who work on queries of any of these forms
    q: object                 # a Q, or a function giving one (worked out when the page is opened)


QUERIES = (
    SubstudyQuery(
        "ss2_no_zonal", "Substudy 2 without Zonal Lab",
        "Every Substudy 2 participant must have a Zonal Lab form. Add it, or correct the Clinic Lab "
        "Xpert result if the participant is not Substudy 2.",
        (access.ZONAL_LAB, access.CLINIC_LAB),
        substudy_q(SUBSTUDY_2) & Q(zonal_laboratory__isnull=True),
    ),
    SubstudyQuery(
        "ss4_with_zonal", "Substudy 4 with Zonal Lab",
        "Substudy 4 participants are not sent to the zonal lab. Correct the Clinic Lab Xpert result, "
        "or delete the Zonal Lab form if it should not be there.",
        (access.ZONAL_LAB, access.CLINIC_LAB),
        substudy_q(SUBSTUDY_4) & Q(zonal_laboratory__isnull=False),
    ),
    SubstudyQuery(
        "ss2_no_outcome", "Substudy 2 without outcome",
        "Enrolled Substudy 2 participants with no treatment outcome yet. Record the outcome on the "
        "Diagnosis form once it is known.",
        (access.DIAGNOSIS,),
        substudy_q(SUBSTUDY_2) & Q(enrollment__isnull=False) & ~HAS_OUTCOME,
    ),
    SubstudyQuery(
        "ss4_with_outcome", "Substudy 4 with outcome",
        "Only Substudy 2 participants are followed to a treatment outcome. Correct the Clinic Lab "
        "Xpert result, or remove the outcome from the Diagnosis form.",
        (access.DIAGNOSIS, access.CLINIC_LAB),
        substudy_q(SUBSTUDY_4) & HAS_OUTCOME,
    ),
    SubstudyQuery(
        "uncategorized", "Uncategorized (no Xpert result)",
        "These participants have no Clinic Lab form, or no Xpert MTB/RIF result on it, so their "
        "substudy can't be decided, nor whether they need a Zonal Lab form or an outcome. Complete "
        "the Clinic Lab form.",
        (access.CLINIC_LAB,),
        substudy_q(UNCATEGORIZED),
    ),
    SubstudyQuery(
        "uncategorized_with_outcome", "Uncategorized with outcome",
        "These participants have no Xpert result yet (no Clinic Lab form, or no result on it), so "
        "their substudy is unknown, but a treatment outcome is recorded. Complete the Clinic Lab form.",
        (access.DIAGNOSIS, access.CLINIC_LAB),
        substudy_q(UNCATEGORIZED) & HAS_OUTCOME,
    ),
)
def xpert_differs_q():
    """Dar es Salaam: the Clinic Lab Xpert and the TB-LIS GeneXpert of the same sample disagree
    (data dictionary D32). TB-LIS's own answer counts here; a row used with the Clinic Lab Xpert
    (TB-LIS had none) can't disagree."""
    from nanopore import tblis_status
    from nanopore.models import TblisRawData, ZonalLaboratory
    from nanopore.substudy import substudy_case
    from nanopore.edcs_tblis_cards import ctrl_q

    labs = list(ZonalLaboratory.objects.filter(ctrl_q()).exclude(unique_lab_no__isnull=True).exclude(unique_lab_no="")
                .annotate(substudy=substudy_case("screening__clinic_laboratory__"))
                .values_list("screening_id", "unique_lab_no", "substudy"))
    found = tblis_status.statuses([labno for _, labno, _ in labs])
    used = {found[labno].raw_id for _, labno, _ in labs if labno in found and found[labno].used}
    genexpert = dict(TblisRawData.objects.filter(pk__in=used).values_list("pk", "raw_data__peripheralres_genexpert"))
    ids = []
    for screening_id, labno, substudy in labs:
        status = found.get(labno)
        if status is None:
            continue
        tblis_detected = str(genexpert.get(status.raw_id) or "").strip().lower().startswith(("mtb detected", "mtb trace detected"))
        if substudy == SUBSTUDY_2 and status.state == tblis_status.REJECTED and status.reason == "genexpert_not_detected":
            ids.append(screening_id)
        elif substudy == SUBSTUDY_4 and status.used and tblis_detected:
            ids.append(screening_id)
    return Q(pk__in=ids)


QUERIES = QUERIES + (
    SubstudyQuery(
        "xpert_differs", "Xpert differs: Clinic Lab vs TB-LIS",
        "Dar es Salaam: the Clinic Lab form and TB-LIS give a different Xpert result for the same sample "
        "(one MTB detected, the other not detected). The Xpert decides the substudy, so one of them is wrong: "
        "correct the Clinic Lab form, or ask CTRL to correct TB-LIS. TB-LIS's Not Detected is never overruled.",
        (access.CLINIC_LAB, access.ZONAL_LAB),
        xpert_differs_q,
    ),
)
QUERIES_BY_KEY = {query.key: query for query in QUERIES}


def visible_queries(user):
    return [query for query in QUERIES if any(can_see_queries(user, form) for form in query.forms)]


def substudy_values(screening):
    """What an acceptance holds on: the answers that decide the substudy and what it needs."""
    def get(path):
        obj = screening
        for part in path.split("."):
            try:
                obj = getattr(obj, part)
            except Exception:
                return None
            if obj is None:
                return None
        return obj
    return {"xpert_conducted": get("clinic_laboratory.xpert_mtb_rif_conducted_id"), "xpert_mtb": get("clinic_laboratory.xpert_mtb_id"),
            "zonal": get("zonal_laboratory.pk"), "enrollment": get("enrollment.pk"), "outcome": get("diagnosis.tb_outcome2_id")}


def substudy_query_qs(user, query, zone_id=None, site_id=None, accepted=False):
    """Eligible screenings matching one substudy query, limited to the user's sites: still to fix,
    or (accepted=True) confirmed as correct (e.g. Substudy 2 lost to follow-up: no outcome possible)."""
    from reports.services.accepted import SUBSTUDY, split
    to_check, done = split(all_substudy_query(user, query, zone_id, site_id), SUBSTUDY, query.key, substudy_values)
    return done if accepted else to_check


def all_substudy_query(user, query, zone_id=None, site_id=None):
    Screening = apps.get_model("nanopore", "Screening")
    q = query.q() if callable(query.q) else query.q
    qs = scope_queryset(user, Screening.objects.filter(eligible=True), "site").filter(q)
    if zone_id:
        qs = qs.filter(site__district__region__zone_id=zone_id)
    if site_id:
        qs = qs.filter(site_id=site_id)
    return qs


def substudy_query_counts(user, zone_id=None, site_id=None):
    """{key: count} for the queries the user can see."""
    return {
        query.key: substudy_query_qs(user, query, zone_id, site_id).count()
        for query in visible_queries(user)
    }

