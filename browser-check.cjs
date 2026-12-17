// Run from the project root after installing playwright-core locally.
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
 browser=await chromium.launch({channel:process.env.G6_BROWSER || 'chrome',headless:true});
 const page=await browser.newPage({viewport:{width:1100,height:780}});
 page.setDefaultTimeout(5000);
 const errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 const press=k=>page.keyboard.press(k);
 async function tab(selector) {
   for(let i=0;i<35;i++){
     if(await page.evaluate(s=>document.activeElement.matches(s),selector)) return;
     await press('Tab');
   }
   throw Error('Not reachable: '+selector);
 }
 async function type(selector,t){ await tab(selector); await press('Control+a');await page.keyboard.insertText(t);}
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
 await search('unmatched-xyz');await wait('#status','No records');
 await search('x'.repeat(121));await wait('#status','too long');
 await search('accessibility');await wait('#status','2 results');
 await enter('#results li:nth-child(2) button');await wait('#detail-title','Web Accessibility');
 assert(await page.locator('#detail-title').evaluate(e=>e===document.activeElement));
 await enter('#back');
 assert(await page.locator('#results li:nth-child(2) button').evaluate(e=>e===document.activeElement));
 console.log('PASS skip link, blank/absent/overlong recovery, second-result focus restoration');
 await login('reader');
 await enter('#summary button');await wait('#feedback','Late fee CNY 62');
 await search('web accessibility');await enter('#results button');await wait('#detail-title','Web Accessibility');
 await enter('#borrow');await wait('#feedback','Borrowing paused');
 console.log('PASS late return and CNY 62 block');
 await logout();await login('desk');
 await wait('#summary','jun');page.once('dialog',d=>d.accept());
 await enter('#summary button');await wait('#feedback','settlement');
 await logout();await login('reader');await search('web accessibility');await enter('#results button');
 await wait('#detail-title','Web Accessibility');await enter('#borrow');await wait('#feedback','recorded');
 console.log('PASS staff overdue report, settlement and successful retry');
 await logout();await login('jun');await enter('#summary button');await wait('#feedback','Returned');
 await logout();await login('mei');await wait('#summary','Ready for pickup');
 await enter('#summary button');await wait('#feedback','recorded');
 await page.setViewportSize({width:320,height:720});
 assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 assert.deepEqual(errors,[]);
 console.log('PASS FIFO hold notice and collection, 320px account width, no page errors');
 console.log('Browser',browser.version());
 } finally {
 if(browser) await browser.close();
 server.kill();
 }
})().catch(e=>{console.error(e);process.exitCode=1;});

