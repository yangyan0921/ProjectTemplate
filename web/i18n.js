const language = document.getElementById('language');
const languageKey = 'accessCatalog.language';
const pageUrl = new URL(location.href);
const requested = pageUrl.searchParams.get('lang');
let saved;
try { saved = localStorage.getItem(languageKey); } catch { /* Storage is optional. */ }

function localized(en, zh) {
  return language.value === 'zh' ? zh : en;
}

// Change only text nodes. Existing controls, keyboard focus and event handlers survive.
function setText(element, en, zh = en) {
  element.dataset.en = en;
  element.dataset.zh = zh;
  element.textContent = localized(en, zh);
}

function applyLanguage() {
  document.documentElement.lang = localized('en', 'zh-CN');
  for (const element of document.querySelectorAll('[data-zh]')) {
    element.dataset.en ??= element.textContent;
    const text = localized(element.dataset.en, element.dataset.zh);
    if (element.textContent !== text) element.textContent = text;
  }
}

language.value = [requested, saved].find(value => value === 'zh' || value === 'en')
  || (navigator.language.startsWith('zh') ? 'zh' : 'en');
applyLanguage();
language.addEventListener('change', () => {
  applyLanguage();
  try { localStorage.setItem(languageKey, language.value); } catch { /* Private browsing. */ }
  const url = new URL(location.href);
  url.searchParams.set('lang', language.value);
  history.replaceState(null, '', url);
});

function availabilityZh(record) {
  const held = record.reserved || 0;
  return `共 ${record.total_copies} 册，可借 ${record.available_copies - held} 册`
    + (held ? `，另有 ${held} 册已预留待取` : '');
}

// The API and previously stored notices use English. Keep that contract for existing clients.
const translations = new Map([
  ['The catalog service is unavailable.', '暂时无法连接图书馆服务。'],
  ['The catalog service returned an unreadable response.', '无法读取服务返回的数据。'],
  ['The request failed. Please retry.', '请求失败，请重试。'],
  ['Open the catalog page and try again.', '请重新打开馆藏页面后再试。'],
  ['Use a shorter request.', '提交的内容过长，请缩短后重试。'],
  ['Query must be text.', '请输入文字进行搜索。'],
  ['Query is too long; use 120 characters or fewer.', '搜索词过长，请输入不超过 120 个字符。'],
  ['Enter a title, author, subject, or ISBN.', '请输入书名、作者、主题或 ISBN。'],
  ['Search could not finish. Please retry.', '搜索失败，请重试。'],
  ['Record not found. Return to results and select another record.', '未找到这本书，请返回搜索结果选择其他图书。'],
  ['Record could not load. Please retry.', '无法加载图书详情，请重试。'],
  ['Invalid input. Check the fields and retry.', '输入有误，请检查后重试。'],
  ['Unknown action. Reload the page.', '无法识别该操作，请重新加载页面。'],
  ['Service unavailable. Refresh your account before retrying.', '服务暂时不可用，请刷新账户后重试。'],
  ['Sign in before using the circulation desk.', '请先登录，再办理借还或预约。'],
  ['Sign in with a patron account to continue.', '请使用读者账户登录后继续。'],
  ['Sign in with a librarian account to continue.', '请使用图书管理员账户登录后继续。'],
  ['Sign in with a registered account to continue.', '请使用已注册的账户登录后继续。'],
  ['Use a password of 8 to 128 characters.', '密码长度应为 8–128 个字符。'],
  ['Choose 3 to 32 letters, digits, underscores or hyphens.', '用户名需为 3–32 个字符，仅限英文字母、数字、下划线或连字符。'],
  ['Name already registered. Sign in or choose another name.', '用户名已注册，请直接登录或更换用户名。'],
  ['Sign-in failed. Check the account name and password.', '登录失败，请检查用户名和密码。'],
  ['Signed out.', '已退出登录。'],
  ['Unknown book. Search for another title.', '未找到这本书，请搜索其他书名。'],
  ['Choose 1, 2 or 3 copies.', '请选择 1、2 或 3 册。'],
  ['Use a valid date in YYYY-MM-DD format.', '请输入有效日期，格式为 YYYY-MM-DD。'],
  ['Your hold is waiting. Check your account for a pickup notice.', '预约仍在排队，请在账户中查看取书通知。'],
  ['Too few unreserved copies. Reduce the quantity or place a hold.', '可借册数不足，请减少借阅册数或预约。'],
  ['An unreserved copy is available. Choose Borrow.', '本书还有可借库存，请选择“借阅”。'],
  ['Already queued. Check your account for updates.', '你已预约此书，请在账户中查看进度。'],
  ['Hold placed. Check your account for a pickup notice.', '预约成功，请在账户中查看取书通知。'],
  ['Hold already closed. Refresh your account.', '该预约已结束，请刷新账户。'],
  ['Hold cancelled.', '已取消预约。'],
  ['Choose an active loan number.', '请选择有效的借阅编号。'],
  ['Check My loans. Return the full quantity of one active loan.', '请在“我的借阅”中选择一笔未归还的记录，一次归还该笔借阅的全部图书。'],
  ['Return precedes issue. Ask staff to check the system clock.', '归还日期早于借出日期，请联系管理员检查系统时间。'],
]);

const messagePatterns = [
  [/^Signed in as (.+)\.$/, '已登录，当前用户为 $1。'],
  [/^Borrowing paused\. Balance CNY (\d+) exceeds 50\. Ask the desk to settle it\.$/, '欠费 $1 元，已超过 50 元，暂时无法借阅。请到服务台结清欠费。'],
  [/^Loan (\d+) recorded\. Return (\d+) by ([\d-]+)\.$/, '借阅成功，编号 $1，共 $2 册。请最迟于 $3 归还。'],
  [/^Returned (\d+)\. Late fee CNY (\d+)\.$/, '已归还 $1 册，逾期费 $2 元。'],
  [/^Recorded desk settlement for (.+), CNY (\d+)\.$/, '已登记 $1 的缴费记录，结清 $2 元。'],
  [/^(.+) became ready for pickup\. Check active holds before collecting\.$/, '$1 已可取书。取书前请确认预约仍然有效。'],
];

function messageZh(message) {
  if (translations.has(message)) return translations.get(message);
  for (const [pattern, template] of messagePatterns) {
    if (pattern.test(message)) return message.replace(pattern, template);
  }
  return message;
}
