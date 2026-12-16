"""Refresh static HTML locally with Python 3.10+ and the standard library."""
from html import escape as esc
from datetime import date
from pathlib import Path
from hashlib import sha256
from image_sizes import image_attrs
import json, re
root=Path(__file__).resolve().parent
out=root/'dist'
content=root/'content'
base='https://yingjinghuang.github.io/'
def asset_url(path):
    version=sha256((out/path).read_bytes()).hexdigest()[:12]
    return f'{path}?v={version}'
def data(key):
    return json.loads((content/(key+'.json')).read_text(encoding="utf-8"))
person=data('profile')
social=person["links"]
news=sorted(data('news'),key=lambda a:a['date'],reverse=True)
pages=dict(home="Home",publications="Publications",grants="Grants",teaching="Teaching",talks="Talks",news="News",experiences="Experience",awards="Awards",services="Service",cv="CV")
main_nav=('home','publications','grants','teaching','talks','news')
more_nav=('experiences','awards','services')
icons={
"video":'<circle cx="12" cy="12" r="9.5"/><path d="M10 8.5v7l6-3.5Z" fill="currentColor" stroke-width="1.25"/>',
"publication":'<path d="M12 6.5C9 4.5 5.5 4 2 4.7v14c3.5-.7 7-.2 10 1.8 3-2 6.5-2.5 10-1.8v-14c-3.5-.7-7-.2-10 1.8Zm0 0v14"/>',
"microphone":'<rect x="8.5" y="2" width="7" height="13" rx="3.5"/><path d="M5 10v1.5a7 7 0 0 0 14 0V10M12 18.5V22m-4 0h8"/>',
"webinar":'<rect x="2" y="3" width="20" height="15" rx="2"/><path d="m10 7 5.5 3.5L10 14zM12 18v3m-4 0h8"/>',
"travel":'<path d="M21 3c-1-1-3-.4-4.3.9l-4.5 4.5-8.1-1.6-1.6 1.6 6.7 3.2-3.8 4.6-2.6.1-1.1 1.1 3.1 1.8 1.8 3.1 1.1-1.1.1-2.6 4.6-3.8 3.2 6.7 1.6-1.6-1.6-8.1 4.5-4.5C21.4 6 22 4 21 3Z"/>',
"fellowship":'<circle cx="12" cy="9" r="6.5"/><path d="M8 14.5 6 22l6-3 6 3-2-7.5M9.5 9l1.7 1.7L15 7"/>',
"scholarship":'<path d="m2 9 10-5 10 5-10 5zM6 11v5q6 5 12 0v-5M22 9v7"/>',
"distinction":'<path d="M6 3h12v5c0 4-2.5 7-6 7s-6-3-6-7zM6 5H2c0 5 2 7 6 7m10-7h4c0 5-2 7-6 7M12 15v4m-5 2h10m-8 0 1-2h4l1 2"/>',
"forward":'<path d="M4 12h16m-7-7 7 7-7 7"/>',
"outward":'<path d="M5 19 19 5M6 5h13v13"/>',
"wall":'<path d="M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z" />',
"list":'<path d="M8 5h13M8 12h13M8 19h13M3 5h.2M3 12h.2M3 19h.2" stroke-width="2.2"/>',
"doi":'<path d="M10 14l4-4M7.5 10.5 5 13a4.25 4.25 0 0 0 6 6l3-3M16.5 13.5 19 11a4.25 4.25 0 0 0-6-6l-3 3" stroke-width="2.2"/>',
"pdf":'<path d="M5 3h10l4 4v14H5zM14 3v5h5M12 10v7m-3-3 3 3 3-3"/>',
"slides":'<path d="M2 4h20M4 4v12h16V4M12 16v5m-4 0 4-3 4 3M7 12l3-3 3 2 4-4"/>',
"poster":'<rect x="4" y="2.5" width="16" height="19" rx="1.5"/><path d="M8 7h8M8 11h3v6H8zM14 11h2m-2 3h2m-2 3h2"/>',
"cite":'<path fill="currentColor" stroke="none" d="M3 5.5h7.5V12c0 4.3-2.6 6.7-6.7 7.5v-2.8c2.3-.7 3.2-1.8 3.4-3.7H3zm10.5 0H21V12c0 4.3-2.6 6.7-6.7 7.5v-2.8c2.3-.7 3.2-1.8 3.4-3.7h-4.2z"/>',
"website":'<circle cx="12" cy="12" r="9.5"/><ellipse cx="12" cy="12" rx="4.3" ry="9.5"/><path d="M3 12h18"/>',
"code":'<path d="m7.5 7-5 5 5 5m9-10 5 5-5 5M14 4l-4 16" stroke-width="2"/>',
"dataset":'<ellipse cx="12" cy="5.5" rx="8" ry="3"/><path d="M4 5.5v13c0 4 16 4 16 0v-13M4 12c0 4 16 4 16 0"/>',
"copy":'<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M16 5V4a1 1 0 0 0-1-1H5a2 2 0 0 0-2 2v10a1 1 0 0 0 1 1h1"/>',
"check":'<path d="m4 12 5 5L20 6" stroke-width="2.4"/>',
"email":'<rect x="2" y="4.5" width="20" height="15" rx="2.6"/><path d="m3 6 9 7 9-7"/>',
"google scholar":'<path d="M1 9L12 3 23 9 12 15Z" fill="currentColor"/><path d="M5 11.5v5q7 6 14 0v-5M22 10v7"/>',
"github":'<path fill="currentColor" stroke="none" d="M12 .7a11.5 11.5 0 0 0-3.63 22.42c.58.1.79-.25.79-.56v-2.14c-3.21.7-3.89-1.36-3.89-1.36-.52-1.34-1.28-1.7-1.28-1.7-1.05-.72.08-.71.08-.71 1.16.08 1.77 1.19 1.77 1.19 1.03 1.77 2.71 1.26 3.37.97.1-.75.4-1.26.74-1.55-2.56-.29-5.26-1.28-5.26-5.7 0-1.26.45-2.3 1.19-3.11-.12-.29-.52-1.47.11-3.06 0 0 .97-.31 3.17 1.19 1.84-.5 3.83-.5 5.77 0 2.2-1.5 3.17-1.19 3.17-1.19.63 1.59.23 2.77.11 3.06.74.81 1.19 1.85 1.19 3.11 0 4.43-2.71 5.4-5.28 5.69.42.36.79 1.06.79 2.15v3.16c0 .31.21.67.8.56A11.5 11.5 0 0 0 12 .7Z"/>',
"linkedin":'<path stroke="none" fill="currentColor" fill-rule="evenodd" d="M3.55 1.5h16.9A2.05 2.05 0 0 1 22.5 3.55v16.9a2.05 2.05 0 0 1-2.05 2.05H3.55a2.05 2.05 0 0 1-2.05-2.05V3.55A2.05 2.05 0 0 1 3.55 1.5ZM4.8 9.5h3v9.95h-3zM6.3 4.55a1.76 1.76 0 1 0 0 3.52 1.76 1.76 0 0 0 0-3.52ZM10 9.5v9.95h3v-4.92c0-1.42.25-2.68 1.94-2.68 1.66 0 1.7 1.52 1.7 2.78v4.82h3.04v-5.48c0-2.7-.58-4.73-3.68-4.73a3.25 3.25 0 0 0-3.07 1.7V9.5z"/>',
"researchgate":'<path d="M4.6 20V6h4.8a4.1 4.1 0 0 1 0 8.2H5m4.2 0 5.2 5.8M2.5 20h4.2M2.5 6h2.1M13 20h3.5M21 4a3.25 3.25 0 1 0 .1 4.8V6.6h-2.2" stroke-width="1.85"/>',
"orcid":'<circle cx="12" cy="12" r="10.5"/><path d="M7.5 10v6.5m0-10v.1M11 8v8.5h2.5a4.25 4.25 0 0 0 0-8.5Z"/>',
"cv":'<path d="M5 2h10l4 4v16H5zM14 2v5h5M9 11h6M9 15h6"/>',
"menu":'<path d="M3 5H21M3 12H21M3 19H21"/>',
"down":'<path d="m6 9 6 6 6-6"/>',
"moon":'<path d="M21 13A9 9 0 1 1 11 3a7.5 7.5 0 0 0 10 10Z"/>',
"sun":'<circle cx="12" cy="12" r="4"/><path d="M12 1v3m0 16v3M1 12h3m16 0h3M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2"/>',
"search":'<circle cx="10.5" cy="10.5" r="7"/><path d="m16 16 6 6"/>'}
def icon(n):
    return f'<svg class="icon {n.split()[0]}" width="20" height="20" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">{icons[n]}</svg>'
