// Tracker page: reads data/issues.json and shows each prepared patch, its checks and its pull request status.
const STATUS_TEXT = { prepared: 'prepared, not opened yet', opened: 'pull request opened', merged: 'merged', closed: 'closed without merge' };

function el(tag, attrs = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === 'class') e.className = v; else if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else e.setAttribute(k, v);
  }
  for (const k of kids.flat()) if (k != null) e.append(k.nodeType ? k : document.createTextNode(String(k)));
  return e;
}

function resultClass(r) { return r.startsWith('pass') ? 'pass' : r.startsWith('fail') ? 'fail' : 'skip'; }

async function showPatch(item) {
  const dlg = document.getElementById('patch-view');
  document.getElementById('patch-title').textContent = item.patch;
  const pre = document.getElementById('patch-body');
  pre.textContent = 'Loading...';
  dlg.showModal();
  const text = await (await fetch(item.patch)).text();
  pre.textContent = '';
  for (const line of text.split('\n')) {
    let cls = '';
    if (line.startsWith('diff --git') || line.startsWith('Subject:')) cls = 'd-file';
    else if (line.startsWith('@@')) cls = 'd-hunk';
    else if (line.startsWith('+') && !line.startsWith('+++')) cls = 'd-add';
    else if (line.startsWith('-') && !line.startsWith('---')) cls = 'd-del';
    pre.append(el('span', { class: cls }, line + '\n'));
  }
}

function card(item) {
  const status = el('span', { class: 'status ' + item.status }, STATUS_TEXT[item.status] || item.status);
  const labels = item.labels.length ? item.labels.map(l => el('span', { class: 'pill' }, l)) : [el('span', { class: 'pill' }, 'no labels')];
  const summary = el('summary', {},
    el('div', {}, el('div', { class: 'proj' }, item.project), el('div', { class: 'num' }, '#' + item.number)),
    el('div', {}, el('div', { class: 'title' }, item.title), el('div', {}, el('span', { class: 'kind' }, item.kind), labels)),
    status);
  const runs = el('table', { class: 'runs' },
    el('tr', {}, el('th', {}, 'Check'), el('th', {}, 'Command'), el('th', {}, 'Result')),
    item.runs.map(r => el('tr', {}, el('td', {}, r.what), el('td', {}, el('code', {}, r.command)),
      el('td', { class: resultClass(r.result) }, r.result))));
  const links = el('div', { class: 'links' },
    el('a', { href: item.url }, 'Issue on GitHub'),
    el('button', { class: 'linkish', onclick: () => showPatch(item) }, 'View patch'),
    el('a', { href: item.patch, download: '' }, 'Download patch'),
    el('a', { href: item.pr_text }, 'Pull request text'),
    item.pr_url ? el('a', { href: item.pr_url }, 'Pull request') : el('span', { class: 'pill' }, 'pull request link: none yet'));
  const body = el('div', { class: 'body' },
    el('h3', {}, 'Issue state on ' + item.run_date), el('p', {}, `${item.state_checked}, ` +
      (item.assignees.length ? 'assigned to ' + item.assignees.join(', ') : 'no assignee') + ', ' +
      (item.pull_requests_mentioning ? item.pull_requests_mentioning + ' pull requests mention it' : 'no pull request mentions it') +
      `, ${item.comments} comment${item.comments === 1 ? '' : 's'} (not read when the patch was made)`),
    el('h3', {}, 'What the change does'), el('p', {}, item.change),
    el('h3', {}, 'Files changed'), el('p', {}, item.files.map(f => el('code', {}, f + '  '))),
    el('h3', {}, 'Checks run (' + item.run_date + ')'), runs,
    el('h3', {}, 'Not run yet'), el('ul', { class: 'notrun' }, item.not_run.map(n => el('li', {}, n))),
    el('h3', {}, 'Before opening'), el('ul', { class: 'notrun' }, item.before_opening.map(n => el('li', {}, n))),
    links);
  return el('details', { class: 'issue', 'data-project': item.project }, summary, body);
}

async function main() {
  const data = await (await fetch('data/issues.json')).json();
  document.getElementById('checked').textContent = data.checked;
  const n = s => data.issues.filter(i => i.status === s).length;
  const counts = document.getElementById('counts');
  for (const [num, label] of [[data.issues.length, 'patches prepared'], [n('opened') + n('merged') + n('closed'), 'pull requests opened'],
    [n('merged'), 'merged'], [data.issues.reduce((a, i) => a + i.runs.filter(r => r.result.startsWith('pass')).length, 0), 'checks passed']])
    counts.append(el('div', { class: 'count' }, el('b', {}, num), el('span', {}, label)));
  const note = document.getElementById('search-note');
  note.append(el('p', {}, el('strong', {}, 'How the issues were chosen')), ...data.search.map(s => el('p', {}, s)));
  const list = document.getElementById('list');
  for (const item of data.issues) list.append(card(item));
  for (const p of data.projects_without_patch) list.append(el('div', { class: 'issue', 'data-project': p.project },
    el('div', { class: 'body', style: 'border-top:none;padding-top:12px' }, el('strong', {}, p.project + ': no patch. '), p.reason)));
  document.querySelectorAll('.filters button').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('.filters button').forEach(x => x.classList.toggle('on', x === b));
    document.querySelectorAll('#list > [data-project]').forEach(c => {
      c.style.display = b.dataset.filter === 'all' || c.dataset.project === b.dataset.filter ? '' : 'none';
    });
  }));
  document.getElementById('patch-close').addEventListener('click', () => document.getElementById('patch-view').close());
  document.body.dataset.ready = String(data.issues.length);
}
main();
