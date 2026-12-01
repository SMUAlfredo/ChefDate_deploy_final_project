import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    # Adds the chef table and its cuisine relationship in the original migration sequence.

    dependencies = [
        ('catalog', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='Chef',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100, verbose_name='display name')),
                ('slug', models.SlugField(unique=True)),
                ('base_price_cad', models.DecimalField(decimal_places=2, max_digits=10, verbose_name='base price per booking (CAD)')),
                ('rating', models.DecimalField(decimal_places=1, max_digits=2, verbose_name='demo rating')),
                ('cuisine', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='catalog.cuisine')),
            ],
            options={
                'constraints': [models.CheckConstraint(condition=models.Q(('base_price_cad__gte', 0)), name='catalog_chef_base_price_nonnegative'), models.CheckConstraint(condition=models.Q(('rating__gte', 1), ('rating__lte', 5)), name='catalog_chef_rating_1_to_5')],
            },
        ),
    ]
# VA
