const form = document.querySelector('#search-form');
const input = document.querySelector('#query');
const status = document.querySelector('#status');
const resultsPanel = document.querySelector('#results-panel');
const resultsList = document.querySelector('#results');
const detailPanel = document.querySelector('#detail-panel');
const detailTitle = document.querySelector('#detail-title');
const detail = document.querySelector('#detail');
const back = document.querySelector('#back');

function setStatus(message, error = false) {
  status.textContent = message;
  status.classList.toggle('error', error);
}

async function request(url, options) {
  let response;
  try { response = await fetch(url, options); }
  catch { throw new Error('The catalog service is unavailable.'); }
  let data;
  try { data = await response.json(); }
  catch { throw new Error('The catalog service returned an unreadable response.'); }
  if (!response.ok) throw new Error(data.message || 'The request failed. Please retry.');
  return data;
}

function addDetail(label, value) {
  const term = document.createElement('dt');
  term.textContent = label;
  const description = document.createElement('dd');
  description.textContent = value;
  detail.append(term, description);
}

let lastButton, current, generation = 0;
async function openRecord(id, trigger) {
  const seq = ++generation;
  setStatus('Loading record details.');
  try {
    const record = await request(`/api/records/${encodeURIComponent(id)}`);
    if (seq !== generation) return;
    lastButton = trigger;
    current = record;
    detail.replaceChildren();
    addDetail('Title', record.title);
    addDetail('Author', record.author);
    addDetail('Subject', record.subject);
    addDetail('ISBN', record.isbn);
    addDetail('Publication year', String(record.year));
    addDetail('Availability', record.availability);
    detailTitle.textContent = record.title;
    resultsPanel.hidden = true;
    detailPanel.hidden = false;
    setStatus(`Opened ${record.title}. ${record.availability}.`);
    detailTitle.focus();
  } catch (error) {
    if (seq !== generation) return;
    setStatus(`${error.message} Return to results and try another record.`, true);
  }
}

form.addEventListener('submit', async event => {
  event.preventDefault();
  const seq = ++generation;
  const query = input.value.trim();
  if (!query) {
    setStatus('Enter a title, author, subject, or ISBN.', true);
    input.focus();
    return;
  }
  setStatus('Searching.');
  resultsList.replaceChildren();
  detailPanel.hidden = true;
  try {
    const data = await request(`/api/search?q=${encodeURIComponent(query)}`);
    if (seq !== generation) return;
    resultsPanel.hidden = false;
    if (data.total === 0) {
      setStatus('No records found. Try another title, author, subject, or ISBN.');
      return;
    }
    for (const record of data.results) {
      const item = document.createElement('li');
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = `${record.title} — ${record.author}, ${record.year}. ${record.availability}.`;
      button.addEventListener('click', () => openRecord(record.id, button));
      item.append(button);
      resultsList.append(item);
    }
    setStatus(`${data.total} result${data.total === 1 ? '' : 's'} found. ` + (data.total > data.results.length ? 'Showing the first 50. Refine your search for more.' : 'Use Tab to reach results.'));
  } catch (error) {
    if (seq !== generation) return;
    resultsPanel.hidden = true;
    setStatus(`${error.message} Please retry.`, true);
  }
});

back.addEventListener('click', () => {
  detailPanel.hidden = true;
  resultsPanel.hidden = false;
  setStatus('Back to results.');
  ++generation;
  lastButton?.focus();
});

const byId = id => document.getElementById(id);
const auth = byId('auth');
const summary = byId('summary');
const feedback = byId('feedback');
const add = (tag, text) => {
  const elem = document.createElement(tag);
  elem.textContent = text;
  summary.append(elem);
  return elem;
};
function button(label, fn) {
  add('button', label).addEventListener('click', fn);
}
function renderUser(user) {
  auth.hidden = Boolean(user);
  byId('profile').hidden = !user;
  byId('actions').hidden = user?.role !== 'patron';
  byId('signin-hint').hidden = Boolean(user);
  summary.replaceChildren();
  if (!user) return;
  add('h3', user.name + ' · ' + user.role);
  if (user.role === 'librarian') {
    add('h3', 'Overdue loans (' + user.overdue.length + ')');
    for (const l of user.overdue) add('p', '#' + l.id + ' · ' + l.user + ' · ' + l.book + ' × ' + l.qty + ' · due ' + l.due);
    add('h3', 'Balances (' + user.balances.length + ')');
    for (const b of user.balances) button('Record payment for ' + b.name + ' · CNY ' + b.balance, () => {
      if (confirm('Confirm full payment at the desk for ' + b.name + '?')) send('settle', {name:b.name});
    });
    add('h3', 'Hold queues (' + user.queue.length + ')');
    for (const h of user.queue) add('p', h.book + ' · requests ' + h.requests + ' · ready ' + h.ready);
    return;
  }
  add('p', 'Balance CNY ' + user.balance + (user.balance > 50 ? ' · Borrowing paused. Settle at the desk.' : ' · Within borrowing limit.'));
  add('h3', 'My loans (' + user.loans.length + ')');
  for (const l of user.loans) {
    add('p', 'Loan ' + l.id + ' · due ' + l.due);
    button('Return ' + l.book + ' × ' + l.qty, () => send('return', {loan:l.id, qty:l.qty}));
  }
  add('h3', 'My holds (' + user.holds.length + ')');
  for (const h of user.holds) {
    add('p', h.book + (h.ready ? ' · Ready for pickup' : ' · Waiting'));
    if (h.ready) button('Collect ' + h.book, () => send('borrow',{book:h.book,qty:1}));
    button('Cancel hold on ' + h.book, () => send('cancel',{book:h.book}));
  }
  add('h3', 'Recent notices');
  for (const note of user.notices) add('p', note.message);
}
let busy = false;
async function send(action, fields={}, silent=false) {
  if (busy) return;
  busy = true;
  try {
    const res = await request('/api/desk', {method:'POST',headers:{'Content-Type':'application/json','X-Catalog':'1'},body:JSON.stringify({action,...fields})});
    renderUser(res.account);
    if (['return','borrow','cancel','hold'].includes(action)) {
      ++generation;
      resultsPanel.hidden = detailPanel.hidden = true;
      resultsList.replaceChildren();
      setStatus('Inventory updated. Search again for current availability.');
    }
    feedback.textContent = res.message || (res.account ? 'Account refreshed.' : 'Sign in to continue.');
    feedback.classList.remove('error');
  } catch (err) {
    feedback.textContent = err.message;
    feedback.classList.add('error');
    if (err.message.includes('Sign in before')) renderUser(null);
  } finally {
    busy = false;
    if (!silent) feedback.focus();
  }
}
auth.addEventListener('submit', event => {
  event.preventDefault();
  send(event.submitter?.value || 'login', {name:byId('name').value, password:byId('password').value});
  byId('password').value = '';
});
byId('logout').onclick = () => send('logout');
byId('refresh').onclick = () => send('account');
byId('borrow').onclick = () => send('borrow',{book:current.id,qty:Number(byId('qty').value)});
byId('hold').onclick = () => send('hold',{book:current.id});
send('account',{},true);
