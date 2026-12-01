import json
from datetime import timedelta
from io import StringIO
from unittest.mock import patch

from django.contrib.auth.models import User, Group
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone
from requests import RequestException

from .alert_service import alert_feed, AlertReadState
from .calendar_views import fold_line
from .change_service import edition_snapshot, record_verified_change
from .models import Conference, ConferenceEdition, Deadline, VerificationStatus
from .planning_models import ConferencePlan, PlanningStage, SelectionCriterion, CriterionRating, evaluation_scores


class FinalRequirementsTests(TestCase):
    def setUp(self):
        call_command('setup_platform', stdout=StringIO())
        self.user = User.objects.create_user('reviewer')
        self.user.groups.add(Group.objects.get(name='Coordinators'))
        self.client.force_login(self.user)
        self.conference = Conference.objects.create(name='Research symposium')
        self.conference.add_centers('CAC')
        self.today = timezone.localdate()
        self.edition = ConferenceEdition.objects.create(conference=self.conference,
            year=self.today.year+1, start_date=self.today+timedelta(days=30))

    def test_deadline_read_state_renews_at_priority_and_final_stages(self):
        due = self.today+timedelta(days=7)
        Deadline.objects.create(edition=self.edition, type='registration', date=due)
        keys = []
        for elapsed, level in [(0, 'advance'), (6, 'priority'), (7, 'final')]:
            with patch('conferences.alert_service.timezone.localdate', return_value=self.today+timedelta(days=elapsed)):
                item = alert_feed(self.user)['results'][0]
            self.assertEqual(item['notification_level'], level)
            self.assertFalse(item['read'])
            keys.append(item['key'])
            AlertReadState.objects.create(user=self.user, key=item['key'])
        self.assertEqual(len(set(keys)), 3)

    def test_verified_change_alert_requires_previously_verified_record(self):
        before = edition_snapshot(self.edition)
        self.edition.location = 'New venue'
        self.edition.save()
        record_verified_change(self.edition, before, self.user)
        self.assertEqual(alert_feed(self.user)['total'], 0)
        self.edition.verification_status = VerificationStatus.VERIFIED
        self.edition.save()
        before = edition_snapshot(self.edition)
        self.edition.location = 'Reviewed venue'
        self.edition.save()
        record_verified_change(self.edition, before, self.user)
        changes = alert_feed(self.user)['results']
        self.assertEqual(len(changes), 1)
        self.assertEqual(changes[0]['kind'], 'change')
        self.assertIn('venue', changes[0]['message'])

    def test_framework_seed_preserves_existing_criteria_and_has_document_weights(self):
        call_command('configure_selection_framework', stdout=StringIO())
        call_command('configure_selection_framework', stdout=StringIO())
        self.assertEqual(SelectionCriterion.objects.count(), 12)
        self.assertEqual(sorted(SelectionCriterion.objects.filter(center='CAC').values_list('weight', flat=True)),
                         [10, 10, 15, 15, 20, 30])
        criterion = SelectionCriterion.objects.filter(center='CAC').first()
        criterion.description = 'Reviewed local guidance'
        criterion.save()
        call_command('configure_selection_framework', stdout=StringIO())
        criterion.refresh_from_db()
        self.assertEqual(criterion.description, 'Reviewed local guidance')

    def test_zero_and_four_are_valid_and_five_is_rejected(self):
        criterion = SelectionCriterion.objects.create(center='CAC', name='Mission', weight=100, approved=True)
        rating = CriterionRating.objects.create(edition=self.edition, criterion=criterion, rating=0, rationale='No alignment', updated_by=self.user)
        rating.full_clean()
        self.assertEqual(evaluation_scores(self.edition)[0]['score'], 0)
        rating.rating = 4
        rating.save()
        self.assertEqual(evaluation_scores(self.edition)[0]['score'], 100)
        rating.rating = 5
        with self.assertRaises(ValidationError):
            rating.full_clean()

    def test_calendar_scopes_sources_and_three_reminders(self):
        Deadline.objects.create(edition=self.edition, type='registration', date=self.today+timedelta(days=5),
                                timezone='AoE', source_url='https://example.org/register')
        personal = '/api/platform/calendar/?scope=personal'
        self.assertNotIn('BEGIN:VEVENT', self.client.get(personal).content.decode())
        ConferencePlan.objects.create(edition=self.edition, owner=self.user,
                                      stage=PlanningStage.objects.get(code='identified'))
        text = self.client.get(personal).content.decode()
        self.assertEqual(text.count('BEGIN:VEVENT'), 2)
        self.assertEqual(text.count('BEGIN:VALARM'), 3)
        self.assertIn('Source timezone: AoE', text.replace('\r\n ', ''))
        self.assertIn('TRIGGER:-P7D', text)
        self.assertIn('TRIGGER:-P1D', text)
        self.assertIn('TRIGGER:P0D', text)
        self.assertNotIn('BEGIN:VEVENT', self.client.get('/api/platform/calendar/?center=CDSA').content.decode())
        self.assertEqual(self.client.get('/api/platform/calendar/?scope=invalid').status_code, 400)
        self.client.logout()
        self.assertEqual(self.client.get(personal).status_code, 401)

    def test_calendar_folding_keeps_unicode_and_75_byte_limit(self):
        original = 'SUMMARY:'+('研究 café, ' * 40)
        folded = fold_line(original)
        self.assertTrue(all(len(line.encode('utf-8')) <= 75 for line in folded.split('\r\n')))
        self.assertEqual(folded.replace('\r\n ', ''), original)

    def test_deadline_csv_has_countdown_timezone_and_formula_protection(self):
        self.conference.name = '=UNTRUSTED()'
        self.conference.save()
        Deadline.objects.create(edition=self.edition, type='registration', date=self.today+timedelta(days=3), timezone='AoE')
        text = self.client.get('/api/platform/deadlines/export/').content.decode()
        self.assertIn('Days remaining', text)
        self.assertIn("'=UNTRUSTED()", text)
        self.assertIn(',3,AoE,', text)

    def discover(self, **changes):
        data = {'source_url': 'https://example.org/index', 'query': 'robotics', 'allowed_hosts': []}
        data.update(changes)
        return self.client.post('/api/platform/discovery/', json.dumps(data), content_type='application/json')

    @patch('conferences.discovery_views.fetch_conference_page')
    def test_discovery_is_one_page_bounded_and_allowlisted(self, fetch):
        fetch.return_value = {'source_url': 'https://example.org/index', 'retrieved_at': '2026-12-01', 'links':
            [{'url': f'https://example.org/robotics/{i}', 'text': 'Robotics event'} for i in range(20)]+
            [{'url': 'https://other.org/robotics', 'text': 'Robotics event'}]}
        result = self.discover().json()
        fetch.assert_called_once_with('https://example.org/index')
        self.assertEqual(len(result['results']), 10)
        self.assertEqual(result['pages_fetched'], 1)
        self.assertTrue(all(row['verified'] is False for row in result['results']))
        self.assertTrue(all(row['url'].startswith('https://example.org/') for row in result['results']))

    @patch('conferences.discovery_views.fetch_conference_page', side_effect=RequestException('Private diagnostic'))
    def test_discovery_network_errors_are_safe_and_role_protected(self, fetch):
        response = self.discover()
        self.assertEqual(response.status_code, 422)
        self.assertNotIn('Private diagnostic', response.content.decode())
        self.assertEqual(self.discover(allowed_hosts=['*.example.org']).status_code, 400)
        viewer = User.objects.create_user('reader')
        viewer.groups.add(Group.objects.get(name='Viewers'))
        self.client.force_login(viewer)
        self.assertEqual(self.discover().status_code, 403)

    def test_rating_scale_migration_preserves_order_and_is_reversible(self):
        from importlib import import_module
        from django.apps import apps
        migration = import_module('conferences.migrations.0009_sponsor_rating_scale')
        criterion = SelectionCriterion.objects.create(center='CAC', name='Migration example')
        row = CriterionRating.objects.create(edition=self.edition, criterion=criterion, rating=5, rationale='Old maximum')
        migration.to_sponsor_scale(apps, None)
        row.refresh_from_db()
        self.assertEqual(row.rating, 4)
        migration.to_previous_scale(apps, None)
        row.refresh_from_db()
        self.assertEqual(row.rating, 5)
