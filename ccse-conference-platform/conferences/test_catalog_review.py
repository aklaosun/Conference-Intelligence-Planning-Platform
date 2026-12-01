from io import StringIO
from pathlib import Path
from django.conf import settings
from django.core.management import call_command
from django.test import TestCase
from .models import Conference, ConferenceEdition, Deadline, RegistrationPrice
from .planning_models import ActivityEvent


class CatalogReviewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('loaddata', str(Path(settings.BASE_DIR).parent/'data/demo-catalog.json'), verbosity=0)

    def apply(self, **kwargs):
        output = StringIO()
        call_command('apply_catalog_review', stdout=output, **kwargs)
        return output.getvalue()

    def test_review_covers_all_rows_and_keeps_four_open_questions(self):
        original = ConferenceEdition.objects.get(pk=2).field_sources['legacy_imports']
        self.assertIn('"applied": 35', self.apply())
        self.assertEqual(Conference.objects.count(), 35)
        self.assertEqual(ConferenceEdition.objects.filter(verification_status='VERIFIED').count(), 1)
        self.assertEqual(ConferenceEdition.objects.filter(verification_status='NEEDS_REVIEW').count(), 34)
        quantum = ConferenceEdition.objects.get(pk=2)
        self.assertEqual(quantum.end_date.isoformat(), '2027-05-26')
        self.assertEqual(quantum.field_sources['legacy_imports'], original)
        self.assertIsNone(quantum.last_verified_at)
        self.assertEqual(quantum.field_sources['catalog_review']['approval_status'], 'awaiting_staff_review')
        self.assertEqual(sum(e.field_sources['catalog_review']['outcome']=='core_confirmed' for e in ConferenceEdition.objects.all()), 31)
        self.assertIn('Massachusetts', quantum.location)
        self.assertEqual(ConferenceEdition.objects.get(pk=14).start_date.isoformat(), '2026-04-18')
        self.assertEqual(ConferenceEdition.objects.get(pk=33).start_date.isoformat(), '2026-04-15')
        self.assertEqual(ConferenceEdition.objects.get(pk=31).start_date.isoformat(), '2026-02-27')

    def test_dry_run_is_read_only(self):
        self.assertIn('Dry run:', self.apply(dry_run=True))
        self.assertEqual(ConferenceEdition.objects.get(pk=2).end_date.isoformat(), '2027-05-27')
        self.assertFalse(ActivityEvent.objects.filter(action='catalog_source_review').exists())

    def test_restarts_do_not_duplicate_or_overwrite_later_edits(self):
        self.apply()
        row = ConferenceEdition.objects.get(pk=2)
        row.location = 'Later coordinator correction'
        row.save()
        before = (Deadline.objects.count(), RegistrationPrice.objects.count(), ActivityEvent.objects.count())
        self.assertIn('"already_applied": 35', self.apply())
        row.refresh_from_db()
        self.assertEqual(row.location, 'Later coordinator correction')
        self.assertEqual(before, (Deadline.objects.count(), RegistrationPrice.objects.count(), ActivityEvent.objects.count()))

    def test_conflicting_baseline_is_preserved(self):
        row = ConferenceEdition.objects.get(pk=2)
        row.location = 'Team reviewed venue'
        row.save()
        self.assertIn('"skipped": 1', self.apply())
        row.refresh_from_db()
        self.assertEqual(row.location, 'Team reviewed venue')
        self.assertNotIn('catalog_review', row.field_sources)

    def test_scoped_deadlines_and_usd_fees_do_not_modify_existing_eur_rows(self):
        before = list(RegistrationPrice.objects.filter(edition_id=1).values_list('category','amount','currency'))
        self.apply()
        self.assertEqual(before, list(RegistrationPrice.objects.filter(edition_id=1).values_list('category','amount','currency')))
        self.assertEqual(RegistrationPrice.objects.filter(edition_id=7,currency='USD').count(), 8)
        self.assertEqual(Deadline.objects.filter(edition_id=7).count(), 6)
        deadline = Deadline.objects.get(edition_id=7,type='work_in_progress_submission')
        self.assertEqual(deadline.date.isoformat(), '2026-12-02')
        self.assertEqual(deadline.timezone, 'AoE')
        self.assertIsNone(Deadline.objects.get(edition_id=15).timezone)

    def test_existing_child_research_is_preserved(self):
        Deadline.objects.create(edition_id=7,type='reviewed_by_teammate',date='2027-01-01')
        self.assertIn('"skipped": 1', self.apply())
        self.assertEqual(Deadline.objects.filter(edition_id=7).count(), 1)