def links(d):
    return '<div class="links">'+''.join(f'<a href="{esc(url)}">{esc(title)}</a>' for title,url in d.items())+'</div>' if d else ''
def contacts(include_researchgate=False):
    labels=['Google Scholar','GitHub','ORCID','LinkedIn']
    if include_researchgate:labels.append('ResearchGate')
    return [('Email','mailto:'+person['email'])]+[(k,social[k]) for k in labels if social.get(k)]
def bio_links():
    return '<div class="social">'+''.join(f'<a href="{esc(url)}">{icon(k.lower())}{k}</a>' for k,url in contacts(True))+'</div>'
def nav(k):
    return f'<a data-route="{k}" href="@{k}">'+(icon('cv') if k=='cv' else '')+pages[k]+'</a>'
def header():
    return f'''<a href="#main" class="skip">Skip to content</a><header><div class="wrap bar">
    <a class="brand" href="@home"><img src="assets/img/compass.svg" width="34" height="34" alt="">{person["name"]}</a>
    <nav id="nav" aria-label="Main">{''.join(nav(k) for k in main_nav)}
    <details class="more"><summary>More {icon("down")}</summary><div>{''.join(nav(k) for k in more_nav)}</div></details>{nav('cv')}</nav>
    <button class="theme" type="button" aria-label="Dark mode" title="Toggle light and dark mode" aria-pressed="false">{icon("moon")}{icon("sun")}</button>
    <button type="button" class="menu" aria-label="Navigation" aria-expanded="false" aria-controls="nav">{icon("menu")}</button></div></header>'''
