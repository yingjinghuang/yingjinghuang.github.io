"""Build the portable review file. The deployed pages do not use hash routing."""
from generate import *
import base64,mimetypes
def uri(path):
    f=out/path
    typ=mimetypes.guess_type(f.name)[0] or 'application/octet-stream'
    return 'data:'+typ+';base64,'+base64.b64encode(f.read_bytes()).decode()
css=(out/'assets/style.css').read_text()
css=re.sub(r'url\(((?:fonts|img)/[^)]+)\)',lambda m:'url('+uri('assets/'+m[1])+')',css)
js=(out/'assets/site.js').read_text()
def prepare(s):
    s=re.sub(r'href="@([a-z0-9_/]+)(?:#([\w_-]+))?"',lambda m:'href="#/'+m[1]+(':'+m[2] if m[2] else '')+'"',s)
    s=s.replace('href="assets/pdf/YingjingCV.pdf"', 'href="'+uri('assets/pdf/YingjingCV.pdf')+'" data-cv')
    return re.sub(r'src="(assets/img/[^"]+)"',lambda m:'src="'+uri(m[1])+'"',s)
templates=''.join('<template id="t-'+key+'">'+prepare(page_content(key,title,body))+'</template>' for key,(title,body) in contents().items() if key!='home')
router="""
const main=one('#main'), initial=main.innerHTML;
let pdfURL;
function renderPreview(){
    if(location.hash==="#main")return;
    const [page,focus]=location.hash.slice(2).split(':');
    const template=document.getElementById('t-'+page);
    main.innerHTML=template?template.innerHTML:initial;
    const label=one('h1',main).innerText;
    document.title=template?label+' · Yingjing Huang':'Yingjing Huang';
    all('[data-route]').forEach(a=>{
        if(a.dataset.route===(page||'home').split('/')[0])a.setAttribute('aria-current','page');
        else a.removeAttribute('aria-current');
    });
    if(page==='cv'){
        if(!pdfURL){
            const raw=atob(one('a[data-cv]').href.split(',')[1]);
            pdfURL=URL.createObjectURL(new Blob([Uint8Array.from(raw,c=>c.charCodeAt(0))],{type:'application/pdf'}));
        }
        all('a[data-cv]').forEach(a=>a.href=pdfURL);
    }
    initPapers();
    const target=focus && document.getElementById(focus);
    if(target){
        target.classList.add('landing');
        target.focus({preventScroll:true});
        target.scrollIntoView();
    }
    else window.scrollTo(0,0);
}
one('.skip').addEventListener('click',e=>{
    e.preventDefault();main.tabIndex=-1;main.focus();main.scrollIntoView();
});
window.addEventListener('hashchange',renderPreview);
renderPreview();
"""
licenses='\n'.join(f.read_text() for f in (out/'assets/fonts').glob('*txt'))
html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Yingjing Huang</title><link rel="icon" type="image/svg+xml" href="'''+uri('assets/img/compass.svg')+'''"><style>'''+css+'</style></head><body>'+prepare(header()+'<main id="main">'+home()+'</main>'+footer())+templates+'<script>'+js+router+'</script><template>'+esc(licenses)+'</template></body></html>'
(root/'Yingjing_Huang_Preview.html').write_text(html,encoding='utf-8')

