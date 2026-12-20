"""Happy Camper daily guest brief (phone-format PDF).
Usage: python3 daily_brief.py <index.html> <YYYY-MM-DD> "<weather line>" <out.pdf> <backpage.pdf or ->
Renders one long phone-width page from the site's DAYS data, then appends the HCI master back page."""
import json,subprocess,sys,html,os,datetime,asyncio
idx,date,weather,out,back=sys.argv[1:6]
here=os.path.dirname(os.path.abspath(__file__))
D=json.loads(subprocess.check_output(['node',os.path.join(here,'extract.js'),idx]))
C,H,DAYS,P=D['CONFIG'],D['HOTELS'],D['DAYS'],D['PLACE_IDS']
day=next((d for d in DAYS if d['date']==date),None)
if not day: sys.exit('no day for '+date)
nxt=next((d for d in DAYS if d['date']>date),None)
e=lambda s:html.escape(str(s or ''),quote=True)
SITE='https://'+C.get('site','donny-deutsch.happycamper.food')
def maps(q):
    from urllib.parse import quote
    pid=P.get(q); return 'https://www.google.com/maps/search/?api=1&query='+quote(q)+('&query_place_id='+pid if pid else '')
def fmt_tel(t):
    t=t or ''
    if t.startswith('+81'): n='0'+t[3:]; return n[:3]+' '+n[3:7]+' '+n[7:] if len(n)==11 else n
    return t
ICON={'restaurant':'Dining','activity':'','hotel':'','transport':'','flight':''}
stops=''
for s in day['stops']:
    hidden=s.get('status')=='suggestion'
    title=e(s.get('title'))
    link=(not hidden) and s.get('q')
    t=('<a href="%s">%s</a>'%(e(maps(s['q'])),title)) if link else title
    alert=('<div class="al">%s</div>'%e(s['alert'])) if s.get('alert') else ''
    badge=s.get('badge') or ''
    cls={'confirmed':'ok','requested':'rq','self-booked':'sb','walk-in':'wk'}.get(s.get('status'),'')
    stops+='<div class="st"><div class="tm">%s</div><div class="bd"><div class="tt">%s %s</div><div class="sb2">%s</div>%s</div></div>'%(
        e(s.get('time')),t,('<span class="bg %s">%s</span>'%(cls,e(badge)) if badge in('Confirmed','Requested','Self-booked','Walk-in') else ''),e(s.get('sub')),alert)
people=''
for k in day.get('people',[]):
    p=C['people'].get(k)
    if not p: continue
    tel=p.get('tel')
    people+='<div class="pp"><b>%s</b> · %s%s</div>'%(e(p.get('display')),e(p.get('role','').split(' · ')[0]),(' · <a href="tel:%s">%s</a>'%(e(tel),e(fmt_tel(tel))) if tel else ' · via Gerhard on WhatsApp'))
g=C['contacts']['gerhard'];tk=C['contacts']['tomoko']
people+='<div class="pp"><b>Happy Camper</b> · <a href="tel:%s">%s</a> (Tomoko-san) · <a href="https://wa.me/%s">WhatsApp Gerhard</a></div>'%(e(tk['tel']),e(fmt_tel(tk['tel'])),e(g['wa']))
counter=any(s.get('type')=='restaurant' and (s.get('counter') or s.get('alert')) for s in day['stops'])
check=('<div class="sec">Before you leave for dinner</div><ul class="ck"><li>Arrival time as above</li><li>No perfume, cologne or scented products, including fabric softener</li><li>Watches and jewellery ready to remove at the counter</li><li>Phone on silent</li></ul>') if counter else ''
hotel=H.get(day.get('hotel') or '',{})
dt=datetime.date.fromisoformat(date)
tom=''
if nxt:
    f=nxt['stops'][0] if nxt['stops'] else {}
    tom='<div class="sec">Tomorrow</div><p><b>%s</b> · %s<br>%s</p>'%(e(datetime.date.fromisoformat(nxt['date']).strftime('%A %-d %B')),e(nxt.get('headline')),('First: %s %s'%(e(f.get('time')),e(f.get('title'))) if f else ''))
