"""Build the standalone Tractable Network page from anchored local times."""
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import json
import base64
from html import escape

ROOT = Path(__file__).resolve().parent
YEAR = 2027
CYCLE = ('A', 'B', 'C', 'B')
ZONES = (
    ('la', 'Los Angeles', 'America/Los_Angeles'),
    ('az', 'Phoenix', 'America/Phoenix'),
    ('mt', 'Salt Lake City', 'America/Denver'),
    ('ct', 'Chicago', 'America/Chicago'),
    ('ny', 'New York', 'America/New_York'),
    ('br', 'São Paulo', 'America/Sao_Paulo'),
    ('uk', 'London', 'Europe/London'),
    ('eu', 'Berlin', 'Europe/Berlin'),
    ('in', 'India', 'Asia/Kolkata'),
    ('sg', 'Singapore', 'Asia/Singapore'),
)
REGIONS = {'uk': 'UK', 'eu': 'Germany', 'sg': 'Singapore', 'in': 'India', 'la': 'US West', 'mt': 'US Mountain', 'az': 'US Arizona', 'ct': 'US Central', 'ny': 'US East', 'br': 'Brazil'}
ANCHORS = {'A': ('Europe/Berlin', 9), 'B': ('America/Los_Angeles', 8), 'C': ('America/Los_Angeles', 17)}
PRESENTATIONS = {}


def start_time(year, month, day, slot):
    zone, hour = ANCHORS[slot]
    return datetime(year, month, day, hour, tzinfo=ZoneInfo(zone))


