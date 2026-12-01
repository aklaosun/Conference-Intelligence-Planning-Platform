"""One-page, allowlisted source discovery before human-triggered extraction."""
import re
from requests import RequestException
from urllib.parse import urlsplit
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .extraction_service import fetch_conference_page
from .ai_service import ExtractionError
from .platform_api import api, body, error


@api
@require_POST
def discover(request):
    if not request.user.has_perm('conferences.add_extractioncandidate'):
        return error('Contributor or coordinator access is required.', 403)
    data = body(request)
    source = data.get('source_url', '')
    query = data.get('query', '')
    hosts = data.get('allowed_hosts', [])
    if not isinstance(source, str) or not isinstance(query, str) or not query.strip() or len(query) > 200:
        return error('Enter a source-page URL and up to 200 characters of themes or search terms.')
    if not isinstance(hosts, list) or len(hosts) > 10 or any(not isinstance(host, str) for host in hosts):
        return error('Use at most ten exact allowed domains.')
    allowed = {host.strip().lower() for host in hosts if host.strip()}
    if any(not re.fullmatch(r'[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?', host) for host in allowed):
        return error('Allowed domains must be exact hostnames, without protocols, paths, or wildcards.')
    try:
        page = fetch_conference_page(source)
    except (ExtractionError, ValueError, RequestException):
        return error('The source page could not be retrieved safely. Choose a public HTML page.', 422)
    if not allowed:
        allowed = {urlsplit(page['source_url']).hostname}
    terms = list(dict.fromkeys(re.findall(r'[\w-]+', query.casefold())))[:10]
    if not terms:
        return error('Enter at least one search term.')
    results = []
    seen = set()
    for link in page.get('links', []):
        parsed = urlsplit(link['url'])
        if parsed.scheme not in ('http', 'https') or parsed.hostname not in allowed or parsed.username or parsed.password:
            continue
        url = link['url'].split('#', 1)[0]
        if url == page['source_url'].split('#', 1)[0] or url in seen:
            continue
        matched = [term for term in terms if term in (link['text']+' '+url).casefold()]
        if matched:
            seen.add(url)
            results.append({'url': url, 'title': link['text'] or url, 'matched_terms': matched,
                            'source_url': page['source_url'], 'verified': False})
    results.sort(key=lambda item: (-len(item['matched_terms']), item['url']))
    return JsonResponse({'results': results[:10], 'source_url': page['source_url'],
        'retrieved_at': page['retrieved_at'], 'allowed_hosts': sorted(allowed),
        'pages_fetched': 1, 'links_examined': len(page.get('links', []))})
