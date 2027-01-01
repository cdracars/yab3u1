// Actual extracted ZIP, real launcher, browser workers, multicolor download and Studio.
// node tools/check-fork-release-browser.mjs playwright.mjs package parrot.3mf library.json new-output edge.exe
import assert from 'node:assert/strict';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {resolve,join} from 'node:path';
import {pathToFileURL} from 'node:url';
import {spawn} from 'node:child_process';
import {readZip} from '../web/zip.js';
const [runtime,packagePath,inputPath,libraryPath,outputPath,executable]=process.argv.slice(2);
if(!executable)throw Error('usage: playwright.mjs package parrot.3mf library.json new-output browser.exe');
const {chromium}=await import(pathToFileURL(resolve(runtime)).href);
const output=resolve(outputPath);await mkdir(output);
const child=spawn(process.platform==='win32'?'python':'python3',[join(resolve(packagePath),'launch.py'),'--no-browser','--port','0'],{cwd:output,stdio:['ignore','pipe','pipe']});
let browser,log='';child.stderr.on('data',chunk=>{log+=chunk;});
try {
 const url=await new Promise((accept,reject)=>{
  const timer=setTimeout(()=>reject(Error('Launcher did not start: '+log)),15000);
  child.on('error',error=>{clearTimeout(timer);reject(error);});
  child.on('exit',code=>{clearTimeout(timer);reject(Error('Launcher exited: '+code+' '+log));});
  let text='';child.stdout.on('data',chunk=>{text+=chunk;const found=text.match(/http:\/\/127\.0\.0\.1:\d+\/quick-convert\.html/);if(found){clearTimeout(timer);accept(found[0]);}});
 });
 browser=await chromium.launch({executablePath:resolve(executable),headless:true,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const page=await browser.newPage({viewport:{width:1440,height:1000},acceptDownloads:true});
 const errors=[],failures=[];page.on('pageerror',error=>errors.push(error.message));
 page.on('response',response=>{if(response.status()>=400&&response.url().startsWith(new URL(url).origin))failures.push(response.url());});
 await page.goto(url);assert.match(await page.title(),/Dracars 3MF/);
 assert.equal(await page.locator('.fork-notice').count(),1);
 const library=JSON.parse(await readFile(resolve(libraryPath),'utf8'));
 await page.evaluate(value=>localStorage.setItem('yab3d-printer-targets-v1',JSON.stringify(value)),library);
 await page.reload();
 await page.locator('#convertfile').setInputFiles(resolve(inputPath));
 try {await page.locator('#convertpick').waitFor({state:'visible',timeout:60000});}
 catch(error){await writeFile(join(output,'load-failure.json'),JSON.stringify({errors,status:await page.locator('#convertstatus').textContent(),log},null,2));throw error;}
 await page.locator('#convertstatus[data-busy="false"]').waitFor({timeout:60000});
 const panel=page.locator('#savedprintertargets');await panel.locator('summary').click();
 await panel.locator('[data-targets="group"]').selectOption({label:'Workshop'});
 const event=page.waitForEvent('download',{timeout:120000});
 await panel.locator('[data-targets="export"]').click();
 const download=await event;await download.saveAs(join(output,download.suggestedFilename()));
 const status=await panel.locator('[data-targets="status"]').textContent();
 assert.match(status,/2 projects saved; 2 skipped/);
 const members=await readZip(new Uint8Array(await readFile(join(output,download.suggestedFilename()))));
 const report=new TextDecoder().decode(members.get('export-report.txt'));
 assert.equal((report.match(/SKIPPED /g)||[]).length,2);
 assert.match(report,/Native Gradients fork/);
 await page.goto(new URL('/index.html',url).href);
 await page.frameLocator('iframe[title="Conversion workspace"]').locator('body[data-mounted]').waitFor({timeout:60000});
 assert.match(await page.title(),/Dracars 3MF Workbench/);
 await page.locator('#whats-new').click();
 await page.locator('#news-list').filter({hasText:'0.1.0-beta.1'}).waitFor({timeout:15000});
 assert.match(await page.locator('#news-list').textContent(),/0.1.0-beta.1/);
 await page.locator('#news-dialog .close').click();
 await page.locator('.project-menu summary').click();
 await page.locator('#help').click();assert.equal(await page.locator('#help-dialog').isVisible(),true);
 assert.match(await page.locator('#help-dialog').textContent(),/Independent Dracars beta/);
 assert.deepEqual(errors,[]);assert.deepEqual(failures,[]);
 await writeFile(join(output,'release-browser.json'),JSON.stringify({browser:browser.version(),
  boundary:'extracted ZIP through bundled Python launcher; headless Edge with real workers',
  bundle:download.suggestedFilename(),status,steps:['local launcher started from unrelated working directory',
   'fork title and limits visible','restored saved library','actual nonlinear painted parrot exported for two Bambu printers',
   'two incompatible stock Snapmaker targets explicitly skipped','Studio loaded real embedded converter',
   'fork release notes and help opened'],errors,failedLocalResponses:failures},null,2)+'\n');
 console.log('Packaged launcher, painted multicolor export, explicit stock refusal and Studio PASS');
} finally {await browser?.close();child.kill();}
