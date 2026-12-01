from django.core.exceptions import ValidationError


def read_simulate_payment(data, booking_fields):
    # Validate the simulation flag and restrict simulated checkout to booking fields.
    simulate_payment = data.get('simulate_payment', False)
    if type(simulate_payment) is not bool:
        raise ValidationError('Use a JSON boolean to request simulated payment.', code='invalid_type')

    if simulate_payment and data.keys() - booking_fields - {'add_on_slugs', 'simulate_payment'}:
        raise ValidationError('Submit only booking details and selections.', code='unexpected_fields')

    return simulate_payment
# VA
