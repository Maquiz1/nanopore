"""
Daily query counts for the Query trends page.

`take_snapshot()` counts every open query per site (and once for all sites) with
the same functions the live query pages and the sidebar use, so a day's snapshot
equals what the pages showed that day. Run it daily: `manage.py snapshot_queries`
(Celery Beat does this at 00:05 Tanzania time, dated the day that has just ended).
"""
import time

from django.apps import apps
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone

from reports.models import QueryCount, QuerySnapshotRun
from reports.services.clinic_dq import get_clinic_dq, get_clinic_queryset
from reports.services.diagnosis_dq import get_diagnosis_dq, get_diagnosis_queryset
from reports.services.enrollment_dq import get_enrollment_dq, get_enrollment_queryset
from reports.services.missing_form_dq_counts import get_missing_forms_counts
from reports.services.regimen_dq import get_regimen_dq, get_regimen_queryset
from reports.services.screening_dq import get_screening_dq, get_screening_queryset
from reports.services.zonal_dq import get_ctrl_isolate_counts, get_zonal_counts
from reports.services.zonal_dq.ctrl import get_ctrl_dar_counts
from utils import access

# Queries the live pages count but leave out of their totals.
NOT_COUNTED = {("diagnosis", "long_treatment_qs")}
# Queries only full-access users see (admins and reviewers: screening's "not eligible").
ADMIN_ONLY = {("screening", "not_eligible")}


def _counts(totals, form):
    """count_<query> keys of a live service -> {query: count}."""
    return {
        key[len("count_"):]: n for key, n in totals.items()
        if key.startswith("count_") and (form, key[len("count_"):]) not in NOT_COUNTED
    }


def _missing_forms(user, site_id, zone_id=None):
    counts = get_missing_forms_counts(user, zone_id=zone_id, site_id=site_id)
    return {form: counts[f"missing_{name}_count"] for name, form in MISSING_FORMS.items()}


# Missing-forms keys -> the form that is missing (also decides who sees it).
MISSING_FORMS = {
    "enrollment": access.ENROLLMENT,
    "clinic": access.CLINIC_LAB,
    "diagnosis": access.DIAGNOSIS,
    "regimen": access.REGIMEN,
    "zonal": access.ZONAL_LAB,
}

# (form key, label, counter(user, site_id, zone_id=None) -> {query: count})
SOURCES = (
    ("screening", "Screening",
     lambda u, s, z=None: _counts(get_screening_dq(get_screening_queryset(u, z, s), u)[1], "screening")),
    ("enrollment", "Enrollment",
     lambda u, s, z=None: _counts(get_enrollment_dq(get_enrollment_queryset(u, z, s))[1], "enrollment")),
    ("clinic_lab", "Clinic Lab",
     lambda u, s, z=None: _counts(get_clinic_dq(get_clinic_queryset(u, z, s))[1], "clinic_lab")),
    ("diagnosis", "Diagnosis",
     lambda u, s, z=None: _counts(get_diagnosis_dq(get_diagnosis_queryset(u, z, s))[1], "diagnosis")),
    ("regimen", "Regimen",
     lambda u, s, z=None: _counts(get_regimen_dq(get_regimen_queryset(u, z, s))[1], "regimen")),
    ("zonal_lab", "Zonal Lab",
     lambda u, s, z=None: get_zonal_counts(u, apps.get_model("nanopore", "ZonalLaboratory"), z, s)[0]),
    ("ctrl_isolates", "Culture isolates", lambda u, s, z=None: get_ctrl_isolate_counts(u, z, s)),
    ("ctrl_dar_work", "CTRL work (Dar)", lambda u, s, z=None: get_ctrl_dar_counts(u, z, s)),
    ("edcs_tblis", "EDCS / TBLIS",
     lambda u, s, z=None: get_zonal_counts(u, apps.get_model("nanopore", "EdcsTblisZonal"), z, s)[0]),
    ("missing_forms", "Missing forms", _missing_forms),
)
FORM_LABELS = {form: label for form, label, _ in SOURCES}


