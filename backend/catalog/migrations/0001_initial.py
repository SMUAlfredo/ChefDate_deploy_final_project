from django.db import migrations, models


class Migration(migrations.Migration):
    # Creates the cuisine table in the original catalog migration sequence.

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Cuisine',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100, verbose_name='display name')),
                ('slug', models.SlugField(unique=True)),
            ],
        ),
    ]
# VA
