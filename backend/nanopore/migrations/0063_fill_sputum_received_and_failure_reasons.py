# Data only (PostgreSQL can't mix it with the column changes): see 0062 and 0064.
from django.db import migrations


OLD_FAILURE_CODES = {"low_dna": 1, "flow_cell": 2, "library": 3, "contamination": 4, "other": 96}
YES = 1
FILLED = "Filled by the system: the record already had receipt results"


def map_failure_reasons(apps, schema_editor):
    Reason = apps.get_model("options", "NanoporeFailureReason")
    by_value = {r.value: r.pk for r in Reason.objects.all()}
    for name in ("NanoporeRun", "HistoricalNanoporeRun"):
        Model = apps.get_model("nanopore", name)
        for code, value in OLD_FAILURE_CODES.items():
            Model.objects.filter(failure_reason=code).update(failure_reason_option_id=by_value[value])


def fill_sputum_received(apps, schema_editor):
    """Yes where the Zonal Lab record (or, in Dar es Salaam, its TB-LIS result) already shows the sample
    was received; one history entry per record says the system filled it. The rest stay blank: a query."""
    from django.db.models import Q
    from django.utils import timezone
    Zonal = apps.get_model("nanopore", "ZonalLaboratory")
    Edcs = apps.get_model("nanopore", "EdcsTblisZonal")
    History = apps.get_model("nanopore", "HistoricalZonalLaboratory")
    with_tblis = Edcs.objects.filter(date_sputum_received__isnull=False).values("screening_id")
    received = Zonal.objects.filter(sputum_received__isnull=True).filter(
        Q(date_sputum_received__isnull=False) | Q(appearance__isnull=False) | Q(sample_volume__isnull=False)
        | Q(culture_performed__isnull=False) | Q(screening_id__in=with_tblis))
    ids = list(received.values_list("pk", flat=True))
    Zonal.objects.filter(pk__in=ids).update(sputum_received_id=YES)
    Edcs.objects.filter(sputum_received__isnull=True).filter(
        Q(screening__zonal_laboratory__pk__in=ids) | Q(date_sputum_received__isnull=False)).update(sputum_received_id=YES)
    skip = {"history_id", "history_date", "history_change_reason", "history_type", "history_user", "history_user_id", "history_source"}
    names = [f.attname for f in History._meta.concrete_fields if f.attname not in skip and f.name not in skip]
    now = timezone.now()
    entries = []
    for record in Zonal.objects.filter(pk__in=ids).iterator():
        values = {name: getattr(record, name) for name in names if hasattr(record, name)}
        entries.append(History(**values, history_date=now, history_type="~", history_change_reason=FILLED,
                               history_source="System"))
    History.objects.bulk_create(entries, batch_size=500)


class Migration(migrations.Migration):

    dependencies = [('nanopore', '0062_sputum_received_and_failure_reasons')]

    operations = [
        migrations.RunPython(map_failure_reasons, migrations.RunPython.noop),
        # 1(a): records that already have receipt results were received
        migrations.RunPython(fill_sputum_received, migrations.RunPython.noop),
    ]
