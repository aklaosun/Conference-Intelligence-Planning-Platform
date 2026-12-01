from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import migrations, models


def to_sponsor_scale(apps, schema_editor):
    Rating = apps.get_model('conferences', 'CriterionRating')
    Rating.objects.filter(rating__gte=1, rating__lte=5).update(rating=models.F('rating')-1)


def to_previous_scale(apps, schema_editor):
    Rating = apps.get_model('conferences', 'CriterionRating')
    Rating.objects.filter(rating__gte=0, rating__lte=4).update(rating=models.F('rating')+1)


class Migration(migrations.Migration):
    dependencies = [('conferences', '0008_merge_web_and_normalization')]
    operations = [
        migrations.RunPython(to_sponsor_scale, to_previous_scale),
        migrations.AlterField('criterionrating', 'rating', models.PositiveSmallIntegerField(
            validators=[MinValueValidator(0), MaxValueValidator(4)])),
    ]