names=' · '.join(C['guests'])
doc=f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@page{{margin:0}}
html,body{{background:#F9F6F0}}
body{{margin:0;background:#F9F6F0;font-family:Lora,serif;color:#1A1A1A;font-size:10.5pt;line-height:1.42}}
.wrap{{border:1.2pt solid #C9A84C;outline:0.4pt solid #C9A84C;outline-offset:-4pt;margin:5mm;padding:0 0 4mm}}
.top{{background:#111827;color:#E8EFF8;padding:6mm 6mm 5mm;border-bottom:3pt solid #C9A84C}}
.k{{font-family:Caladea;font-weight:700;color:#C9A84C;letter-spacing:2pt;font-size:8pt;text-transform:uppercase}}
h1{{font-family:Caladea;font-weight:700;color:#FFFFFF;font-size:19pt;line-height:1.15;margin:2mm 0 1.5mm}}
.sub{{font-style:italic;color:#A8BDD4;font-size:9.5pt}}
.in{{padding:0 6mm}}
.sec{{background:#1C1C1C;color:#C9A84C;font-family:Caladea;font-weight:700;font-size:9pt;letter-spacing:1.2pt;text-transform:uppercase;padding:1.6mm 3mm;border-left:3mm solid #C9A84C;margin:5mm 0 2.5mm}}
.wx{{background:#FFFFFF;border:0.6pt solid #E4D9BE;padding:2.5mm 3mm;margin-top:4mm;font-size:9.5pt}}
.st{{display:flex;gap:3mm;padding:2mm 0;border-bottom:0.5pt solid #E4D9BE}}
.tm{{flex:0 0 15mm;font-family:Caladea;font-weight:700;color:#1B2A4A;font-size:10pt}}
.bd{{flex:1}} .tt{{font-weight:700}} .sb2{{color:#55607A;font-size:9pt}}
a{{color:#1B2A4A;text-decoration:none;border-bottom:0.6pt solid #C9A84C}}
.bg{{font-family:Caladea;font-size:7pt;font-weight:700;letter-spacing:.6pt;text-transform:uppercase;padding:.4mm 1.6mm;border-radius:2mm;margin-left:1mm;vertical-align:1pt}}
.bg.ok{{background:#D9EAD3;color:#274E13}} .bg.rq{{background:#CFF7F7;color:#0B5563}} .bg.sb{{background:#F4CCCC;color:#7B1A1A}} .bg.wk{{background:#FFF2CC;color:#7A5B00}}
.al{{font-size:8.5pt;color:#8E1B14;margin-top:1mm}}
.pp{{font-size:9.5pt;margin:1.2mm 0}}
ul.ck{{margin:0;padding-left:4.5mm;font-size:9.5pt}} ul.ck li::marker{{color:#C9A84C}}
.ft{{text-align:center;margin-top:6mm;font-size:8.5pt;color:#55607A}}
.tag{{font-style:italic;color:#C9A84C;font-size:9.5pt}}
</style></head><body><div class="wrap">
<div class="top"><div class="k">Happy Camper · Day {day['dayNum']} of {len(DAYS)}</div>
<h1>Good morning, {e(names.replace(' · ',', ',len(C['guests'])-2).replace(' · ',' & '))}</h1>
<div class="sub">{e(dt.strftime('%A %-d %B %Y'))} · {e(' → '.join(day.get('cities',[])))}{(' · '+e(hotel.get('name'))) if hotel else ''}</div></div>
<div class="in">
<div class="wx"><b>Weather</b> · {e(weather)}</div>
<div class="sec">Today</div>
<p style="margin:0 0 1.5mm"><b>{e(day.get('headline'))}</b></p>
<p style="margin:0;font-size:9.5pt">{e(day.get('notes'))}</p>
<div class="sec">Your day</div>{stops}
{check}
<div class="sec">Your people today</div>{people}
{tom}
<div class="ft">Full details, maps and taxi cards:<br><a href="{SITE}">{SITE.replace('https://','')}</a><br><br>
hello@happycamper.food · +81 90 6158 9006<br><span class="tag">Unlocking Japan, one thoughtful moment at a time</span></div>
</div></div></body></html>"""
tmp=out+'.html';open(tmp,'w',encoding='utf-8').write(doc)
async def render():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={'width':397,'height':800})
        await pg.emulate_media(media='print');await pg.goto('file://'+os.path.abspath(tmp));await pg.wait_for_timeout(300)
        hpx=await pg.evaluate('document.body.scrollHeight')
        mm=max(150,hpx*25.4/96+12)
        from pypdf import PdfReader as _R
        for _ in range(12):
            await pg.pdf(path=out+'.body.pdf',width='105mm',height='%dmm'%mm,print_background=True)
            if len(_R(out+'.body.pdf').pages)==1: break
            mm=mm*1.06
        await b.close()
asyncio.run(render())
from pypdf import PdfReader,PdfWriter
w=PdfWriter()
for pg in PdfReader(out+'.body.pdf').pages: w.add_page(pg)
if back!='-': w.add_page(PdfReader(back).pages[0])
w.add_metadata({'/Title':'Happy Camper daily brief · '+date,'/Author':'Happy Camper'})
with open(out,'wb') as f: w.write(f)
os.remove(out+'.body.pdf');os.remove(tmp)
print('ok',out)
