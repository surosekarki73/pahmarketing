import re,json,os,shutil,re as _re
S='/home/claude/work/'
P=S+'project/'
OUT=S+'site/'
shutil.rmtree(OUT,ignore_errors=True);os.makedirs(OUT+'assets')
for src,dst in [('review-google-badge.png','google-rating.png'),('review-clutch.png','clutch.png'),('review-yelp.png','yelp.png')]:
    shutil.copy('/mnt/user-data/outputs/logos/'+src,OUT+'assets/'+dst)
BLOB={'9854177b52df2c4d6cc49e912bea7d74':'/assets/google-rating.png','0facbc4f24e47e0ef8d6924e438831f7':'/assets/clutch.png','50b2b8de23b5da93b6437eb2748110f0':'/assets/yelp.png'}
GTM_HEAD="""<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);})(window,document,'script','dataLayer','GTM-WTPV7ZLZ');</script>
<!-- End Google Tag Manager -->
"""
GTM_BODY="""<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-WTPV7ZLZ" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) -->
"""
def base(f):
    s=open(P+f).read()
    title=re.search(r'<title>(.*?)</title>',s,re.S).group(1)
    meta=re.search(r'<meta name="description" content="(.*?)">',s).group(1)
    helmet=re.search(r'<helmet>(.*?)</helmet>',s,re.S).group(1)
    body=s[s.find('<x-dc>')+6:s.find('</x-dc>')]
    body=body.replace(helmet.join(['<helmet>','</helmet>']),'')
    body=re.sub(r'<helmet>.*?</helmet>','',body,flags=re.S)
    return s,title,meta,helmet,body
def postprocess(html,slug):
    html=html.replace('<a class="nl" href="/portfolio/">Portfolio</a>','')
    html=_re.sub(r'<article style="background:#fff;border:2px dashed.*?</article>','',html,flags=_re.S)
    html=html.replace('href="/#about"','href="/about-us/"').replace('href="#about"','href="/about-us/"')
    html=html.replace('href="/#contact"','href="/contact/"').replace('href="#contact"','href="/contact/"')
    def fix(m):
        subj=_re.search(r"_subject:'([^']*)'",m.group(0)).group(1)
        js=("var g=function(i){var e=document.getElementById(i);return e?e.value:''};"
        "if(!g('n')||!g('e')){alert('Please enter your name and email.');return}"
        "var b=this;b.disabled=true;b.textContent='Sending...';"
        "var d={name:g('n'),company:g('c'),email:g('e'),phone:g('p'),message:g('m'),_subject:'"+subj+"',_template:'table',_captcha:'false'};"
        "var go=function(){location.href='/thank-you/?name='+encodeURIComponent(d.name)+'&email='+encodeURIComponent(d.email)};"
        "var t=setTimeout(go,4000);"
        "try{fetch('https://formsubmit.co/ajax/surose.work@gmail.com',{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify(d)}).then(function(){clearTimeout(t);go()},function(){clearTimeout(t);go()})}catch(x){go()}")
        return 'onclick="'+js.replace('"','&quot;')+'"'
    html=_re.sub(r'onclick="var g=function.*?"(?= style=)',fix,html,flags=_re.S)
    return html
