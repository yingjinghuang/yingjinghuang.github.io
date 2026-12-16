"""Check all internal pages, IDs, assets, and research highlights. No network access."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from collections import Counter
import re
from generate import live_doi, legacy_news_links, out, pages, papers, highlights, news, data, person, introduction, main_nav, more_nav, asset_url
from image_sizes import dimensions
from html import escape
class Scan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=[]
        self.refs=[]
        self.h1=0
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if 'id' in attrs:self.ids.append(attrs['id'])
        if tag=='h1':self.h1+=1
        for key in ('href','src'):
            if key in attrs:
                value=attrs[key]
                if not urlsplit(value).scheme:self.refs.append(value)
        if tag=='img':
            assert 'alt' in attrs and 'src' in attrs
            src=attrs['src'].split('assets/img/',1)[1]
            width,height=int(attrs['width']),int(attrs['height'])
            iw,ih=dimensions(out/'assets/img'/src)
            assert width>0 and height>0
            # One dimension is rounded to a whole CSS pixel in the generated HTML.
            assert min(abs(width-height*iw/ih),abs(height-width*ih/iw))<=.51,src
            if src.startswith('marks/'):
                assert width<=104 and height<=90,src
            if src.startswith('journals/'):
                assert width<=96 and height<=120,src
        if tag=='svg' and 'icon' in attrs.get('class','').split():
            assert attrs['width']==attrs['height'] and 0<int(attrs['width'])<=32
docs={}
legacy=dict(legacy_news_links())
for f in out.rglob('*.html'):
    tree=Scan()
    source=f.read_text(encoding="utf-8")
    tree.feed(source)
    if f.relative_to(out).as_posix() in legacy:
        target=legacy[f.relative_to(out).as_posix()]
        assert tree.refs==[target] and ('content="0;url='+escape(target)+'"') in source
    else:
        assert asset_url('assets/style.css') in source,f
    assert tree.h1==1,f
    if f.name=='index.html':
        assert asset_url('assets/site.js') in source,f
        menu=source.split('<nav id="nav"',1)[1].split('</nav>',1)[0]
        assert 'data-route="grants"' in menu.split('<details',1)[0],f
        assert menu.count('aria-current="page"')==1,f
        assert re.findall('data-route="([a-z]+)"',menu)==[*main_nav,*more_nav,'cv'],f
    assert len(set(tree.ids))==len(tree.ids), (f,Counter(tree.ids))
    assert '@home' not in source and 'href="@' not in source
    docs[f.resolve()]=tree
assert len(docs)==len(pages)+1+len(legacy)+sum(bool(n.get('title')) for n in news)
assert sorted([*main_nav,*more_nav,'cv'])==sorted(pages)
grants=(out/'grants/index.html').read_text(encoding="utf-8")
assert grants.count('<article class="grant">')==len(data('grants'))
for grant in data('grants'):
    assert all(escape(value) in grants for value in grant.values())
    assert all(grant[k].startswith('https://') for k in ('program','project'))
experience=(out/'experiences/index.html').read_text(encoding="utf-8")
assert '<p class="lead">' not in experience
for page in ('experiences','cv'):
    source=(out/page/'index.html').read_text(encoding="utf-8")
    assert source.count('class="record institution"')==len(data('experiences'))
    for item in data('experiences'):
        assert 'assets/img/marks/'+item['logo'] in source and escape(item['institution']) in source
awards=(out/'awards/index.html').read_text(encoding="utf-8")
for item in data('awards'):
    assert 'class="icon '+item['icon']+'"' in awards and escape(item['title']) in awards
for f,doc in docs.items():
    for link in doc.refs:
        ref=urlsplit(link)
        target=((out/ref.path.lstrip('/')) if ref.path.startswith('/') else (f.parent/ref.path)).resolve() if ref.path else f
        if target.is_dir():target=target/'index.html'
        assert target.is_relative_to(out) and target.is_file(), (f,link)
        if ref.fragment:assert ref.fragment in docs[target].ids,(f,link)
for css in out.rglob('*.css'):
    for path in re.findall(r'url\(([^)]+)\)',css.read_text()):
        if 'data:' not in path:assert (css.parent/path).is_file()
home=(out/'index.html').read_text(encoding="utf-8")
pub=(out/'publications/index.html').read_text(encoding="utf-8")
assert 'href="projects/' not in home and not (out/'projects/index.html').exists()
assert home.count('class="mini"')==len(highlights)
assert home.index('id="latest-news"') < home.index('id="highlights"')
assert len({p['link'] for p in highlights})==len(highlights)
for p,article in zip(highlights,home.split('<article class="mini">')[1:]):
    article=article.split('</article>')[0]
    assert p.get('finding') and (out/'assets/img'/p['artwork']).is_file()
    assert escape(p['highlight']) in article and escape(p['finding']) in article
    assert re.fullmatch(r'\d{4}',p['year']) and p['title'].strip() and p['venue'].strip()
    full_title='<cite>'+escape(p['title'])+'</cite>'
    source='<p>'+escape(p['venue'])+' · '+p['year']+'</p>'
    assert article.index('</h3>') < article.index(full_title) < article.index(source) < article.index('class="finding"')
    paper=papers[p['paper']]
    assert p['title']==paper['title'] and p['year']==paper['year']
    assert p['venue']==p.get('short_venue',paper['venue'])
    if p.get('link_to_site'):
        assert paper['website'].startswith('https://') and 'href="'+escape(paper['website'])+'"' in article
    else:
        assert 'href="publications/index.html#'+paper['id']+'"' in article
role_options=pub.split('name="authorship">',1)[1].split('</select>',1)[0]
assert re.findall(r'<option value="([^"]*)"',role_options)==['','first','corresponding','other']
seen=set()
for paper in papers.values():
    key=paper.get('doi',paper['title']).casefold()
    assert key not in seen,key
    seen.add(key)
    citation=pub.split(f'id="{paper["id"]}"',1)[1].split('</article>')[0]
    roles=re.search(r'data-roles="([^"]+)"',citation)[1].split()
    first=paper['names'].split(', ')[0]==person['name'] or paper['co_first']
    assert ('first' in roles)==first and ('corresponding' in roles)==paper['corresponding']
    assert ('other' in roles)==(not first and not paper['corresponding'])
    assert not re.search(r'^\s*(co_first|corresponding)\s*=',paper['bib'],flags=re.M)
    if paper.get('pdf'):
        assert paper['pdf'].startswith('https://')
        pdf_links=re.findall(r'<a [^>]*aria-label="Open PDF"[^>]*href="([^"]+)"',citation)
        assert pdf_links==[escape(paper['pdf'])],paper['id']
    if paper.get('version'):
        assert paper['kind']=='Conference' and paper['version'] in ('Conference version','Workshop version')
        assert paper['pdf'] and paper['url'].startswith('https://')
        assert f'<h3><a href="{escape(paper["url"])}">' in citation
        assert 'href="https://doi.org/'+paper.get('doi','-')+'"' not in pub
    assert not re.search(r'^\s*(alias|version|pdf|abbr|code|website|dataset)\s*=',paper['bib'],flags=re.M)
for action in re.findall(r'<(?:a|button|summary) [^>]*class="tool[^"]*"[^>]*>',pub):
    assert 'aria-label=' in action and 'data-hint=' in action
assert not any('preview' in p for p in papers.values())
assert 'aria-label="View figure"' not in pub and 'publication_preview/' not in pub
assert pub.count('aria-label="BibTeX"')==len(papers)
assert pub.count('aria-label="Open DOI"')==sum(bool(live_doi(p)) for p in papers.values())
assert pub.count('aria-label="Open PDF"')==sum(bool(p.get('pdf')) for p in papers.values())
def activities(page):
    source=(out/page/'index.html').read_text(encoding='utf-8')
    return [s.split('</article>',1)[0] for s in source.split('<article class="record activity ')[1:]]
courses,students=data('teaching'),data('supervision')
teaching=activities('teaching')
assert len(teaching)==len(courses)+len(students)
for course,entry in zip(courses,teaching):
    assert 'assets/img/marks/'+course['logo'] in entry and escape(course['name']) in entry
    assert all(f'href="{escape(url)}"' in entry for url in course['links'].values())
for student,entry in zip(students,teaching[len(courses):]):
    assert 'class="icon scholarship"' in entry and escape(student['name']) in entry
events=[(x,x.get('icon',group['icon'])) for group in data('talks') for x in group['contents']]
entries=activities('talks')
assert len(entries)==len(events)
for (event,symbol),entry in zip(events,entries):
    assert f'class="icon {symbol}"' in entry and escape(event['institution']) in entry
    expected=[(item['link'],item.get('icon','website'),item['linkname']) for item in event.get('linkitems',[])]
    key=event.get('paper')
    if key:
        assert escape(event.get('title',papers[key]['title'])) in entry
        assert f'href="../publications/index.html#{key}"' in entry
        citation=pub.split(f'id="{key}"',1)[1].split('</article>')[0]
    for kind in ('slides','poster'):
        if kind not in event:continue
        url=event[kind]
        assert url.startswith('https://')
        expected.append((url,kind,f'Open {kind} (PDF)'))
        if key:
            assert url!=papers[key].get('pdf')
            assert f'aria-label="Open {kind} (PDF)"' in citation
            assert f'href="{escape(url)}"' in citation
    if key:expected.append((f'../publications/index.html#{key}','publication','View publication'))
    assert entry.count('<a ')==len(expected)
    assert ('class="actions"' in entry)==bool(expected)
    for url,icon,label in expected:
        button=f'<a class="tool" aria-label="{escape(label)}" data-hint="{escape(label)}" href="{escape(url)}">'
        assert button+f'<svg class="icon {icon}"' in entry,(event['institution'],label)
assert all('finding =' not in p['bib'] and 'highlight =' not in p['bib'] for p in papers.values())
assert all('assets/img/compass.svg' in f.read_text(encoding="utf-8") for f in docs if f.name=='index.html')
assert all(p['id'] in docs[(out/'publications/index.html').resolve()].ids for p in papers.values())
assert introduction() in home and introduction().count("<p>")==len(person["introduction"])
assert person["chinese"] in introduction()
assert all(x not in introduction() for x in ('**','](', '{name}', '{chinese}'))
journals = [j for group in data('services') for j in group.get('journals',[])]
service = (out/'services/index.html').read_text(encoding="utf-8")
for group in data('services'):
    for entry in group.get('entries',[]):
        assert 'assets/img/marks/'+entry['image'] in service and escape(entry['title']) in service
assert len({j['cover'] for j in journals}) == len(journals)
assert service.count('assets/img/journals/') == len(journals)
for j in journals:
    assert j["url"].startswith("https://") and j["coverSource"].startswith("https://")
    assert escape(j['name']) in service and escape(j['url']) in service
    assert (out/'assets/img/journals'/j['cover']).read_bytes()[8:12]==b'WEBP'
for page in docs:
    if page.relative_to(out).as_posix() in legacy:continue
    footer_html=page.read_text(encoding="utf-8").split('<footer>')[1].split('</footer>')[0]
    assert '<a ' not in footer_html and '©' in footer_html
contact=home.split('<div class="contact">')[1].split('</div>')[0]
for name in ['Email','Google Scholar','GitHub','ORCID','LinkedIn']:
    assert contact.count('aria-label="'+name+'"')==1
assert contact.count('<a ')==5
archive=(out/'news/index.html').read_text(encoding="utf-8")
for i,n in enumerate(news):
    if not n.get('emoji'): continue
    story=archive.split('id="'+n['id']+'"')[1].split('</article>')[0]
    assert n['emoji'] in story
    if i<4:assert n['emoji'] in home.split('<article class="short">')[i+1].split('</article>')[0]
print('Verified', len(docs),'pages and',sum(len(p.refs) for p in docs.values()),'local references.')