def footer():
    return f'<footer><small>© {date.today().year} {esc(person["name"])}</small></footer>'
def day(d):
    return date.fromisoformat(d).strftime('%b %d, %Y').replace(' 0',' ')
def author_roles(first_author,co_first,corresponding):
    roles=[]
    if first_author==person['name'] or co_first:roles.append('first')
    if corresponding:roles.append('corresponding')
    return roles or ['other']
def read_papers():
    # The bibliography uses one field per line, as in the original site.
    papers={}
    for raw in re.split(r'(?=^@)',(content/'papers.bib').read_text(encoding='utf-8'),flags=re.M):
        if not raw.strip():continue
        typ,key=re.match(r'@(\w+)\{([^,]+),',raw).groups()
        f=dict(re.findall(r'^\s*([\w]+)\s*=\s*(.+?)(?:,)?\s*$',raw,flags=re.M))
        f={k:v.strip(' {}"').replace('{','').replace('}','').replace(chr(96)*2,'“').replace("''","”").replace('--','–') for k,v in f.items()}
        assert key not in papers and {'title','author','year'}<=f.keys(),key
        if not ('journal' in f or 'booktitle' in f) or re.search('preprint|arxiv|under review|forthcoming|in press',raw,re.I):
            raise ValueError(f'Check publication status for {key} before adding to the public bibliography')
        auth=[' '.join(reversed([p.strip() for p in a.split(',')])) for a in f['author'].split(' and ')]
        for flag in ('co_first','corresponding'):
            value=f.get(flag,'false').casefold()
            if value not in ('true','false'):raise ValueError(f'Invalid {flag} for {key}')
            f[flag]=value=='true'
        f['roles']=author_roles(auth[0],f['co_first'],f['corresponding'])
        clean=[x for x in raw.strip().splitlines() if not re.match(r'\s*(bibtex_show|version|alias|pdf|co_first|selected|preview|abbr|code|website|dataset|highlight|finding|artwork|corresponding)\s*=',x)]
        f.update(id=key,bib='\n'.join(clean).replace(',\n}', '\n}'),names=', '.join(auth),kind='Conference' if typ=='inproceedings' else 'Journal',venue=f.get('journal') or f.get('booktitle'))
        papers[key]=f
    return dict(sorted(papers.items(),key=lambda i:i[1]['year'],reverse=True))
