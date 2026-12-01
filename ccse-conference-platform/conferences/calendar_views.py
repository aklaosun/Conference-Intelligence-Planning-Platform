"""Authenticated calendar and deadline exports for personal and center planning."""
import csv
from datetime import timedelta
from io import StringIO
from django.http import HttpResponse
from django.utils import timezone
from django.views.decorators.http import require_GET
from .models import ConferenceEdition, Deadline
from .planning_models import OutcomeReport
from .platform_api import api, error
from .reporting import safe_cell


def deadline_csv():
    output = StringIO(newline='')
    writer = csv.writer(output)
    writer.writerow(['Conference', 'Year', 'Centers', 'Deadline', 'Date', 'Days remaining',
                     'Source timezone', 'Source URL', 'Plan owner'])
    today = timezone.localdate()
    deadlines = Deadline.objects.filter(is_active=True).select_related(
        'edition__conference', 'edition__plan__owner').prefetch_related('edition__conference__centers')
    for deadline in deadlines.order_by('date', 'pk'):
        edition = deadline.edition
        plan = getattr(edition, 'plan', None)
        owner = ''
        if plan and plan.owner:
            owner = plan.owner.get_full_name() or plan.owner.username
        writer.writerow([safe_cell(value) for value in [edition.conference.name, edition.year,
            ', '.join(edition.conference.center_codes), deadline.type, deadline.date,
            (deadline.date-today).days, deadline.timezone or '', deadline.source_url or '', owner]])
    return output.getvalue()


@api
@require_GET
def export_deadlines(request):
    response = HttpResponse(deadline_csv(), content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="conference-deadlines.csv"'
    return response


def calendar_text(value):
    return str(value or '').replace('\\', '\\\\').replace('\r\n', '\n').replace('\r', '\n')\
        .replace('\n', '\\n').replace(';', '\\;').replace(',', '\\,')


def fold_line(value):
    lines = []
    current = ''
    for character in value:
        if len((current+character).encode('utf-8')) > 75:
            lines.append(current)
            current = ' '
        current += character
    lines.append(current)
    return '\r\n'.join(lines)


@api
@require_GET
def export_calendar(request):
    center = request.GET.get('center', '').upper()
    scope = request.GET.get('scope', 'department')
    if center not in ('', 'CAC', 'CDSA', 'CCSE') or scope not in ('personal', 'department'):
        return error('Choose a supported center and personal or department calendar.')
    today = timezone.localdate()
    editions = ConferenceEdition.objects.select_related('conference')
    if center:
        editions = editions.filter(conference__centers__code=center)
    if scope == 'personal':
        editions = editions.filter(plan__owner=request.user)
    lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//CCSE//Conference Workspace//EN',
             'CALSCALE:GREGORIAN', 'METHOD:PUBLISH']
    stamp = timezone.now().strftime('%Y%m%dT%H%M%SZ')

    def event(uid, title, day, description, source='', finish=None, alarms=False):
        lines.extend(['BEGIN:VEVENT', f'UID:{uid}@ccse-conference-workspace', f'DTSTAMP:{stamp}',
            f'DTSTART;VALUE=DATE:{day:%Y%m%d}',
            f'DTEND;VALUE=DATE:{(finish or day)+timedelta(days=1):%Y%m%d}',
            'SUMMARY:'+calendar_text(title), 'DESCRIPTION:'+calendar_text(description)])
        if source:
            lines.append('URL:'+str(source).replace('\r', '').replace('\n', ''))
        if alarms:
            for trigger in ('-P7D', '-P1D', 'P0D'):
                lines.extend(['BEGIN:VALARM', f'TRIGGER:{trigger}', 'ACTION:DISPLAY',
                              'DESCRIPTION:'+calendar_text(title), 'END:VALARM'])
        lines.append('END:VEVENT')

    for edition in editions.filter(start_date__gte=today).order_by('start_date', 'pk'):
        finish = max(edition.start_date, edition.end_date or edition.start_date)
        event(f'edition-{edition.pk}', str(edition), edition.start_date,
              edition.location or 'Location not published.', edition.source_url or '', finish=finish)
    for deadline in Deadline.objects.filter(edition__in=editions, is_active=True, date__gte=today)\
            .select_related('edition__conference').order_by('date', 'pk'):
        event(f'deadline-{deadline.pk}', f'{deadline.type.replace("_", " ")} — {deadline.edition}',
              deadline.date, 'Calendar-date reminder. Check the source for the exact cutoff. '
              f'Source time: {deadline.time or "not published"}. '
              f'Source timezone: {deadline.timezone or "not published"}.',
              deadline.source_url or '', alarms=True)
    for report in OutcomeReport.objects.filter(edition__in=editions, follow_up_completed=False,
            follow_up_date__gte=today).select_related('edition__conference').order_by('follow_up_date', 'pk'):
        event(f'follow-up-{report.pk}', f'Follow-up — {report.edition}', report.follow_up_date, report.follow_up)
    lines.append('END:VCALENDAR')
    response = HttpResponse('\r\n'.join(fold_line(line) for line in lines)+'\r\n',
                            content_type='text/calendar; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="ccse-{scope}-calendar.ics"'
    return response
