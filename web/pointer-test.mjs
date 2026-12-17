import {chromium} from 'playwright'
import assert from 'node:assert/strict'
const b=await chromium.launch({channel:'msedge',headless:true})
try {
for(const width of [1440,390]){
 const p=await b.newPage({viewport:{width,height:820},hasTouch:width===390})
 await p.goto((process.env.URL||'https://baseline.qsaf.net/')+'#Playoff-Simulator')
 await p.getByRole('status').filter({hasText:'complete'}).waitFor()
 const s=p.getByRole('slider').first()
 const box=await s.boundingBox()
 const x=box.x+box.width*.85,y=box.y+box.height/2
 if(width===390)await p.touchscreen.tap(x,y)
 else{
 await p.mouse.move(box.x+box.width/2,y)
 await p.mouse.down()
 await p.mouse.move(x,y,{steps:18})
 await p.mouse.up()
 }
 await p.getByRole('status').filter({hasText:'paired simulations'}).waitFor({timeout:6000})
 assert(Number(await s.inputValue())>0)
 const row=await p.locator('.values tbody tr').first().locator('td').allTextContents()
 assert(+row[2]>+row[1])
 console.log(width,await s.inputValue(),row)
 await p.close()
}
}finally{await b.close()}