papers=read_papers()
def read_talks():
    """Keep the event and its publication linked to the same presentation file."""
    groups=data('talks')
    materials={}
    for group in groups:
        for event in group['contents']:
            if 'paper' not in event:continue
            key=event['paper']
            paper=papers[key]
            event.setdefault('title',paper['title'])
            event['publication']='@publications#'+key
            for kind in ('slides','poster'):
                if kind in event:
                    materials.setdefault(key,[]).append((kind,event[kind]))
    return groups,materials
talk_groups,materials=read_talks()
def read_highlights():
    """Home page order is independent of the order of the bibliography."""
    items=data('highlights')
    for item in items:
        paper=papers[item['paper']]
        item['link']=paper['website'] if item.get('link_to_site') else '@publications#'+paper['id']
        item['title']=paper['title']
        item['venue']=item.get('short_venue',paper['venue'])
        item['year']=paper['year']
        paper['highlight']=item['highlight']
    return items
highlights=read_highlights()
def live_doi(p):
    # For public conference versions, keep assigned identifiers in BibTeX.
    # Link the released manuscript until the proceedings DOI resolves.
    return p.get('doi') and not p.get('version')
def mainlink(p):
    if live_doi(p):return 'https://doi.org/'+p['doi']
    return p.get('url') or p['pdf']
def section(label,key):
    return f'<div class="section-title"><h2>{label}</h2><a href="@{key}">All {pages[key].lower()}</a></div>'
def highlight(item):
    arrow=icon('outward' if item.get('link_to_site') else 'forward')
    return f'''<article class="mini">
      <img width="180" height="120" alt="" src="assets/img/{esc(item['artwork'])}">
      <h3 class="study-heading"><a href="{esc(item['link'])}">{esc(item['highlight'])}{arrow}</a></h3>
      <div class="study-citation">
        <cite>{esc(item['title'])}</cite>
        <p>{esc(item['venue'])} · {esc(item['year'])}</p>
      </div>
      <p class="finding">{esc(item['finding'])}</p>
    </article>'''
def introduction():
    """Format the original biography with its emphasis and external links."""
    result=[]
    for paragraph in person['introduction']:
        text=esc(paragraph)
        text=text.replace('{name}',esc(person['name'])).replace('{chinese}',esc(person['chinese']))
        text=re.sub(r'\[([^\]]+)\]\((https?://[^) ]+)\)',r'<a href="\2">\1</a>',text)
        text=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',text)
        text=re.sub(r'\(([\u3400-\u9FFF]+)\)',r'<span class="han">(<span lang="zh-Hans">\1</span>)</span>',text)
        result.append('<p>'+text+'</p>')
    return ''.join(result)
def contact_icons():
    return '<div class="contact">'+''.join(f'<a href="{esc(url)}" aria-label="{label}" title="{label}">{icon(label.lower())}</a>' for label,url in contacts())+'</div>'
def decorate(text):
    # The news text already conveys the meaning of its decorative emoji.
    return re.sub(r'[\U0001F300-\U0001FAFF\u231a-\u23ff\u2600-\u27bf\ufe0f]+',
                  r'<span class="emoji" aria-hidden="true">\g<0></span>', text)
