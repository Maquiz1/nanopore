from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('options', '0005_sputum_and_nanopore_failure_reasons'),
        ('nanopore', '0061_form_lock'),
    ]

    operations = [
        migrations.AddField(
            model_name='edcstbliszonal',
            name='sputum_not_received_other',
            field=models.CharField(blank=True, default='', max_length=255, verbose_name='1(c). Other reason, specify'),
        ),
        migrations.AddField(
            model_name='edcstbliszonal',
            name='sputum_not_received_reason',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='tblis_laboratory_not_received', to='options.sputumnotreceivedreason', verbose_name='1(b). Why was the sample not received?'),
        ),
        migrations.AddField(
            model_name='edcstbliszonal',
            name='sputum_received',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='tblis_laboratory_sputum_received', to='options.yesno', verbose_name='1(a). Sputum sample received in the laboratory?'),
        ),
        migrations.AddField(
            model_name='historicaledcstbliszonal',
            name='sputum_not_received_other',
            field=models.CharField(blank=True, default='', max_length=255, verbose_name='1(c). Other reason, specify'),
        ),
        migrations.AddField(
            model_name='historicaledcstbliszonal',
            name='sputum_not_received_reason',
            field=models.ForeignKey(blank=True, db_constraint=False, null=True, on_delete=django.db.models.deletion.DO_NOTHING, related_name='+', to='options.sputumnotreceivedreason', verbose_name='1(b). Why was the sample not received?'),
        ),
        migrations.AddField(
            model_name='historicaledcstbliszonal',
            name='sputum_received',
            field=models.ForeignKey(blank=True, db_constraint=False, null=True, on_delete=django.db.models.deletion.DO_NOTHING, related_name='+', to='options.yesno', verbose_name='1(a). Sputum sample received in the laboratory?'),
        ),
        migrations.AddField(
            model_name='historicalzonallaboratory',
            name='sputum_not_received_other',
            field=models.CharField(blank=True, default='', max_length=255, verbose_name='1(c). Other reason, specify'),
        ),
        migrations.AddField(
            model_name='historicalzonallaboratory',
            name='sputum_not_received_reason',
            field=models.ForeignKey(blank=True, db_constraint=False, null=True, on_delete=django.db.models.deletion.DO_NOTHING, related_name='+', to='options.sputumnotreceivedreason', verbose_name='1(b). Why was the sample not received?'),
        ),
        migrations.AddField(
            model_name='historicalzonallaboratory',
            name='sputum_received',
            field=models.ForeignKey(blank=True, db_constraint=False, null=True, on_delete=django.db.models.deletion.DO_NOTHING, related_name='+', to='options.yesno', verbose_name='1(a). Sputum sample received in the laboratory?'),
        ),
        migrations.AddField(
            model_name='zonallaboratory',
            name='sputum_not_received_other',
            field=models.CharField(blank=True, default='', max_length=255, verbose_name='1(c). Other reason, specify'),
        ),
        migrations.AddField(
            model_name='zonallaboratory',
            name='sputum_not_received_reason',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='zonal_laboratory_not_received', to='options.sputumnotreceivedreason', verbose_name='1(b). Why was the sample not received?'),
        ),
        migrations.AddField(
            model_name='zonallaboratory',
            name='sputum_received',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='zonal_laboratory_sputum_received', to='options.yesno', verbose_name='1(a). Sputum sample received in the laboratory?'),
        ),
        # failure_reason: text codes -> the option table, keeping every saved run's reason
        migrations.AddField(
            model_name='historicalnanoporerun',
            name='failure_reason_option',
            field=models.ForeignKey(blank=True, db_constraint=False, null=True, on_delete=django.db.models.deletion.DO_NOTHING, related_name='+', to='options.nanoporefailurereason', verbose_name='Why the run failed'),
        ),
        migrations.AddField(
            model_name='nanoporerun',
            name='failure_reason_option',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='nanopore_runs', to='options.nanoporefailurereason', verbose_name='Why the run failed'),
        ),
    ]
