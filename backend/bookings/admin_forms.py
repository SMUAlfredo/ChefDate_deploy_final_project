from django import forms

from .input_validation import validate_add_ons
from .models import Booking, BookingStatus


class BookingAdminForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = '__all__'

    def clean(self):
        original_status = self.instance.status
        cleaned_data = super().clean()
        if (
            cleaned_data.get('status') == BookingStatus.CONFIRMED
            and not cleaned_data.get('assigned_chef')
            and (original_status != BookingStatus.CONFIRMED or 'assigned_chef' in self.changed_data)
            and 'assigned_chef' not in self.errors
        ):
            self.add_error('assigned_chef', 'Assign a chef before confirming this booking.')
        if 'guest_count' in self.changed_data and 'guest_count' in cleaned_data:
            try:
                validate_add_ons(self.instance.add_on_quantities, cleaned_data['guest_count'])
            except forms.ValidationError:
                self.add_error('guest_count', 'The guest count is too low for the requested add-ons.')
        return cleaned_data