def news_lead(n):
    return decorate(esc(n['emoji']))+'&nbsp;' if n.get('emoji') else ''
def news_summary(n):
    title=n.get('title')
    body=n.get('summary') or (f'<a href="@news/{n["id"]}">{esc(title)}</a>' if title else n['text'])
    return news_lead(n)+decorate(body)
def home():
    updates=''.join(f'<article class="short"><time datetime="{n["date"]}">{day(n["date"])}</time><div>{news_summary(n)}</div></article>' for n in news[:4])
    return f'''<div class="hero"><div class="wrap intro">
      <div class="identity">
        <div class="portrait"><img src="assets/img/prof_pic.jpg" width="256" height="256" alt=""></div>
        <h1>{esc(person["name"])}</h1>
        <p>{esc(person["role"])}<br><a href="{esc(person['institutionURL'])}">{esc(person["institution"])}</a></p>
        {contact_icons()}
      </div>
      <div class="bio">{introduction()}</div>
      </div></div>
      <div class="wrap home-sections"><section id="latest-news">{section('News','news')}{updates}</section>
      <section id="highlights">{section('Research Highlights','publications')}{''.join(highlight(p) for p in highlights)}</section></div>'''
def control(key,label,*,url=None,body=None):
    attrs=f'class="tool" aria-label="{esc(label)}" data-hint="{esc(label)}"'
    if url:
        return f'<a {attrs} href="{esc(url)}">{icon(key)}</a>'
    return f'<details class="pop"><summary {attrs}>{icon(key)}</summary><div class="pane">{body}</div></details>'
def paper_actions(p):
    controls=[]
    for key,label,prefix in [('doi','Open DOI','https://doi.org/'),('pdf','Open PDF','')]:
        if key=='doi' and not live_doi(p):continue
        if p.get(key):controls.append(control(key,label,url=prefix+p[key]))
    copy=f'''<div class="clip"><span aria-live="polite"></span><button hidden class="tool copy" type="button" aria-label="Copy BibTeX" data-hint="Copy BibTeX">{icon('copy')}{icon('check')}</button></div>'''
    controls.append(control('cite','BibTeX',body=copy+'<pre>'+esc(p['bib'])+'</pre>'))
    for kind,url in materials.get(p['id'],[]):
        controls.append(control(kind,'Open '+kind+' (PDF)',url=url))
    for key,label in [('website','Study website'),('code','Source code'),('dataset','Research data')]:
        if p.get(key):controls.append(control(key,label,url=p[key]))
    return ''.join(controls)
def citation(p):
    label=p["kind"]
    venue=esc(p['venue'])
    version=' · '+esc(p['version']) if p.get('version') else ''
    title=esc(p['title'])
    main=esc(mainlink(p))
    name=esc(person['name'])
    notes=[note for key,note in [('co_first','co-first author'),('corresponding','corresponding author')] if p[key]]
    note=' ('+', '.join(notes)+')' if notes else ''
    author=esc(p['names']).replace(name,f'<strong>{name}</strong>{note}')
    return f'''<article class="paper" tabindex="-1" id="{p['id']}" data-year="{p['year']}" data-kind="{label}" data-roles="{' '.join(p['roles'])}" data-search="{esc(p.get("doi",""))} {esc(p.get("abbr",""))} {esc(p.get("highlight",""))} {esc(p.get("alias",""))}">
      <h3><a href="{main}">{title}</a></h3><p class="authors">{author}</p>
      <p class="venue">{venue} · {p['year']}{version}</p><div class="actions">{paper_actions(p)}</div></article>'''
