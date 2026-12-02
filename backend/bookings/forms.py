import re
from datetime import timezone

from django import forms
from django.utils.timezone import now

from catalog.models import Chef

from .input_validation import (
    MAX_GUEST_COUNT,
    validate_add_ons,
    validate_name,
    validate_phone,
    validate_text,
)
from .models import Booking


class BookingForm(forms.ModelForm):
    guest_count = forms.IntegerField(min_value=1, max_value=MAX_GUEST_COUNT)
    add_on_quantities = forms.JSONField(required=False)
    allergy_notes = forms.CharField(required=False, max_length=1000, widget=forms.Textarea)
    preferred_chef_slug = forms.SlugField(required=False, max_length=50)

    class Meta:
        model = Booking
        fields = (
            'customer_name',
            'customer_email',
            'customer_phone',
            'event_address',
            'event_at',
            'guest_count',
            'cuisine_type',
            'allergy_notes',
        )

    def clean_customer_name(self):
        return validate_name(self.cleaned_data['customer_name'])

    def clean_customer_phone(self):
        return validate_phone(self.cleaned_data['customer_phone'])

    def clean_event_address(self):
        return validate_text(self.cleaned_data['event_address'])

    def clean_cuisine_type(self):
        return validate_text(self.cleaned_data['cuisine_type'])

    def clean_allergy_notes(self):
        return validate_text(self.cleaned_data['allergy_notes'], multiline=True)

    def clean_event_at(self):
        submitted_value = self.data.get('event_at')
        if isinstance(submitted_value, str) and not re.search(r'[Tt ]\d{1,2}:\d{2}', submitted_value):
            raise forms.ValidationError('Include the event date and time.', code='invalid_event_time')
        try:
            event_at = self.cleaned_data['event_at'].astimezone(timezone.utc)
        except OverflowError:
            message = self.fields['event_at'].error_messages['invalid']
            raise forms.ValidationError(message, code='invalid') from None
        if event_at <= now():
            raise forms.ValidationError('Choose a future date and time.', code='past_event')
        return event_at

    def clean_preferred_chef_slug(self):
        slug = self.cleaned_data['preferred_chef_slug']
        if not slug and 'preferred_chef_slug' in self.data:
            raise forms.ValidationError('Enter a chef slug.', code='invalid')
        return slug

    def clean(self):
        cleaned_data = super().clean()
        quantities = cleaned_data.get('add_on_quantities')
        if quantities is not None:
            try:
                validate_add_ons(quantities, cleaned_data.get('guest_count'))
            except forms.ValidationError as error:
                self.add_error('add_on_quantities', error)
            else:
                self.instance.add_on_quantities = quantities

        slug = cleaned_data.get('preferred_chef_slug')
        cuisine_name = cleaned_data.get('cuisine_type')
        if not slug or not cuisine_name:
            return cleaned_data

        try:
            chef = Chef.objects.select_related('cuisine').get(slug=slug)
        except Chef.DoesNotExist:
            self.add_error('preferred_chef_slug', forms.ValidationError('Unknown chef.', code='unknown_chef'))
            return cleaned_data

        if chef.cuisine.name.casefold() != cuisine_name.casefold():
            self.add_error(
                'preferred_chef_slug',
                forms.ValidationError('Choose a chef for the preferred cuisine.', code='cuisine_mismatch'),
            )
        else:
            self.instance.preferred_chef = chef
        return cleaned_data

    def json_field_errors(self):
        errors = {}
        for field in self.fields:
            if field not in self.data:
                continue

            value = self.data[field]
            expected_type = {'guest_count': int, 'add_on_quantities': dict}.get(field, str)
            if type(value) is not expected_type:
                errors[field] = ['invalid_type']
            elif isinstance(value, str) and re.search(r'[\ud800-\udfff]', value):
                errors[field] = ['invalid']
        return errors

    def error_codes(self):
        return {
            field: [error.code for error in errors]
            for field, errors in self.errors.as_data().items()
        }
# VA
