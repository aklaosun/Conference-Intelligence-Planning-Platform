"""Publish alerts when reviewed conference facts change."""
from .models import VerificationStatus
from .planning_models import ActivityEvent


def edition_snapshot(edition):
    if edition is None:
        return None
    return {
        'verified': edition.verification_status == VerificationStatus.VERIFIED,
        'dates': (edition.start_date, edition.end_date, edition.start_time, edition.timezone),
        'venue': edition.location,
        'deadlines': list(edition.deadlines.filter(is_active=True).order_by('type', 'date', 'pk')
                          .values_list('type', 'date', 'time', 'timezone')),
        'registration fees': list(edition.registration_prices.filter(is_active=True)
                                  .order_by('category', 'rate_type', 'currency', 'pk')
                                  .values_list('category', 'rate_type', 'amount', 'currency')),
    }


def record_verified_change(edition, before, user=None):
    after = edition_snapshot(edition)
    if not before or not before['verified'] or not after['verified']:
        return
    changed = [field for field in ('dates', 'venue', 'deadlines', 'registration fees')
               if before[field] != after[field]]
    if changed:
        ActivityEvent.objects.create(
            user=user, edition=edition, action='verified_information_changed',
            description=f'Verified {", ".join(changed)} changed for {edition}.'[:255],
        )