def publications():
    years=sorted({p['year'] for p in papers.values()},reverse=True)
    filters=f'''<form class="filters" hidden role="search">
      <label>{icon("search")}<input type="search" aria-label="Search publications" placeholder="Title, author, venue or DOI"></label>
      <select aria-label="Year" name="year"><option value="">All years</option>{''.join('<option>'+y+'</option>' for y in years)}</select>
      <select aria-label="Publication type" name="kind"><option value="">All types</option><option>Journal</option><option>Conference</option></select>
      <select aria-label="Author role" name="authorship">
        <option value="">All author roles</option>
        <option value="first">First or co-first author</option>
        <option value="corresponding">Corresponding author</option>
        <option value="other">Other co-author</option>
      </select>
      <button type="reset">Reset</button></form>
      <p id="count" aria-live="polite"></p>'''
    items=''.join(f'''<section class="year-group"><h2>{y}</h2><div>{''.join(citation(p) for p in papers.values() if p["year"]==y)}</div></section>''' for y in years)
    pts=''.join(row(t['year'],t['title'],t['authors'],t['reference'],t['links']) for t in data('patents'))
    return filters+items+'<section id="patents"><h2>Granted patents</h2>'+pts+'</section>'
def row(when,title,desc='',detail='',urls=None):
    return f'''<article class="entry"><span>{esc(str(when))}</span><div><h3>{esc(title)}</h3>
      {('<p>'+desc+'</p>') if desc else ''}{('<p class="minor">'+detail+'</p>') if detail else ''}{links(urls)}</div></article>'''
def teaching():
    courses=''.join(illustrated_entry('activity institution',mark(x['logo'],(48,48)),
                    x['term'],x['name'],x['institution'],x['role'],x['links']) for x in data('teaching'))
    students=''.join(illustrated_entry('activity supervision',icon('scholarship'),
                     x['term'],x['name'],x['degree'],x['role']) for x in data('supervision'))
    return '<h2>Courses</h2>'+courses+'<h2>Student supervision</h2>'+students
def talk_actions(event):
    controls=[control(item.get('icon','website'),item['linkname'],url=item['link'])
              for item in event.get('linkitems',[])]
    for kind in ('slides','poster'):
        if kind in event:controls.append(control(kind,'Open '+kind+' (PDF)',url=event[kind]))
    if 'publication' in event:
        controls.append(control('publication','View publication',url=event['publication']))
    return '<div class="actions">'+''.join(controls)+'</div>' if controls else ''
def talks():
    def item(event,group_icon):
        symbol=event.get('icon',group_icon)
        return illustrated_entry('activity '+symbol,icon(symbol),event['description'][0],
                                 event['title'],event['institution'],esc(event['location']),
                                 actions=talk_actions(event))
    return ''.join('<h2>'+esc(g['title'])+'</h2>'+''.join(item(x,g['icon']) for x in g['contents']) for g in talk_groups)
def mark(filename,box=(60,56)):
    src='assets/img/marks/'+filename
    return f'<img {image_attrs(out/src,*box)} src="{esc(src)}" alt="" decoding="async">'
def illustrated_entry(style, image, when, title, description, detail='', urls=None, *, actions=''):
    detail_html=f'<p class="minor">{detail}</p>' if detail else ''
    return f'''<article class="record {style}">
      <div class="emblem" aria-hidden="true">{image}</div>
      <span class="date">{esc(when)}</span>
      <div class="record-text"><h3>{esc(title)}</h3><p>{esc(description)}</p>{detail_html}{links(urls)}{actions}</div>
    </article>'''
def background(x,compact=False):
    if compact:
        return illustrated_entry('institution',mark(x['logo']),x['date'],x['role'],x['institution'])
    return illustrated_entry('institution',mark(x['logo']),x['date'],x['institution'],x['role']+' · '+x['location'],x['detail'])
def experience():
    items=data('experiences')
    return '<h2>Appointments</h2>'+''.join(map(background,items[:2]))+'<h2>Education</h2>'+''.join(map(background,items[2:]))
def awards():
    return ''.join(illustrated_entry('award '+x['icon'],icon(x['icon']),x['year'],x['title'],x['venue'],x['detail'],x['links']) for x in data('awards'))
