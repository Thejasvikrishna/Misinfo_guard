from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('verifier', '0003_rename_media_file_claim_image_remove_claim_content_and_more'),
    ]

    operations = [
        migrations.AlterField(
            model_name='evidence',
            name='source_url',
            field=models.TextField(default='unknown'),
        ),
    ]
