from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [('nanopore', '0063_fill_sputum_received_and_failure_reasons')]

    operations = [
        migrations.RemoveField(model_name='historicalnanoporerun', name='failure_reason'),
        migrations.RemoveField(model_name='nanoporerun', name='failure_reason'),
        migrations.RenameField(model_name='historicalnanoporerun', old_name='failure_reason_option', new_name='failure_reason'),
        migrations.RenameField(model_name='nanoporerun', old_name='failure_reason_option', new_name='failure_reason'),
    ]
