"""Use the same offline rendering harness to exercise the manual planner and bookmarks."""
import json
from visual_test import render
from backend.tests.test_core import BASE, call

manual=dict(BASE,mode="Manual",delay=150)
script="""
window.fetch=async(url,opts)=>{
 if(!opts)return new Response(JSON.stringify({summary:'Weather unavailable'}))
 const j=JSON.parse(opts.body)
 if(j.mode==='Simulation')return new Response(SAMPLE)
 if(j.first==='D101'&&j.second==='D202'&&j.delay===150&&j.arrival.endsWith('17:00')&&j.departure.endsWith('19:45'))return new Response(RESULT)
 throw Error('Invalid form data')
}
window.addEventListener('load',()=>{
 setTimeout(()=>document.querySelector('.actions button').click(),500)
 setTimeout(()=>{
  const values=['D101','2026-12-17T17:00','150','D202','2026-12-17T19:45','0']
  const setter=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set
  document.querySelectorAll('form input').forEach((el,i)=>{
   if(i>5)return
   setter.call(el,values[i])
   el.dispatchEvent(new Event('input',{bubbles:true}))
  })
 },850)
 setTimeout(()=>document.querySelector('form button.primary').click(),1300)
 setTimeout(()=>{if(document.querySelector('.status h3').textContent==='High risk')document.querySelector('.actions button:last-child').click()},1850)
})
""".replace("SAMPLE",json.dumps(call("/simulate",BASE)["body"])).replace("RESULT",json.dumps(call("/risk/calculate",manual)["body"]))
render(0,"manual",script)
