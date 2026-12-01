import React, {useState} from 'react';

export function CalendarExport() {
  const [scope, setScope] = useState('department');
  const [center, setCenter] = useState('');
  const query = new URLSearchParams({scope, center});
  return <section className="panel">
    <h2>Calendar and deadline exports</h2>
    <p>Import upcoming conferences, published deadlines, and open follow-ups into your calendar.</p>
    <div className="form-grid">
      <label className="field"><span>Calendar scope</span>
        <select value={scope} onChange={event => setScope(event.target.value)}>
          <option value="department">Department conferences</option>
          <option value="personal">My assigned conference plans</option>
        </select>
      </label>
      <label className="field"><span>Calendar center</span>
        <select value={center} onChange={event => setCenter(event.target.value)}>
          <option value="">All centers</option><option>CAC</option><option>CDSA</option><option>CCSE</option>
        </select>
      </label>
    </div>
    <div className="form-actions">
      <a className="button secondary" href={'/api/platform/calendar/?'+query}>Download calendar (.ics)</a>
      <a className="button secondary" href="/api/platform/deadlines/export/">Export deadlines CSV</a>
    </div>
    <p className="muted small">Calendar entries use all-day dates and include 7-day, 1-day, and day-of reminder requests. Your calendar application controls reminders after import. Check source timezones for exact cutoff times and download again after changes.</p>
  </section>;
}
