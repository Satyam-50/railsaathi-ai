"""Render production assets in Edge with offline fixture responses from Lambda."""
import json
import re
import subprocess
import tempfile
from pathlib import Path
from backend.tests.test_core import BASE, call

root = Path("frontend/out").resolve()
html = (root/"index.html").read_text(encoding="utf8")
html = html.replace('"/_next/', '"'+root.as_uri()+'/_next/')
css = next((root/"_next/static/css").glob("*.css")).read_text(encoding="utf8")
css = css.replace("/winter.svg",(root/"winter.svg").as_uri())
html = re.sub('<link rel="stylesheet"[^>]+>',lambda _: "<style>"+css+"</style>",html)
Path("docs").mkdir(exist_ok=True)
fixtures = {}
for delay,pace,age in [(0,"Standard",0),(150,"Standard",0),(150,"Wheelchair",0),(150,"Wheelchair",35)]:
    fixtures[f"{delay}/{pace}/{age}"]=json.loads(call("/simulate",dict(BASE,delay=delay,pace=pace,age=age))["body"])
script = """
const fixtures = FIXTURES
window.fetch=async(url,opts)=>{
 const j=JSON.parse(opts.body)
 return new Response(JSON.stringify(fixtures[[j.delay,j.pace,j.age].join('/')]))
}
window.addEventListener('load',()=>{
 let step=0
 const timer=setInterval(()=>{
  const status=document.querySelector('.status h3')?.textContent
  if(!status)return
  if(document.documentElement.scrollWidth>innerWidth)document.body.style.border='8px solid red'
  if(step>=TARGET){clearInterval(timer);return}
  if(step===0&&status==='Comfortable') document.querySelectorAll('.chips button')[3].click()
  else if(step===1&&status==='High risk'){
    const el=document.querySelector('#lab select')
    el.value='Wheelchair'
    el.dispatchEvent(new Event('change',{bubbles:true}))
  }else if(step===2&&document.querySelector('.metrics')?.textContent.includes('50 min'))document.querySelector('#lab button:last-of-type[aria-pressed] + button, #lab [aria-pressed] + button').click()
  else if(step===3&&status==='Uncertain')document.querySelector('#lab [aria-pressed] + button').click()
  else return
  step++
 },300)
})
""".replace("FIXTURES",json.dumps(fixtures))
def render(step,name,script):
    mobile=name=="mobile"
    size="360,2050" if mobile else "1440,1350"
    page=html.replace("<head>","<head><script>"+script.replace("TARGET",str(0 if mobile else step))+"</script>")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True,dir=Path.cwd()) as d:
        f=Path(d)/"index.html"
        f.write_text(page,encoding="utf8")
        if mobile:
            f=Path(d)/"frame.html"
            f.write_text('<body style="margin:0"><iframe style="border:0" width="360" height="2050" src="index.html"></iframe>')
        subprocess.run([r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe","--headless","--disable-gpu","--disable-crash-reporter","--noerrdialogs",
            "--user-data-dir="+d,"--no-first-run","--hide-scrollbars","--virtual-time-budget=4000",
            "--window-size="+size,"--screenshot="+str(Path("docs",name+".png").resolve()),f.as_uri()],timeout=30,check=True)

if __name__=="__main__":
    for step,name in enumerate(["desktop","delay","assistance","stale","restored","mobile"]):
        variant = script
        if name == "mobile":
            variant = script.replace("clearInterval(timer);return", "clearInterval(timer);document.querySelector('.tools button').click();return")
        render(step,name,variant)

