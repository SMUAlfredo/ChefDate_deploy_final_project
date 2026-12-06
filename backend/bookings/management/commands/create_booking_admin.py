import os
import warnings
from getpass import GetPassWarning, getpass

from django.contrib.auth import get_user_model, password_validation
from django.contrib.auth.models import Permission
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, transaction

from bookings.staff_access import BOOKING_MANAGEMENT_PERMISSIONS


class Command(BaseCommand):
    help = 'Create a staff account with permission to manage ChefDate bookings.'
    requires_migrations_checks = True

    def add_arguments(self, parser):
        parser.add_argument('--username', required=True)
        parser.add_argument('--no-input', action='store_true', help='Use CHEFDATE_ADMIN_PASSWORD.')

    def handle(self, *args, **options):
        user_model = get_user_model()
        username = user_model.normalize_username(options['username'].strip())
        if user_model.objects.filter(username__iexact=username).exists():
            raise CommandError('Choose a new username. Existing users keep their permissions.')

        try:
            user_model._meta.get_field('username').clean(username, None)
            user = user_model(username=username, is_staff=True)
            password = self.read_password(options['no_input'])
            password_validation.validate_password(password, user)
        except ValidationError as error:
            raise CommandError(' '.join(error.messages)) from error

        codenames = [name.split('.')[1] for name in BOOKING_MANAGEMENT_PERMISSIONS]
        permissions = list(Permission.objects.filter(
            content_type__app_label='bookings', content_type__model='booking', codename__in=codenames,
        ))
        if len(permissions) != len(codenames):
            raise CommandError('Apply the database migrations before creating this account.')

        user.set_password(password)
        try:
            with transaction.atomic():
                user.save(force_insert=True)
                user.user_permissions.set(permissions)
        except IntegrityError as error:
            raise CommandError('Could not create the booking admin account.') from error
        self.stdout.write(self.style.SUCCESS('Booking admin account created.'))

    @staticmethod
    def read_password(no_input):
        if no_input:
            password = os.environ.get('CHEFDATE_ADMIN_PASSWORD')
            if not password:
                raise CommandError('Set CHEFDATE_ADMIN_PASSWORD or use the interactive prompt.')
            return password
        with warnings.catch_warnings():
            warnings.simplefilter('error', GetPassWarning)
            try:
                password = getpass('Password: ')
                confirmation = getpass('Password (again): ')
            except GetPassWarning:
                raise CommandError('Use a terminal that can hide password input.') from None
        if password != confirmation:
            raise CommandError('Passwords must match.')
        return password
