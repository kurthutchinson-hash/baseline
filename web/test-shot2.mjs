import {chromium} from 'playwright'
import assert from 'node:assert/strict'
import {pathToFileURL} from 'node:url'
import {resolve} from 'node:path'
const b=await chromium.launch({channel:'msedge'})
try{
for(const width of [390,1440]){
 const p=await b.newPage({viewport:{width,height:900}})
 const errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 p.setDefaultTimeout(3000)
 await p.goto(pathToFileURL(resolve('../SHOT-2/shooting.html')).href)
 assert.deepEqual(errors,[])
 assert.equal(await p.locator('#team option').count(),30)
 assert.equal(await p.locator('#year option').count(),20)
 for(const stage of ['10','25','41','60','all']){
    await p.selectOption('#point',stage)
    for(const window of ['next','play']){
      await p.selectOption('#window',window)
      assert.equal(await p.locator('#forecast tbody tr').count(),8)
      assert.equal(await p.locator('#mae .line').count(),4)
      assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true)
    }
 }
 await p.selectOption('#year','2012')
 await p.selectOption('#stage','60')
 assert.match(await p.innerText('#caption'),/MIA · Champion/)
 assert.match(await p.innerText('#profile'),/—/)
 await p.selectOption('#team','CHA')
 await p.selectOption('#stage','25')
 assert.match(await p.innerText('#caption'),/CHA/)
 assert.equal(await p.locator('#pred tbody tr').count(),8)
 assert(!/NaN|undefined/.test(await p.innerText('body')))
 assert.deepEqual(errors,[])
 console.log('PASS',width)
 await p.close()
}
}finally{await b.close()}
