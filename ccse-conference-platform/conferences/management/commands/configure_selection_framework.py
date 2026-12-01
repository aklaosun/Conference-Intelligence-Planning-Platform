"""Load the supplied sponsor framework into centers that have no criteria."""
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction
from conferences.planning_models import SelectionCriterion


CRITERIA = [
    ('Center mission and research-area alignment', 30),
    ('Partnership or sponsored-research potential', 15),
    ('Student/faculty presentation and research opportunities', 20),
    ('Industry participation and networking value', 15),
    ('Cost and accessibility', 10),
    ('Prior CCSE attendance and outcomes', 10),
]
GUIDANCE = (
    'Rating scale: 0 No apparent value; 1 Limited value; 2 Moderate value; '
    '3 Strong value; 4 Exceptional value. '
    'Source: Criteria and Functional Requirements, section 14. '
    'Sponsor confirmation relayed by Jacob on November 2, 2026.'
)


class Command(BaseCommand):
    help = 'Configure the supplied six-category, 100-percent framework for CAC and CDSA.'

    @transaction.atomic
    def handle(self, *args, **options):
        for center in ('CAC', 'CDSA'):
            if SelectionCriterion.objects.filter(center=center).exists():
                self.stdout.write(f'{center}: existing criteria preserved.')
                continue
            SelectionCriterion.objects.bulk_create([
                SelectionCriterion(center=center, name=name, weight=Decimal(weight),
                                   description=GUIDANCE, approved=True)
                for name, weight in CRITERIA
            ])
            self.stdout.write(f'{center}: six supplied criteria configured, total weight 100%.')