def grants():
    def grant(x):
        fields=[('Role',x['role']),('Funding',x['amount']),('Project period',x['period'])]
        facts=''.join(f'<div><dt>{label}</dt><dd>{esc(value)}</dd></div>' for label,value in fields)
        return f'''<article class="grant">
          <div class="grant-funder">{mark(x['logo'],(100,48))}<div><p>{esc(x['city'])}</p><p lang="de">{esc(x['funder'])}</p></div></div>
          <h2>{esc(x['title'])}</h2><p class="grant-subtitle">{esc(x['subtitle'])}</p>
          <dl>{facts}</dl>
          <div class="links"><a href="{esc(x['project'])}">University of Vienna project record {icon('outward')}</a>
          <a href="{esc(x['program'])}">Funding program {icon('outward')}</a></div>
        </article>'''
    return ''.join(map(grant,data('grants')))
def reviewing(group):
    items=[]
    for j in group['journals']:
        name=esc(j['name'])
        picture=esc(j['cover'])
        size=image_attrs(out/'assets/img/journals'/j['cover'],96,120)
        items.append(f'''<li><a href="{esc(j['url'])}"><img {size} loading="lazy" decoding="async" alt="" src="assets/img/journals/{picture}"><span>{name}</span></a></li>''')
    return f'''<section class="reviewing" aria-labelledby="journals-heading">
    <div class="review-heading"><h2 id="journals-heading">{esc(group['title'])}</h2>
      <div class="views" role="radiogroup" aria-label="Journal view">
       <label title="Show covers"><input type="radio" name="journal-view" value="covers" aria-label="Show covers" checked>{icon("wall")}</label>
       <label title="Show titles"><input type="radio" name="journal-view" value="titles" aria-label="Show titles">{icon("list")}</label>
      </div></div>
    <ul class="journals">{''.join(items)}</ul></section>'''
def services():
    s=''
    for g in data('services'):
        if 'journals' in g:
            s+=reviewing(g)
            continue
        s+='<h2>'+esc(g['title'])+'</h2>'
        for x in g.get('entries',[]):
            label='Special issue' if 'year' in x else 'Workshop'
            desc=' · '.join(v for v in (x['role'],x['venue'],x.get('location')) if v)
            s+=illustrated_entry('service',mark(x['image'],(72,86)),x.get('year') or x['date'],x['title'],desc,urls={label:x['url']})
    return s
def story(n,full=False):
    title=n.get('title')
    paragraphs=[]
    for block in n['text'].split('\n\n'):
        if block.startswith('- '):
            items=''.join('<li>'+line.removeprefix('- ').strip()+'</li>' for line in block.splitlines())
            cls=' class="event-dates"' if block.startswith(('- 📅','- ⏰')) else ''
            paragraphs.append(f'<ul{cls}>{items}</ul>')
        else:
            paragraphs.append('<p>'+block.replace('\n','<br>')+'</p>')
    body=decorate(''.join(paragraphs))
    if n.get('image'):
        src='assets/img/'+n['image']
        body+=f'<img class="event" {image_attrs(out/src,800,680)} loading="lazy" alt="{esc(title)}" src="{esc(src)}">'
    if full:return f'<p class="date">{news_lead(n)}{day(n["date"])}</p>{body}<p><a href="@news">All news</a></p>'
    if title:body=news_lead(n)+f'<a href="@news/{n["id"]}">{esc(title)}</a>'
    else:body=body.replace('<p>','<p>'+news_lead(n),1)
    return f'<article class="entry story" id="{n["id"]}"><time datetime="{n["date"]}">{day(n["date"])}</time><div>{body}</div></article>'
def cv():
    return f'''<p class="lead">{person['role']} · <a href="{person["institutionURL"]}">{person['institution']}</a></p>
      <p>Department of Geography and Regional Research</p>{bio_links()}
      <div class="cvlinks"><a class="solid" download="Yingjing_Huang_CV.pdf" href="assets/pdf/YingjingCV.pdf">Download CV</a>
      <a href="assets/pdf/YingjingCV.pdf" target="_blank" rel="noopener">View PDF</a></div>
      <h2>Academic background</h2>'''+''.join(background(x,compact=True) for x in data('experiences'))
