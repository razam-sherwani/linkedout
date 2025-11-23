# Generated manually on 2025-11-22

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('recruiter', '0007_savedsearch_searchmatch_and_more'),
    ]

    operations = [
        migrations.RenameField(
            model_name='searchmatch',
            old_name='notified_at',
            new_name='viewed_at',
        ),
    ]