def page(f,slug,extra_body=None,extra_js=''):
    s,title,meta,helmet,body=base(f)
    if extra_body is not None: body=extra_body
    for k,v in BLOB.items(): body=body.replace('/_blob/'+k,v)
    assert '{{' not in body and '<sc-' not in body,(f,re.findall(r'.{30}\{\{.{30}',body)[:3])
    canon=f'https://pahmarketing.com{slug}'
    html=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
{GTM_HEAD}<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{meta}">
<link rel="canonical" href="{canon}">
{helmet.strip()}
<style>.h,h1,h2,h3{{overflow-wrap:anywhere}}@media(max-width:640px){{h1.h{{font-size:38px!important}}h2.h{{font-size:32px!important}}h3.h{{font-size:26px!important}}.wrap{{padding-left:20px!important;padding-right:20px!important}}}}</style>
</head>
<body>
{GTM_BODY}{body.strip()}
{extra_js}
</body>
</html>
'''
    html=postprocess(html,slug)
    d=OUT+slug.strip('/');os.makedirs(d,exist_ok=True)
    open(os.path.join(d,'index.html'),'w').write(html)
    return html
for f,slug in [('Services.dc.html','/services/'),('SEO.dc.html','/services/seo/'),('LocalSEO.dc.html','/services/local-seo/'),('PPC.dc.html','/services/ppc/'),('WebDesign.dc.html','/services/web-design/'),('SocialMedia.dc.html','/services/social-media-marketing/'),('AboutUs.dc.html','/about-us/'),('ContactUs.dc.html','/contact/'),('Pricing.dc.html','/pricing/'),('Blog.dc.html','/blog/'),('BlogSeoCost.dc.html','/blog/seo-cost/')]:
    page(f,slug)
TYJS="""<script>(function(){var p=new URLSearchParams(location.search),f=document.querySelector('iframe[title^=\\"Schedule\\"]');if(!f)return;var u=new URL(f.src);if(p.get('name'))u.searchParams.set('name',p.get('name'));if(p.get('email'))u.searchParams.set('email',p.get('email'));f.src=u.toString()})();</script>"""
page('ThankYou.dc.html','/thank-you/',extra_js=TYJS)
_ty=open(OUT+'thank-you/index.html').read()
open(OUT+'thank-you/index.html','w').write(_ty.replace('<meta name="description"','<meta name="robots" content="noindex">\n<meta name="description"',1))
# Home
s,title,meta,helmet,body=base('Main.dc.html')
items=json.loads(re.search(r'const items = (\[.*?\]);\n',s,re.S).group(1))
arts={int(n):svg for n,svg in re.findall(r'<sc-if value="\{\{is(\d)\}\}"[^>]*>(<svg.*?</svg>)</sc-if>',body,re.S)}
assert len(arts)==5
a=body.find('<sc-for list="{{tabs}}"');assert a>0
i=body.find('<section id="services"');j=body.find('</section>',i)+10
sec=body[i:j]
check=re.search(r'<svg width="22" height="22".*?</svg>',sec,re.S).group(0)
arrow=re.search(r'<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15.*?</svg>',sec,re.S).group(0)
head=sec[:sec.find('<div style="background:#0B1F33;border-radius:16px')]
tabs="".join(f'<button type="button" class="svc-tab" data-i="{k}" aria-pressed="{"true" if k==0 else "false"}">{it["label"]}</button>' for k,it in enumerate(items))
panels=""
for k,it in enumerate(items):
    bl="".join(f'<li style="display:flex;gap:12px">{check}<span>{b}</span></li>' for b in it['bullets'])
    art=re.sub(r'aria-label="\{\{cur\.alt\}\}"',f'aria-label="{it["alt"]}"',arts[k]) if '{{cur.alt}}' in arts[k] else arts[k]
    panels+=f'''<div class="svc-panel" data-i="{k}"{"" if k==0 else " hidden"} style="flex:999 1 560px;min-width:0;display:flex;flex-wrap:wrap;gap:32px;align-items:flex-start"><div style="flex:1 1 300px;min-width:0;color:#C9D3DE"><h3 class="h" style="margin:0 0 16px;font-size:40px;color:#fff">{it["title"]}</h3><p style="margin:0 0 20px;font-size:18px">{it["desc"]}</p><ul style="list-style:none;margin:0 0 28px;padding:0;display:grid;gap:12px;font-size:17px">{bl}</ul><a href="{it["href"]}" style="display:inline-flex;align-items:center;gap:10px;background:#F26B21;color:#0B1F33;font-weight:600;font-size:18px;padding:16px 24px;border-radius:8px">{it["cta"]} {arrow}</a></div><div style="flex:1 1 300px;min-width:0;position:relative;border-radius:12px;overflow:hidden;aspect-ratio:4/3;background:#16314D">{art}<span style="position:absolute;left:16px;top:16px;background:#0B1F33;color:#F26B21;font-weight:700;font-size:13px;letter-spacing:1.5px;text-transform:uppercase;padding:10px 16px;border-radius:999px">{it["badge"]}</span></div></div>
'''
new=head+f'<div style="background:#0B1F33;border-radius:16px;padding:28px;display:flex;flex-wrap:wrap;gap:32px"><div role="group" aria-label="Services" style="flex:0 0 280px;display:grid;gap:12px;align-content:start;min-width:0">{tabs}</div>{panels}</div></div></section>'
body=body[:i]+new+body[j:]
css='''<style>
.svc-tab{width:100%;min-height:54px;text-align:left;padding:0 20px;border:0;border-radius:8px;background:#16314D;color:#fff;font-size:18px;font-weight:600;font-family:inherit;cursor:pointer}
.svc-tab[aria-pressed="true"]{background:#F26B21;color:#0B1F33}
.svc-panel[hidden]{display:none!important}
</style>'''
js='''<script>
document.querySelectorAll('.svc-tab').forEach(function(b){b.addEventListener('click',function(){var i=b.getAttribute('data-i');document.querySelectorAll('.svc-tab').forEach(function(t){t.setAttribute('aria-pressed',t===b?'true':'false')});document.querySelectorAll('.svc-panel').forEach(function(p){p.hidden=p.getAttribute('data-i')!==i})})});
</script>'''
body=css+body
page('Main.dc.html','/',extra_body=body,extra_js=js)
print(sorted(os.popen(f'cd {OUT} && find . -type f').read().split()))
