// Run from the project root after installing playwright-core, axe-core and Chromium.
const {chromium} = require('playwright-core');
const {spawn,execFileSync}=require('node:child_process');
const fs=require('node:fs'), os=require('node:os'), path=require('node:path');
const assert=require('node:assert/strict');
(async()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'g6-test-'));
 const file=path.join(dir,'qa.db');
 const base='http://127.0.0.1:18846';
 const args=['-B','cli.py','--db',file];
 execFileSync('python',[...args,'demo']);
 const server=spawn('python',['-u',...args,'serve','--port','18846'],{windowsHide:true});
 let browser;
 try{
 await new Promise((resolve,reject)=>{server.stdout.once('data',resolve);server.once('exit',()=>reject(Error('Server not available')));});
 browser=await chromium.launch({executablePath:process.env.G6_CHROME, channel:process.env.G6_BROWSER, headless:true});
 const page=await browser.newPage({locale:'en-US',viewport:{width:1100,height:780}});
 page.setDefaultTimeout(5000);
 const errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 const press=k=>page.keyboard.press(k);
 async function tab(selector) {
   for(let i=0;i<90;i++){
     if(await page.evaluate(s=>document.activeElement.matches(s),selector)) return;
     await press('Tab');
   }
   throw Error('Not reachable: '+selector+' '+await page.locator('#status').innerText());
 }
 async function type(selector,t){ await tab(selector); await press('Home');await press('Shift+End');await page.keyboard.insertText(t);}
 async function enter(selector){await tab(selector);await press('Enter');}
 const wait=(s,t)=>page.locator(s).filter({hasText:t}).first().waitFor();
 const search=async q=>{await type('#query',q);await press('Enter');};
 async function login(name) {
   await page.goto(base);
   await wait('#feedback','Sign in to continue');
   await type('#name',name);await type('#password','CatalogDemo!');await press('Enter');
   await wait('#summary',name+' ·');
 }
 const logout=async()=>{await enter('#logout');await wait('#feedback','Signed out.');};
 await page.goto(base);
 await press('Tab');
 assert(await page.locator('.skip').evaluate(e=>e===document.activeElement));
 await press('Enter');
 await search('   ');await wait('#status','Enter a title');
 assert.equal(await page.getAttribute('#query','aria-invalid'),'true');
 await search('unmatched-xyz');await wait('#status','No records');
 await search('x'.repeat(121));await wait('#status','too long');
 await search('accessibility');await wait('#status','2 results');
 await enter('#results li:nth-child(2) button');await wait('#detail-title','Web Accessibility');
 assert(await page.locator('#detail-title').evaluate(e=>e===document.activeElement));
 const switchTo = lang => page.selectOption('#language',lang);
 await switchTo('zh');
 assert.equal(await page.locator('html').getAttribute('lang'),'zh-CN');
 await wait('#detail-title','网页无障碍');
 await wait('#detail','Web Accessibility');
 await wait('#status','可借 4 册');
 assert.equal(await page.inputValue('#query'),'accessibility');

 await enter('#back');
 assert(await page.locator('#results li:nth-child(2) button').evaluate(e=>e===document.activeElement));
 await page.goto(base);
 await wait('#feedback','请登录后继续');
 await search('无障碍');await wait('#status','共找到 2 条结果');
 await search('x'.repeat(121));await wait('#status','搜索词过长');
 await switchTo('en');await wait('#status','too long');
 console.log('PASS language persistence, Chinese title search, status and in-place detail translation');
 console.log('PASS skip link, blank/absent/overlong recovery, second-result focus restoration');
 async function audit(name) {
   if (!await page.evaluate(() => Boolean(window.axe))) await page.evaluate(require('axe-core').source);
   const issues = await page.evaluate(async () => {
     const report = await axe.run(document, {
       runOnly: {type:'tag', values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}
     });
     return report.violations.map(v => [v.id, v.nodes.map(n=>n.target)]);
   });
   assert.deepEqual(issues, [], name + ': ' + JSON.stringify(issues));
   console.log('PASS axe',name);
 }
 await audit('search validation');
 // Migrate the automatically saved off state from the original UI.
 await page.evaluate(() => localStorage.setItem('accessCatalog.preferences',
   JSON.stringify({shortcuts:false, theme:'standard'})));
 await page.reload();
 await tab('#language');
 await press('Alt+s');
 assert(await page.locator('#query:focus').count());
 await press('Alt+l');
 assert(await page.locator('#account:focus').count());
 await press('Alt+2');
 await page.locator('dialog[open]').waitFor();
 await press('Escape');
 await press('Alt+1');
 assert(await page.locator('#query:focus').count());
 await press('Alt+3');
 assert(await page.locator('#account:focus').count());
 for (const [code,key,selector] of [['KeyS','ß','#query'],['KeyL','¬','#account'],['KeyA','å','#close-settings']]) {
   await page.keyboard.press('Tab');
   await page.evaluate(({code,key}) => document.activeElement.dispatchEvent(
     new KeyboardEvent('keydown',{code,key,altKey:true,bubbles:true,cancelable:true})), {code,key});
   assert(await page.locator(selector+':focus').count());
 }
 await tab('#shortcuts');
 await press('Space');
 await press('Escape');
 await page.reload();
 assert.equal(await page.isChecked('#shortcuts'),false);
 await press('Alt+a');
 assert.equal(await page.locator('dialog[open]').count(),0);
 console.log('PASS Alt letters, number row, Option symbol events, preference migration and opt-out');
 await enter('#preferences');
 await page.locator('dialog[open]').waitFor();
 await tab('#scale');
 await press('2');
 assert.equal(await page.inputValue('#scale'), '200');
 await tab('#theme');
 await press('d');
 assert.equal(await page.inputValue('#theme'), 'dark');
 await audit('dark settings');
 await press('Tab');
 await press('Shift+Tab');
 await press('h');
 assert.equal(await page.inputValue('#theme'), 'contrast');
 await tab('#spacing');
 await press('Space');
 await tab('#shortcuts');
 await press('Space');
 await page.setViewportSize({width:320,height:720});
 async function fits() {
   assert(await page.evaluate(()=>[document.documentElement, document.querySelector('dialog[open]')]
     .filter(Boolean).every(el=>el.scrollWidth<=el.clientWidth+1)));
 }
 await fits();
 await audit('contrast settings');
 await press('Escape');
 assert(await page.locator('#preferences:focus').count());
 await page.reload();
 assert.equal(await page.inputValue('#scale'),'200');
 await press('Alt+s');
 assert(await page.locator('#query:focus').count());
 await page.route('**/api/search**', route => route.abort(), {times:1});
 await search('accessibility');
 await page.locator('#retry').waitFor();
 await enter('#retry');
 await wait('#status','2 results');
 await enter('#results li:nth-child(2) button');
 await wait('#detail-title','Web Accessibility');
 await fits();
 await audit('200% detail');
 await page.emulateMedia({forcedColors:'active'});
 await fits();
 assert(await page.locator('#detail-title:focus').count());
 await page.emulateMedia({forcedColors:'none'});
 console.log('PASS retry, forced colors layout, focus and 320px reflow');
 await press('Escape');
 assert(await page.locator('#results li:nth-child(2) button:focus').count());
 await press('Alt+a');
 await enter('#reset');
 assert.equal(await page.inputValue('#scale'),'100');
 await press('Escape');
 await page.setViewportSize({width:1100,height:780});
 await page.reload();
 await tab('#name');
 await press('Enter');
 assert.equal(await page.getAttribute('#name','aria-invalid'),'true');
 await login('reader');
 await enter('#summary button');await wait('#feedback','Late fee CNY 62');
 await switchTo('zh');await wait('#feedback','逾期费 62 元');await wait('#summary','我的借阅');
 await switchTo('en');
 await search('web accessibility');await wait('#status','1 result');await enter('#results button');await wait('#detail-title','Web Accessibility');
 await enter('#borrow');await wait('#action-status','Borrowing paused');
 console.log('PASS late return and CNY 62 block');
 await logout();await login('desk');
 await wait('#summary','jun');await switchTo('zh');await wait('#summary','逾期未还');
 let confirmation;
 page.once('dialog',d=>{confirmation=d.message();return d.accept();});
 await enter('#summary button');await wait('#feedback','结清 62 元');
 assert.match(confirmation,/确认 reader/);
 await switchTo('en');await wait('#feedback','settlement');
 await logout();await login('reader');await search('web accessibility');await wait('#status','1 result');await enter('#results button');
 await wait('#detail-title','Web Accessibility');await enter('#borrow');await wait('#action-status','recorded');
 await wait('#detail','3 available');
 assert(await page.locator('#borrow:focus').count());
 await audit('borrowed');
 await enter('#back');
 assert(await page.locator('#results button:focus').count());
 await wait('#results','3 available');
 console.log('PASS staff overdue report, settlement and successful retry');
 await logout();await login('jun');await enter('#summary button');await wait('#feedback','Returned');
 await logout();await login('mei');await wait('#summary','Ready for pickup');
 await switchTo('zh');await wait('#summary','B005 已可取书');
 await enter('#summary button');await wait('#feedback','借阅成功');
 await page.setViewportSize({width:320,height:720});
 assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await switchTo('en');await wait('#feedback','recorded');
 assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 assert.deepEqual(errors,[]);
 console.log('PASS FIFO hold notice and collection, 320px account width, no page errors');
 console.log('Browser',browser.version());
 } finally {
 if(browser) await browser.close();
 server.kill();
 }
})().catch(e=>{console.error(e);process.exitCode=1;});
