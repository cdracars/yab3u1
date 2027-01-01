// Local installed-app stress/recovery checks. Uses a fresh profile and real workers.
import {spawn} from 'node:child_process';
import {readFile,writeFile,mkdir,readdir} from 'node:fs/promises';
import {resolve,join} from 'node:path';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const [runtime,installed,fixtures,parrot,output,edge]=process.argv.slice(2);
await mkdir(output);
const {chromium}=await import(pathToFileURL(resolve(runtime)).href);
const child=spawn('python',[join(resolve(installed),'launch.py'),'--no-browser','--port','0']);
child.stderr.resume();
let browser;
const results=[],errors=[];
try {
 const url=await new Promise((yes,no)=>{let text='';const timer=setTimeout(()=>no(Error('launcher timeout')),15000);
 child.on('error',no);child.stdout.on('data',chunk=>{text+=chunk;const m=text.match(/http:\/\/127.0.0.1:\d+\/quick-convert.html/);if(m){clearTimeout(timer);yes(m[0]);}});});
 browser=await chromium.launch({executablePath:edge,headless:true,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const page=await browser.newPage();page.on('pageerror',e=>errors.push(e.message));
 await page.goto(url);
 const entries=(await readdir(fixtures,{recursive:true})).filter(n=>n.endsWith('.3mf')).slice(0,12).map(n=>join(fixtures,n));
 entries.push(parrot,parrot,parrot);
 for(const file of entries){
  console.log('Loading '+file);
  const started=Date.now();
  await page.locator('#convertfile').setInputFiles(resolve(file));
  await page.locator('#convertstatus[data-busy="false"]').waitFor({timeout:90000});
  if(!await page.locator('#convertpick').isVisible()){
   const status=await page.locator('#convertstatus').textContent();
   await writeFile(join(output,'load-failure.json'),JSON.stringify({file,status,results,errors},null,2));
   throw Error('Model did not become ready: '+status);
  }
  results.push({file:file.replaceAll('\\','/').split('/').slice(-2).join('/'),milliseconds:Date.now()-started,
   plates:await page.locator('#convertplate option').count(),status:await page.locator('#convertstatus').textContent()});
 }
 await page.locator('#convertfile').setInputFiles({name:'broken.3mf',mimeType:'application/octet-stream',buffer:Buffer.from('not a zip')});
 await page.locator('#convertstatus[data-busy="false"]').waitFor({timeout:30000});
 const failure=await page.locator('#convertstatus').textContent();assert.match(failure,/error|invalid|zip|could not|failed/i);
 await page.locator('#convertfile').setInputFiles(resolve(entries[0]));
 await page.locator('#convertpick').waitFor({state:'visible',timeout:60000});
 await page.locator('#convertstatus[data-busy="false"]').waitFor({timeout:60000});
 await page.setViewportSize({width:390,height:844});
 assert.equal(await page.locator('#convertfile').count(),1);
 assert.deepEqual(errors,[]);
 await writeFile(join(output,'loads.json'),JSON.stringify({boundary:'installed package; real workers; sequential replacement and error recovery',results,invalidFile:failure,recovered:true,errors},null,2));
 console.log(`${results.length} actual-file loads, invalid ZIP refusal and recovery PASS`);
}finally{await browser?.close();child.kill();}