def build():
    rows, schedule = [], []
    for month in range(1, 13):
        day = 1 + (3 - datetime(YEAR, month, 1).weekday()) % 7 + 7
        slot = CYCLE[(month - 1) % 4]
        start = start_time(YEAR, month, day, slot)
        la = start.astimezone(ZoneInfo('America/Los_Angeles'))
        assert la.weekday() == 3 and 8 <= la.day <= 14
        presentation = PRESENTATIONS.get(month, {})
        lab, topic = presentation.get('lab', ''), presentation.get('topic', '')
        event = {'slot': slot, 'start': start.astimezone(timezone.utc).isoformat(), 'anchor_zone': ANCHORS[slot][0], 'anchor_local': start.isoformat(), 'la_date': la.date().isoformat(), 'lab': lab or None, 'topic': topic or None, 'times': {}}
        cells = []
        for key, city, zone in ZONES:
            local = start.astimezone(ZoneInfo(zone))
            following = local.date() > la.date()
            work_hours = local.weekday() < 5 and 8 * 60 <= local.hour * 60 + local.minute <= 17 * 60
            label = local.strftime('%H:%M')
            date_label = local.strftime('%A, %B ') + str(local.day)
            text = f'<time datetime="{local.isoformat()}" aria-label="{label}, {date_label}, {city}">{label}</time>'
            if work_hours:
                text = '<strong>' + text + '</strong>'
            short_date = local.strftime('%a, %b ') + str(local.day)
            hidden = '' if key == 'la' else ' hidden'
            cells.append(f'<td data-zone="{key}" data-date="{local.date().isoformat()}" data-date-label="{short_date}"{hidden}>{text}</td>')
            event['times'][key] = {'date': local.date().isoformat(), 'time': label, 'work_hours': work_hours, 'next_day': following}
        presentation_text = f'<span class="lab">{escape(lab or "Lab to be announced")}</span><span class="topic">{escape(topic or "Topic to be announced")}</span>' if lab or topic else 'To be announced'
        presentation_cell = f'<td class="presentation" data-lab="{escape(lab, quote=True)}" data-topic="{escape(topic, quote=True)}">{presentation_text}</td>'
        rows.append(f'<tr data-start="{event["start"]}"><th scope="row"><time datetime="{la.date().isoformat()}">{la.strftime("%a, %b")} {la.day}</time></th>{"".join(cells)}{presentation_cell}</tr>')
        schedule.append(event)

    template = '''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Tractable Network is a monthly gathering for the probabilistic circuits community, with lab presentations and informal conversations.">
  <meta name="theme-color" content="#ffffff">
  <title>Tractable Network</title>
  <link rel="icon" type="image/png" href="__LOGO__">
  <style>
    :root { color-scheme:light; --paper:#fff; --ink:#243447; --heading:#12273b; --muted:#596779; --line:#e1e6eb; --link:#225f94; }
    * { box-sizing:border-box; }
    body { margin:0; background:var(--paper); color:var(--ink); font:1.0625rem/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; -webkit-font-smoothing:antialiased; }
    main { width:min(48rem, calc(100% - 4rem)); margin:4.25rem auto; }
    .brand { display:flex; align-items:center; gap:.85rem; margin-bottom:1rem; }
    .brand img { width:4rem; height:4rem; object-fit:contain; flex:0 0 auto; }
    h1 { margin:0; color:var(--heading); font:400 clamp(2rem,4vw,2.75rem)/1.15 "Palatino Linotype",Palatino,Georgia,serif; letter-spacing:-.025em; }
    p { margin:0; }
    .intro { max-width:46rem; }
    .join { display:flex; justify-content:center; margin-top:1.1rem; font-size:.9375rem; }
    .join a { display:inline-flex; align-items:center; justify-content:center; min-height:44px; padding:.65rem 1.35rem; border:1px solid var(--heading); border-radius:999px; background:var(--heading); color:#fff; font-weight:500; text-decoration:none; transition:background-color 150ms ease, transform 150ms cubic-bezier(.23,1,.32,1); }
    .join a:active { transform:scale(.98); }
    .subscriptions { display:flex; flex-wrap:wrap; justify-content:center; gap:0 1.35rem; margin-top:.35rem; font-size:.9375rem; }
    .subscriptions a { display:inline-flex; align-items:center; min-height:44px; }
    a { color:var(--link); text-underline-offset:.2em; text-decoration-thickness:1px; }
    a:focus-visible, select:focus-visible { outline:2px solid var(--link); outline-offset:4px; }
    section { margin-top:2.5rem; }
    h2 { margin:0 0 .5rem; color:var(--heading); font-size:1.25rem; font-weight:600; line-height:1.4; }
    h2 span { color:var(--muted); font-size:1rem; font-weight:400; }
    .timing { margin-bottom:1.1rem; font-size:.9375rem; }
    .next-time { font-size:1.25rem; color:var(--heading); font-weight:600; font-variant-numeric:tabular-nums; }
    .next-city { margin-top:.15rem; color:var(--muted); font-size:.9375rem; }
    .next-presentation { margin-top:.65rem; }
    .next-topic { color:var(--muted); }
    .next-heading { display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:1rem; margin-bottom:1.25rem; }
    .next-heading h2 { margin:0; }
    .timezone-control { display:flex; align-items:center; gap:.65rem; }
    .timezone-control label { color:var(--muted); font-size:.875rem; white-space:nowrap; }
    .select-wrap { position:relative; }
    .select-wrap::after { content:""; position:absolute; width:6px; height:6px; right:.85rem; top:50%; border-right:1.5px solid var(--muted); border-bottom:1.5px solid var(--muted); transform:translateY(-65%) rotate(45deg); pointer-events:none; }
    .timezone-control select { appearance:none; min-height:44px; min-width:10.5rem; padding:.55rem 2rem .55rem .85rem; border:1px solid #cbd3dc; border-radius:8px; background:var(--paper); color:var(--heading); font:inherit; font-size:.9375rem; line-height:1.4; cursor:pointer; }
    .timezone-control select option { background:var(--paper); color:var(--ink); }
    [hidden] { display:none !important; }
    table { width:100%; table-layout:fixed; border-collapse:collapse; text-align:left; font-size:1rem; font-variant-numeric:tabular-nums; line-height:1.4; }
    caption { position:absolute; width:1px; height:1px; padding:0; overflow:hidden; clip-path:inset(50%); }
    th,td { padding:.7rem .6rem; white-space:nowrap; }
    th:first-child,td:first-child { padding-left:0; }
    th:last-child,td:last-child { padding-right:0; }
    thead th { border-bottom:1px solid #b9c4cf; padding-top:0; padding-bottom:.8rem; font-size:.875rem; font-weight:500; color:var(--muted); white-space:normal; }
    thead th:first-child { width:30%; }
    thead th:nth-child(2) { width:29%; }
    .presentation { white-space:normal; overflow-wrap:anywhere; }
    .presentation .lab, .presentation .topic { display:block; }
    .presentation .lab { color:var(--ink); }
    .presentation .topic { margin-top:.2rem; font-size:.875rem; }
    tbody tr { border-bottom:1px solid var(--line); }
    tbody th { font-weight:400; }
    td { color:var(--muted); }
    strong { color:var(--heading); font-weight:700; }
    .note { margin-top:.85rem; font-size:.875rem; color:var(--muted); }
    .note + .note { margin-top:.25rem; }
    .community-note { margin-top:1.8rem; font-size:.9375rem; }
    .organizers { margin-top:1.8rem; font-size:.9375rem; }
    @media (hover:hover) and (pointer:fine) { a:hover { color:#153f65; text-decoration-thickness:2px; } .join a:hover { background:var(--link); border-color:var(--link); color:#fff; } .timezone-control select:hover { border-color:var(--muted); } }
    @media (prefers-reduced-motion:reduce) { .join a { transition:none; } .join a:active { transform:none; } }
    @media (max-width:700px) {
      main { width:calc(100% - 2.5rem); margin:2.5rem auto; }
      section { margin-top:2rem; }
      .brand img { width:3rem; height:3rem; }
      .organizers { line-height:1.8; }
    }
    @media (max-width:480px) {
      .next-heading { align-items:flex-start; gap:.8rem; }
      .timezone-control { width:100%; justify-content:space-between; }
      .select-wrap { flex:1; max-width:13rem; }
      .timezone-control select { width:100%; min-width:0; }
      table { font-size:.875rem; }
      th,td { padding-left:.35rem; padding-right:.35rem; }
      thead th:first-child { width:35%; }
      thead th:nth-child(2) { width:25%; }
    }
    @media print { main { width:100%; margin:0; } .timezone-control { display:none; } }
  </style>
</head>
<body>
  <main>
    <div class="brand"><img src="__LOGO__" alt="" width="56" height="56"><h1>Tractable Network</h1></div>
    <p class="intro">A monthly gathering for the probabilistic circuits community, with a lab presentation followed by informal conversation on <a href="https://www.gather.town/">Gather Town</a>.</p>
    <p class="join"><a href="https://join.slack.com/t/tractablenetworkgroup/shared_invite/zt-4j9poc3wi-92u0CEvZawg51Q_SV5IzpQ">Join us on Slack</a></p>
    <p class="subscriptions"><a href="https://calendar.google.com/calendar?cid=ZWNlODMxZjQxZjFiMDcxNTg3NjFhNDU1NWFlY2U1ZmI5YWU3YTA2MWRhY2NlZDMwZDM1NDIxMDhhM2Y1YjJlY0Bncm91cC5jYWxlbmRhci5nb29nbGUuY29t">Subscribe to Google Calendar</a><a href="https://groups.google.com/g/tractablenetwork">Email announcements</a></p>
    <section aria-labelledby="next-title">
      <div class="next-heading">
        <h2 id="next-title">Next talk <span>(tentative)</span></h2>
        <div class="timezone-control"><label for="time-zone">Time zone</label><div class="select-wrap"><select id="time-zone" aria-controls="next-details full-schedule">__OPTIONS__</select></div></div>
      </div>
      <div id="next-details" aria-live="polite">
        <p class="next-time"><time id="next-date" datetime="__FIRST_START__">__FIRST_DATE__</time></p>
        <p class="next-city" id="next-city">Los Angeles</p>
        <p class="next-presentation" id="next-lab">Lab and topic to be announced.</p>
        <p class="next-topic" id="next-topic" hidden></p>
      </div>
      <p id="no-next-talk" hidden>More talks to be announced.</p>
    </section>
    <section aria-labelledby="schedule-title">
      <h2 id="schedule-title">2027 schedule <span>(tentative)</span></h2>
      <p class="timing">Second Thursday of each month in Los Angeles.</p>
      <div class="table-wrap">
        <table id="full-schedule">
          <caption id="schedule-caption">Tentative 2027 Tractable Network gatherings. Dates and times in Los Angeles.</caption>
          <thead><tr><th scope="col">Local date</th><th scope="col" id="time-heading" aria-live="polite">Time in Los Angeles</th><th scope="col">Lab / topic</th></tr></thead>
          <tbody>__ROWS__</tbody>
        </table>
      </div>
      <p class="note" id="table-note">Dates and times are local to your selection, with daylight saving included. <strong>Bold</strong> = 08:00–17:00.</p>
      <p class="note">The four-session cycle repeats: 09:00 Berlin, 08:00 LA, 17:00 LA, then 08:00 LA.</p>
    </section>
    <p class="community-note">To encourage open discussion, presentations and social sessions will not be recorded. We follow the <a href="https://www.chathamhouse.org/about-us/chatham-house-rule">Chatham House Rule</a>: information may be used, but “neither the identity nor the affiliation of the speaker(s), nor that of any other participant, may be revealed.”</p>
    <p class="organizers">Organized by <a href="https://zoeshao0425.github.io/">Zilei Shao</a> (UCLA) and <a href="https://benjiewang.com/">Benjie Wang</a> (University of Utah).</p>
  </main>
  <script>
    (() => {
      const cities = __CITIES__;
      const zoneSelect = document.getElementById('time-zone');
      const rows = Array.from(document.querySelectorAll('tbody tr'));
      function updateNextTalk(key) {
        const upcoming = rows.find(row => Date.parse(row.dataset.start) >= Date.now());
        document.getElementById('next-details').hidden = !upcoming;
        document.getElementById('no-next-talk').hidden = Boolean(upcoming);
        if (!upcoming) return;
        const cell = upcoming.querySelector('td[data-zone="' + key + '"]');
        const time = cell.querySelector('time');
        const nextDate = document.getElementById('next-date');
        nextDate.dateTime = time.dateTime;
        nextDate.textContent = cell.dataset.dateLabel + ' · ' + time.textContent;
        document.getElementById('next-city').textContent = cities[key];
        const presentation = upcoming.querySelector('.presentation');
        const lab = presentation.dataset.lab;
        const topic = presentation.dataset.topic;
        document.getElementById('next-lab').textContent = lab || (topic ? 'Lab to be announced.' : 'Lab and topic to be announced.');
        document.getElementById('next-topic').textContent = topic || (lab ? 'Topic to be announced.' : '');
        document.getElementById('next-topic').hidden = !lab && !topic;
      }
      function selectZone(key) {
        if (!Object.hasOwn(cities, key)) return;
        zoneSelect.value = key;
        rows.forEach(row => {
          row.querySelectorAll('td[data-zone]').forEach(cell => { cell.hidden = cell.dataset.zone !== key; });
          const cell = row.querySelector('td[data-zone]:not([hidden])');
          const date = row.querySelector('th time');
          date.dateTime = cell.dataset.date;
          date.textContent = cell.dataset.dateLabel;
        });
        document.getElementById('time-heading').textContent = 'Time in ' + cities[key];
        document.getElementById('schedule-caption').textContent = 'Tentative 2027 Tractable Network gatherings. Dates and times in ' + cities[key] + '.';
        updateNextTalk(key);
        try { localStorage.setItem('tractable-network-zone', key); } catch (_) {}
      }
      zoneSelect.addEventListener('change', () => selectZone(zoneSelect.value));
      const localZones = {'Europe/London':'uk','Europe/Berlin':'eu','Europe/Paris':'eu','Europe/Brussels':'eu','Europe/Amsterdam':'eu','Europe/Stockholm':'eu','Europe/Vienna':'eu','Asia/Singapore':'sg','Asia/Kolkata':'in','Asia/Calcutta':'in','America/Los_Angeles':'la','America/Vancouver':'la','America/Denver':'mt','America/Edmonton':'mt','America/Phoenix':'az','America/Chicago':'ct','America/Winnipeg':'ct','America/New_York':'ny','America/Toronto':'ny','America/Sao_Paulo':'br'};
      let choice = localZones[Intl.DateTimeFormat().resolvedOptions().timeZone] || 'la';
      try { const saved = localStorage.getItem('tractable-network-zone'); if (Object.hasOwn(cities, saved)) choice = saved; } catch (_) {}
      selectZone(choice);
    })();
  </script>
</body>
</html>
'''
    ROOT.mkdir(exist_ok=True)
    options = ''.join(f'<option value="{key}"{" selected" if key == "la" else ""}>{REGIONS[key]}</option>' for key, city, _ in ZONES)
    logo = 'data:image/png;base64,' + base64.b64encode((ROOT / 'tractable-network-logo-medium.png').read_bytes()).decode('ascii')
    html = template.replace('__ROWS__', '\n'.join(rows)).replace('__OPTIONS__', options).replace('__CITIES__', json.dumps({key: city for key, city, _ in ZONES})).replace('__LOGO__', logo)
    first = schedule[0]
    first_local = datetime.fromisoformat(first['start']).astimezone(ZoneInfo('America/Los_Angeles'))
    html = html.replace('__FIRST_START__', first['start']).replace('__FIRST_DATE__', first_local.strftime('%a, %b ') + str(first_local.day) + ' · ' + first_local.strftime('%H:%M'))
    (ROOT / 'index.html').write_text(html)
    (ROOT / 'schedule.json').write_text(json.dumps(schedule, indent=2) + '\n')
    print(f'Built Tractable Network: {len(schedule)} sessions, {len(ZONES)} selectable regions, {len(schedule) * len(ZONES)} local start times.')


if __name__ == '__main__':
    build()