def contents():
    allpages={'home':('',home()),'publications':('Publications',publications()),'experiences':('Experience',experience()),'teaching':('Teaching',teaching()),'talks':('Talks',talks()),'awards':('Honors and awards',awards()),'services':('Academic service',services()),'cv':('Curriculum vitae',cv()),'news':('News',''.join(story(n) for n in news))}
    allpages['grants']=('Grants',grants())
    for n in news:
        if n.get('title'):allpages['news/'+n['id']]=(n['title'],story(n,True))
    return allpages
def page_content(key,title,body):
    return body if key=='home' else f'<div class="wrap inner"><h1>{esc(title)}</h1>{body}</div>'
def relative(text,level):
    prefix='../'*level
    def sub(match):
        key=match[1]
        return 'href="'+prefix+('' if key=='home' else key+'/')+'index.html'
    return re.sub(r'href="@([a-z0-9_/]+)',sub,text).replace('src="assets/',f'src="{prefix}assets/').replace('href="assets/',f'href="{prefix}assets/')
def legacy_news_links():
    # Keep links from the former Jekyll site, including old event announcements.
    by_id={n['id']:n for n in news}
    moved={16:'../publications/index.html#huang2026multiscale',
           18:'../publications/index.html#huang2026geographicinformation',
           20:'index.html'}
    for i in range(1,22):
        key='announcement_'+str(i)
        if key in by_id:
            target=key+'/index.html' if by_id[key].get('title') else 'index.html#'+key
        else:
            target=moved[i]
        yield 'news/'+key+'.html',target
def render():
    for path,target in legacy_news_links():
        (out/path).parent.mkdir(parents=True,exist_ok=True)
        (out/path).write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0;url={esc(target)}"><title>Yingjing Huang</title></head>
<body><main><h1>Yingjing Huang</h1><p><a href="{esc(target)}">Continue to the updated page</a></p></main></body></html>''',encoding='utf-8')

    pageset=contents()
    stylesheet=asset_url('assets/style.css')
    script=asset_url('assets/site.js')
    for key,(title,body) in pageset.items():
        slug='' if key=='home' else key+'/'
        folder=out/slug
        folder.mkdir(parents=True,exist_ok=True)
        page=key.split('/')[0]
        head=header().replace('data-route="'+page+'"','aria-current="page" data-route="'+page+'"')
        desc=person['description'] if not title else f'{title} · {person["name"]}, {person["institution"]}'
        html=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)+' · ' if title else ''}Yingjing Huang</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{base+slug}"><link rel="icon" type="image/svg+xml" href="assets/img/compass.svg"><style>img{{max-width:100%;height:auto}}</style><link rel="stylesheet" href="{stylesheet}">
<script defer src="{script}"></script><script defer src="assets/analytics.js"></script></head><body>{head}<main id="main">{page_content(key,title,body)}</main>{footer()}</body></html>'''
        (folder/'index.html').write_text(relative(html,slug.count('/')),encoding='utf-8')
    missing=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Page not found · Yingjing Huang</title><meta name="robots" content="noindex">
<link rel="icon" href="/assets/img/compass.svg"><link rel="stylesheet" href="/{stylesheet}"></head>
<body><main class="wrap inner"><h1>Page not found</h1><p class="lead">This link may be out of date.</p>
<p><a href="/">Home</a> · <a href="/publications/">Publications</a> · <a href="/news/">News</a></p></main>'''+footer()+'</body></html>'
    (out/'404.html').write_text(missing,encoding='utf-8')
    (out/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+base+('' if key=='home' else key+'/')+'</loc></url>' for key in pageset)+'</urlset>',encoding='utf-8')
    print(f'{len(pageset)} pages, {len(papers)} papers, {len(highlights)} research highlights, {len(news)} news items')
if __name__=='__main__':render()

