import React, {useState} from 'react';

type Row = Record<string, any>;
type Props = {api: (path: string, method?: string, body?: any) => Promise<any>};

export function Discovery({api}: Props) {
  const [source, setSource] = useState('');
  const [query, setQuery] = useState('');
  const [domains, setDomains] = useState('');
  const [data, setData] = useState<Row | null>(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  async function discover(event: React.FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError('');
    setData(null);
    try {
      setData(await api('discovery/', 'POST', {
        source_url: source, query,
        allowed_hosts: domains.split(/[\s,]+/).filter(Boolean),
      }));
    } catch (failure: any) {
      setError(failure.message);
    } finally {
      setBusy(false);
    }
  }
  return <>
    <header className="page-head"><div><h1>Discover conference sources</h1>
      <p>Find links on an organizer or directory page using your themes and allowed domains.</p>
    </div></header>
    {error && <div className="error" role="alert">{error}</div>}
    <section className="panel">
      <form onSubmit={discover}>
        <label className="field"><span>Organizer or directory URL</span>
          <input type="url" value={source} onChange={event => setSource(event.target.value)} required />
        </label>
        <label className="field"><span>Themes or search terms</span>
          <input value={query} maxLength={200} onChange={event => setQuery(event.target.value)} required />
        </label>
        <label className="field"><span>Allowed domains</span>
          <textarea value={domains} onChange={event => setDomains(event.target.value)}
            placeholder="Leave blank to use the source page’s domain" />
        </label>
        <p className="muted small">Separate exact domains with commas or new lines. Each search reads one page and returns up to ten unverified links. Select a link to start a separate AI research request.</p>
        <button className="primary" disabled={busy}>{busy ? 'Finding sources…' : 'Find conference links'}</button>
      </form>
    </section>
    {data && <section className="panel" aria-live="polite">
      <h2>Suggested sources</h2>
      <p>Source page <a href={data.source_url} target="_blank" rel="noreferrer">{data.source_url}</a></p>
      {!data.results.length && <p>No matching links were found within these search boundaries.</p>}
      {data.results.map((result: Row) => <article className="detail-row" key={result.url}>
        <div><strong>{result.title}</strong><small>{result.url}</small>
          <small>Matched {result.matched_terms.join(', ')}. Awaiting source review.</small></div>
        <a className="button secondary" href={'#/research?url='+encodeURIComponent(result.url)}>Research this source</a>
      </article>)}
    </section>}
  </>;
}