# ── The other lists, counted the same nights (kept apart from the query totals) ──
def _date_issues(u, s, z=None):
    from reports.services.date_issues import date_issue_counts
    return date_issue_counts(u, z, s)


def _dsdr(u, s, z=None):
    from reports.services import dsdr_checks
    from reports.services.date_issues import date_issue_counts
    return date_issue_counts(u, z, s, builder=dsdr_checks.build_checks)


def _substudy(u, s, z=None):
    from reports.services.substudy_queries import substudy_query_counts
    return substudy_query_counts(u, z, s)


def _untreated(u, s, z=None):
    from reports.views.queries.date_issues_view import OutcomeWithoutTreatmentView
    qs = OutcomeWithoutTreatmentView.records(u)
    return {"outcome_without_treatment": qs.filter(site_id=s).count() if s else qs.count()}


def _no_dst(u, s, z=None):
    from reports.services.no_dst import no_dst_counts
    return no_dst_counts(u, z, s)


def _failed_runs(u, s, z=None):
    from reports.services.nanopore_failed import nanopore_failed_records
    return {"waiting": nanopore_failed_records(u, site_id=s).count()}


_follow_up_cache = {}


def _tblis_follow_up(u, s, z=None):
    """Participants on TB-LIS follow-up: worked out once per count, then split by site."""
    from reports.context_processors.tblis_follow_up_context import follow_up_participants
    if "sites" not in _follow_up_cache:
        ids = follow_up_participants(u)
        Screening = apps.get_model("nanopore", "Screening")
        by_site = {}
        for site_id in Screening.objects.filter(pk__in=ids).values_list("site_id", flat=True):
            by_site[site_id] = by_site.get(site_id, 0) + 1
        _follow_up_cache["sites"] = by_site
    by_site = _follow_up_cache["sites"]
    return {"participants": by_site.get(s, 0) if s else sum(by_site.values())}


# (list key, label, counter, is it a query list); the queries are SOURCES above
LIST_SOURCES = (
    ("date_issues", "Date issues", _date_issues, True),
    ("dsdr", "DS / DR checks", _dsdr, True),
    ("substudy", "Substudy queries", _substudy, True),
    ("untreated", "Untreated outcomes", _untreated, True),
    ("no_dst", "No DST (info)", _no_dst, False),
    ("nanopore_failed", "Failed runs (info)", _failed_runs, False),
    ("tblis_follow_up", "TB-LIS follow-up", _tblis_follow_up, False),
)


def _system_user():
    """An unsaved superuser: sees every site, like the counts an admin gets."""
    return get_user_model()(username="query-snapshot", is_superuser=True)


def take_snapshot(snapshot_date=None):
    """Count today's open queries; re-running on the same day replaces that day's counts."""
    started = time.monotonic()
    Site = apps.get_model("locations", "Site")
    user = _system_user()
    snapshot_date = snapshot_date or timezone.localdate()

    sites = list(
        Site.objects.filter(screening__isnull=False).distinct()
        .select_related("district__region").order_by("name")
    )
    rows = []
    _follow_up_cache.clear()
    counters = [(form, counter) for form, _, counter in SOURCES] + [(key, counter) for key, _, counter, _ in LIST_SOURCES]
    for site in [None] + sites:
        site_id = site.id if site else None
        zone_id = site.district.region.zone_id if site else None
        for form, counter in counters:
            for query, n in counter(user, site_id).items():
                if n:
                    rows.append(QueryCount(zone_id=zone_id, site_id=site_id, form=form, query=query, count=n))

    with transaction.atomic():
        run, _ = QuerySnapshotRun.objects.update_or_create(
            snapshot_date=snapshot_date, defaults={"seconds": round(time.monotonic() - started, 1)},
        )
        run.counts.all().delete()
        for row in rows:
            row.run = run
        QueryCount.objects.bulk_create(rows)
    return run, len(rows)


def is_visible(user, form, query):
    """Query trends show every count in the viewer's zones/sites (the page is for people
    following query resolution: admins, data specialists/managers, coordinators, statisticians, reviewers)."""
    if (form, query) in ADMIN_ONLY:
        return access.is_unscoped(user)
    return True

