const form = document.querySelector('#search-form');
const input = document.querySelector('#query');
const status = document.querySelector('#status');
const resultsPanel = document.querySelector('#results-panel');
const resultsList = document.querySelector('#results');
const detailPanel = document.querySelector('#detail-panel');
const detailTitle = document.querySelector('#detail-title');
const detail = document.querySelector('#detail');
const back = document.querySelector('#back');

function setStatus(message, zh, error = false) {
  setText(status, message, zh);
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

function addDetail(label, labelZh, value, valueZh = value) {
  const term = document.createElement('dt');
  setText(term, label, labelZh);
  const description = document.createElement('dd');
  description.textContent = value;
  if (valueZh !== value) setText(description, value, valueZh);
  detail.append(term, description);
}

const byId = id => document.getElementById(id);
const actionStatus = byId('action-status');
const retry = byId('retry');
const resultButtons = new Map();

function markInvalid(field, description) {
  field.setAttribute('aria-invalid', 'true');
  field.setAttribute('aria-describedby', description);
  field.focus();
}

function clearInvalid(field) {
  field.removeAttribute('aria-invalid');
  field.setAttribute('aria-describedby', field === input ? 'search-help' : 'auth-help');
}

input.addEventListener('input', () => {
  if (input.hasAttribute('aria-invalid')) {
    clearInvalid(input);
    setStatus('Edit your search and press Enter.', '修改关键词后按回车重新搜索。');
  }
});
retry.onclick = () => {
  input.focus();
  form.requestSubmit();
};

function labelResult(button, record) {
  setText(button, `${record.title} — ${record.author}, ${record.year}. ${record.availability}.`,
    `《${record.title_zh}》 · ${record.author}，${record.year} 年。${availabilityZh(record)}。`);
}

function showRecord(record) {
  current = record;
  detail.replaceChildren();
  addDetail('Title', '原书名', record.title);
  addDetail('Author', '作者', record.author);
  addDetail('Subject', '主题', record.subject, record.subject_zh);
  addDetail('ISBN', 'ISBN', record.isbn);
  addDetail('Publication year', '出版年份', String(record.year));
  addDetail('Availability', '馆藏状态', record.availability, availabilityZh(record));
  setText(detailTitle, record.title, record.title_zh);
  setText(byId('borrow'), 'Borrow ' + record.title, '借阅《' + record.title_zh + '》');
  setText(byId('hold'), 'Place hold on ' + record.title, '预约《' + record.title_zh + '》');
}

let lastButton, current, generation = 0;
async function openRecord(id, trigger) {
  const seq = ++generation;
  setStatus('Loading record details.', '正在加载图书详情。');
  try {
    const record = await request(`/api/records/${encodeURIComponent(id)}`);
    if (seq !== generation) return;
    lastButton = trigger;
    showRecord(record);
    byId('qty').value = '1';
    actionStatus.classList.remove('error');
    setText(actionStatus, '');
    resultsPanel.hidden = true;
    detailPanel.hidden = false;
    setStatus(`Opened ${record.title}. ${record.availability}.`,
      `已打开《${record.title_zh}》。${availabilityZh(record)}。`);
    detailTitle.focus();
  } catch (error) {
    if (seq !== generation) return;
    setStatus(error.message, messageZh(error.message), true);
  }
}

form.addEventListener('submit', async event => {
  event.preventDefault();
  const seq = ++generation;
  clearInvalid(input);
  retry.hidden = true;
  const query = input.value.trim();
  const length = Array.from(query.normalize('NFKC').trim()).length;
  if (length > 120) {
    setStatus(`Query too long: ${length} characters. Remove at least ${length - 120} to reach 120.`,
      `搜索词过长，当前 ${length} 个字符，请至少删除 ${length - 120} 个，最多 120 个。`, true);
    markInvalid(input, 'search-help status');
    return;
  }
  if (!query) {
    setStatus('Enter a title, author, subject, or ISBN.', '请输入书名、作者、主题或 ISBN。', true);
    markInvalid(input, 'search-help status');
    return;
  }
  setStatus('Searching.', '正在搜索。');
  current = null;
  resultButtons.clear();
  resultsList.replaceChildren();
  detailPanel.hidden = true;
  try {
    const data = await request(`/api/search?q=${encodeURIComponent(query)}`);
    if (seq !== generation) return;
    resultsPanel.hidden = false;
    if (data.total === 0) {
      setStatus('No records found. Try another title, author, subject, or ISBN.',
        '未找到匹配的图书，请尝试其他书名、作者、主题或 ISBN。');
      return;
    }
    for (const record of data.results) {
      const item = document.createElement('li');
      const button = document.createElement('button');
      button.type = 'button';
      labelResult(button, record);
      resultButtons.set(record.id, button);
      button.addEventListener('click', () => openRecord(record.id, button));
      item.append(button);
      resultsList.append(item);
    }
    const limited = data.total > data.results.length;
    setStatus(
      `${data.total} result${data.total === 1 ? '' : 's'} found. ` + (limited ? 'Showing the first 50. Refine your search for more.' : 'Use Tab to reach results.'),
      `共找到 ${data.total} 条结果。` + (limited ? '仅显示前 50 条，请缩小搜索范围。' : '按 Tab 键移至搜索结果。')
    );
  } catch (error) {
    if (seq !== generation) return;
    resultsPanel.hidden = true;
    retry.hidden = false;
    setStatus(error.message, messageZh(error.message), true);
  }
});

back.addEventListener('click', () => {
  detailPanel.hidden = true;
  resultsPanel.hidden = false;
  setStatus('Back to results.', '已返回搜索结果。');
  ++generation;
  lastButton?.focus();
  current = null;
});

const auth = byId('auth');
const summary = byId('summary');
const feedback = byId('feedback');
const add = (tag, text, zh) => {
  const elem = document.createElement(tag);
  setText(elem, text, zh);
  summary.append(elem);
  return elem;
};
function button(label, zh, fn) {
  add('button', label, zh).addEventListener('click', fn);
}
function renderUser(user) {
  auth.hidden = Boolean(user);
  byId('profile').hidden = !user;
  byId('actions').hidden = user?.role !== 'patron';
  byId('signin-hint').hidden = Boolean(user);
  summary.replaceChildren();
  if (!user) return;
  add('h3', user.name + ' · ' + user.role, user.name + ' · ' + (user.role === 'librarian' ? '图书管理员' : '读者'));
  if (user.role === 'librarian') {
    add('h3', `Overdue loans (${user.overdue.length})`, `逾期未还（${user.overdue.length}）`);
    for (const loan of user.overdue) {
      const info = `#${loan.id} · ${loan.user} · ${loan.book} × ${loan.qty}`;
      add('p', `${info} · due ${loan.due}`, `${info} · 应还日期 ${loan.due}`);
    }
    add('h3', `Balances (${user.balances.length})`, `读者欠费（${user.balances.length}）`);
    for (const b of user.balances) {
      button(`Record payment for ${b.name} · CNY ${b.balance}`, `登记 ${b.name} 缴费 · ${b.balance} 元`, () => {
        const question = localized(`Confirm full payment at the desk for ${b.name}?`,
          `确认 ${b.name} 已在服务台结清 ${b.balance} 元欠费吗？`);
        if (confirm(question)) send('settle', {name:b.name});
      });
    }
    add('h3', `Hold queues (${user.queue.length})`, `预约队列（${user.queue.length}）`);
    for (const h of user.queue) {
      add('p', `${h.book} · requests ${h.requests} · ready ${h.ready}`,
        `${h.book} · 预约 ${h.requests} 人 · 可取书 ${h.ready} 人`);
    }
    return;
  }
  add('p', 'Balance CNY ' + user.balance + (user.balance > 50 ? ' · Borrowing paused. Settle at the desk.' : ' · Within borrowing limit.'),
    `欠费 ${user.balance} 元` + (user.balance > 50 ? ' · 暂时无法借阅，请到服务台结清欠费。' : ' · 可正常借阅。'));
  const loansTitle = add('h3', `My loans (${user.loans.length})`, `我的借阅（${user.loans.length}）`);
  loansTitle.id = 'loans-title';
  loansTitle.tabIndex = -1;
  for (const l of user.loans) {
    add('p', `Loan ${l.id} · due ${l.due}`, `借阅编号 ${l.id} · 应还日期 ${l.due}`);
    button(`Return ${l.book} × ${l.qty}`, `归还 ${l.book} × ${l.qty} 册`, () => send('return', {loan:l.id, qty:l.qty}, false, l.book));
  }
  add('h3', `My holds (${user.holds.length})`, `我的预约（${user.holds.length}）`);
  for (const h of user.holds) {
    add('p', h.book + (h.ready ? ' · Ready for pickup' : ' · Waiting'), h.book + (h.ready ? ' · 可取书' : ' · 排队中'));
    if (h.ready) button('Collect ' + h.book, '取书 ' + h.book, () => send('borrow',{book:h.book,qty:1}));
    button('Cancel hold on ' + h.book, '取消预约 ' + h.book, () => send('cancel',{book:h.book}));
  }
  add('h3', 'Recent notices', '近期通知');
  for (const note of user.notices) add('p', note.message, messageZh(note.message));
}
async function refreshRecord(book) {
  const button = resultButtons.get(book);
  if (!button) return;
  try {
    const updated = await request('/api/records/' + encodeURIComponent(book));
    if (resultButtons.get(book) !== button) return;
    labelResult(button, updated);
    if (current?.id === book) {
      showRecord(updated);
      setStatus(updated.availability, availabilityZh(updated));
    }
  } catch {
    if (resultButtons.get(book) !== button) return;
    setStatus('Inventory refresh failed. Search again to check availability.',
      '库存刷新失败，请重新搜索查看可借册数。', true);
    retry.hidden = false;
  }
}

let busy = false;
async function send(action, fields = {}, silent = false, book = fields.book) {
  if (busy) return;
  busy = true;
  const origin = document.activeElement;
  const fromSummary = summary.contains(origin);
  const fromDetail = action === 'hold' || (action === 'borrow' && !fromSummary && current?.id === book);
  const output = () => fromDetail && current?.id === book ? actionStatus : feedback;
  try {
    const res = await request('/api/desk', {
      method: 'POST',
      headers: {'Content-Type':'application/json', 'X-Catalog':'1'},
      body: JSON.stringify({action, ...fields})
    });
    const keepPlace = document.activeElement === origin;
    renderUser(res.account);
    const target = output();
    target.classList.remove('error');
    if (action === 'logout') {
      setText(actionStatus, '');
      actionStatus.classList.remove('error');
    }
    if (res.message) {
      const en = target === actionStatus ? current.title + ' — ' : '';
      const zh = target === actionStatus ? '《' + current.title_zh + '》' : '';
      setText(target, en + res.message, zh + messageZh(res.message));
    } else if (res.account) {
      setText(target, 'Account refreshed.', '账户已刷新。');
    } else {
      setText(target, 'Sign in to continue.', '请登录后继续。');
    }
    if (!silent && keepPlace && !byId('settings').open) {
      if (action === 'logout') byId('name').focus();
      else if (action === 'return') byId('loans-title').focus();
      else if (fromSummary || auth.contains(origin)) byId('account').focus();
    }
    if (book) await refreshRecord(book);
  } catch (err) {
    const expired = err.message.includes('Sign in before');
    const target = expired ? feedback : output();
    setText(target, err.message, messageZh(err.message));
    target.classList.add('error');
    if (expired) {
      renderUser(null);
      byId('name').focus();
    } else if (action === 'login' || action === 'register') {
      const invalidName = action === 'register' && !err.message.startsWith('Use a password');
      markInvalid(byId(invalidName ? 'name' : 'password'), 'auth-help feedback');
    }
  } finally {
    busy = false;
  }
}

auth.addEventListener('input', event => {
  if (event.target.matches('input')) {
    clearInvalid(byId('name'));
    clearInvalid(byId('password'));
    if (feedback.classList.contains('error')) {
      feedback.classList.remove('error');
      setText(feedback, '');
    }
  }
});
auth.addEventListener('submit', event => {
  event.preventDefault();
  for (const id of ['name', 'password']) {
    const field = byId(id);
    if (!field.value) {
      if (id === 'name') setText(feedback, 'Enter your account name.', '请输入用户名。');
      else setText(feedback, 'Enter your password.', '请输入密码。');
      feedback.classList.add('error');
      markInvalid(field, 'auth-help feedback');
      return;
    }
  }
  if (busy) return;
  send(event.submitter?.value || 'login', {name:byId('name').value, password:byId('password').value});
  byId('password').value = '';
});
byId('logout').onclick = () => send('logout');
byId('refresh').onclick = () => send('account');
byId('borrow').onclick = () => send('borrow',{book:current.id,qty:Number(byId('qty').value)});
byId('hold').onclick = () => send('hold',{book:current.id});
send('account',{},true);

function setupPreferences() {
  const dialog = byId('settings');
  const storageKey = 'accessCatalog.preferences';
  const controls = [...dialog.querySelectorAll('input, select')];
  const notice = byId('settings-status');
  const root = document.documentElement;

  const shortcuts = byId('shortcuts');
  const actions = [
    {letter: 'S', number: '1', target: input},
    {letter: 'A', number: '2', target: byId('preferences')},
    {letter: 'L', number: '3', target: byId('account')}
  ];

  function apply() {
    const values = {shortcutVersion: 2};
    for (const {letter, number, target} of actions) {
      if (shortcuts.checked) target.setAttribute('aria-keyshortcuts', 'Alt+' + letter + ' Alt+' + number);
      else target.removeAttribute('aria-keyshortcuts');
    }
    if (shortcuts.checked) {
      setText(byId('key-hint'),
        'Mac Option / Windows Alt + S (1) search, A (2) settings, L (3) account.',
        'Mac 按 Option，Windows 按 Alt，搭配 S 或 1 搜索、A 或 2 打开设置、L 或 3 跳到账户。');
    } else {
      setText(byId('key-hint'), 'Shortcuts off. Enable in Accessibility settings.',
        '快捷键已关闭，可在“无障碍设置”中开启。');
    }
    for (const control of controls) {
      if (control.type === 'checkbox') {
        root.classList.toggle(control.id, control.checked);
        values[control.id] = control.checked;
      } else {
        root.dataset[control.id] = control.value;
        values[control.id] = control.value;
      }
    }
    try {
      localStorage.setItem(storageKey, JSON.stringify(values));
    } catch {
      setText(notice, 'Settings apply to this page only.', '设置仅在本页生效。');
    }
  }

  let savedPreferences;
  try {
    savedPreferences = JSON.parse(localStorage.getItem(storageKey));
  } catch { /* Use the defaults when storage is unavailable. */ }
  for (const control of controls) {
    const value = savedPreferences?.[control.id];
    // Version 1 saved false on every first visit, even without user input.
    if (control === shortcuts && savedPreferences?.shortcutVersion !== 2) control.checked = control.defaultChecked;
    else if (control.type === 'checkbox') control.checked = value === true;
    else if ([...control.options].some(option => option.value === value)) control.value = value;
    control.addEventListener('change', () => {
      setText(notice, '');
      apply();
    });
  }
  apply();
  byId('preferences').onclick = () => dialog.showModal();
  byId('close-settings').onclick = () => dialog.close();
  byId('reset').onclick = () => {
    for (const control of controls) {
      if (control.type === 'checkbox') control.checked = control.defaultChecked;
      else control.selectedIndex = 0;
    }
    setText(notice, 'Defaults restored.', '已恢复默认设置。');
    apply();
  };
  document.addEventListener('keydown', event => {
    if (event.defaultPrevented || event.isComposing || dialog.open ||
        event.ctrlKey || event.metaKey || event.shiftKey || event.getModifierState('AltGraph') && !/Mac/.test(navigator.platform)) return;
    if (event.key === 'Escape' && !event.altKey && !event.target.matches('select') && detailPanel.contains(event.target)) {
      event.preventDefault();
      back.click();
      return;
    }
    if (!shortcuts.checked || !event.altKey) return;
    // Option may yield a symbol (e.g. ß) or a dead key on macOS.
    const action = actions.find(({letter, number}) =>
      event.code === 'Key' + letter || event.code === 'Digit' + number ||
      event.key.toUpperCase() === letter || event.key === number);
    if (!action) return;
    event.preventDefault();
    if (action.target === byId('preferences')) dialog.showModal();
    else action.target.focus();
  });
}
setupPreferences();
