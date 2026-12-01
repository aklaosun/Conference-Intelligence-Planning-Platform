"""Apply the dated, curated review once without overwriting later user edits."""
import copy
import hashlib
import json
from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from conferences.change_service import edition_snapshot, record_verified_change
from conferences.models import ConferenceEdition, Deadline, RegistrationPrice
from conferences.planning_models import ActivityEvent


def serialized(value):
    return value.isoformat() if hasattr(value, 'isoformat') else value


class Command(BaseCommand):
    help = 'Apply the reviewed CAC manifest once, preserving provenance and subsequent user changes.'

    def add_arguments(self, parser):
        parser.add_argument('--manifest', type=Path,
            default=Path(settings.BASE_DIR).parent/'data/catalog-review-20261201.json')
        parser.add_argument('--dry-run', action='store_true')

    @transaction.atomic
    def handle(self, *args, **options):
        try:
            raw = options['manifest'].read_bytes()
            manifest = json.loads(raw)
            review_id = manifest['review_id']
            reviewed_at = datetime.fromisoformat(manifest['reviewed_at'].replace('Z', '+00:00'))
        except (OSError, ValueError, KeyError) as error:
            raise CommandError('The dated catalog-review manifest is missing or invalid.') from error
        digest = hashlib.sha256(raw).hexdigest()
        editions = list(ConferenceEdition.objects.select_for_update().select_related('conference'))
        counts = dict(applied=0, already_applied=0, skipped=0)
        for record in manifest['records']:
            matches = [edition for edition in editions if edition.year == record['year'] and any(
                source.get('sha256') == record['workbook_sha256'] and
                source.get('sheet') == record['sheet'] and source.get('row') == record['row']
                for source in edition.field_sources.get('legacy_imports', []))]
            if len(matches) != 1:
                counts['skipped'] += 1
                self.stdout.write(f"Row {record['row']}: missing or ambiguous source match; preserved.")
                continue
            edition = matches[0]
            previous = edition.field_sources.get('catalog_review', {})
            if previous.get('review_id') == review_id:
                if previous.get('manifest_sha256') != digest:
                    raise CommandError('An applied review ID has different contents; use a new dated review ID.')
                counts['already_applied'] += 1
                continue
            if previous or edition.conference.name != record['conference_name'] or any(
                serialized(getattr(edition, field)) != value for field, value in record['expected'].items()
            ):
                counts['skipped'] += 1
                self.stdout.write(f"Row {record['row']}: newer or different values found; preserved for manual review.")
                continue
            # Existing child rows on a newly reviewed record could be a teammate's work.
            # Never replace or silently add a competing set in that situation.
            if ((record.get('prices') and edition.registration_prices.exists()) or
                    (record.get('deadlines') and edition.deadlines.exists())):
                counts['skipped'] += 1
                self.stdout.write(f"Row {record['row']}: existing researched child rows preserved for manual review.")
                continue
            before = edition_snapshot(edition)
            original = {field: serialized(getattr(edition, field)) for field in record['expected']}
            for field, value in record['changes'].items():
                if field not in record['expected']:
                    raise CommandError('Reviewed field is not protected by an expected baseline.')
                model_field = edition._meta.get_field(field)
                setattr(edition, field, model_field.to_python(value))
            provenance = copy.deepcopy(edition.field_sources)
            provenance['catalog_review'] = {
                'review_id': review_id, 'manifest_sha256': digest,
                'reviewed_at': manifest['reviewed_at'], 'applied_at': timezone.now().isoformat(),
                'reviewer': manifest['reviewer'], 'outcome': record['outcome'],
                'checked_fields': record['verified_fields'], 'approval_status': 'previous_approval_retained' if record['expected']['verification_status']=='VERIFIED' else 'awaiting_staff_review', 'source_url': record['source_url'],
                'additional_sources': record.get('additional_sources', []), 'note': record['note'],
                'previous_values': original,
            }
            edition.field_sources = provenance
            edition.full_clean()
            edition.save()
            if record.get('display_name'):
                edition.conference.name = record['display_name']
                edition.conference.full_clean()
                edition.conference.save(update_fields=['name'])
            for price in record.get('prices', []):
                item = RegistrationPrice(edition=edition, **price)
                item.full_clean()
                item.save()
            for deadline in record.get('deadlines', []):
                item = Deadline(edition=edition, evidence='Primary-source date reviewed December 1, 2026.', **deadline)
                item.full_clean()
                item.save()
            record_verified_change(edition, before)
            ActivityEvent.objects.create(edition=edition, action='catalog_source_review',
                description=f"Source review {review_id}, workbook row {record['row']}: {record['outcome']}."[:255])
            counts['applied'] += 1
        if options['dry_run']:
            transaction.set_rollback(True)
        self.stdout.write(('Dry run: ' if options['dry_run'] else 'Catalog review: ')+json.dumps(counts))
