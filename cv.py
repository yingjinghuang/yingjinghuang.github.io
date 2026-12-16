"""Optional public CV update. Requires ReportLab and fontTools."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from fontTools.ttLib import TTFont as Woff
import io, re, html
from generate import out,data,papers,person,social,mainlink,base
for name,filename in [('Body','DMSans-400'),('Bold','DMSans-700'),('Title','Fraunces-400')]:
    font=Woff(out/'assets/fonts'/(filename+'.woff'))
    font.flavor=None
    buf=io.BytesIO()
    font.save(buf)
    buf.seek(0)
    fm.registerFont(TTFont(name,buf))
cv=Canvas(str(out/'assets/pdf/YingjingCV.pdf'),pagesize=A4)
cv.setTitle('Yingjing Huang | Academic CV')
cv.setAuthor('Yingjing Huang')
W,H=A4
navy='#122944'
blue='#1555a5'
grey='#455a71'
def plain(s):return html.unescape(re.sub('<[^>]+>','',s))
def line(x,y,s,font='Body',size=10,col=navy,url=None):
    s=plain(s)
    cv.setFillColor(HexColor(col))
    cv.setFont(font,size)
    cv.drawString(x,H-y,s)
    w=fm.stringWidth(s,font,size)
    assert x+w<W-36,(x,y,s,w)
    if url:cv.linkURL(url,(x,H-y-3,x+w,H-y+size),relative=0,thickness=0)
def rule(y):
    cv.setStrokeColor(HexColor('#cdd9e7'))
    cv.setLineWidth(.65)
    cv.line(43,H-y,W-43,H-y)
def foot(page):
    rule(790)
    line(43,810,"Yingjing Huang    /    Academic CV",'Body',9,grey)
    line(522,810,str(page)+' / 2','Body',9,grey)
def section(y,s):
    line(43,y,s,'Title',17.5)
    rule(y+9)
    return y+30
def para(y,s,font='Body',size=10,color=grey,x=144,url=None):
    words=plain(s).split()
    row=''
    for word in words:
        t=(row+' '+word).strip()
        if fm.stringWidth(t,font,size)>W-45-x:
            line(x,y,row,font,size,color,url)
            y+=size+3.1
            row=word
        else:row=t
    if row:line(x,y,row,font,size,color,url)
    return y+size+3.1
def item(y,label,title,desc):
    line(43,y,label,'Body',9.4,blue)
    y=para(y,title,'Bold',10.7,navy)
    return para(y,desc)+9
line(43,67,person['name'],'Title',31)
line(43,91,person['role']+'  ·  '+person['institution'],'Bold',11)
line(43,107,'Department of Geography and Regional Research','Body',10.6,grey)
line(43,128,person['email'],'Body',10,blue,'mailto:'+person['email'])
line(214,128,'yingjinghuang.github.io','Body',10,blue,base)
line(386,128,'ORCID 0000-0002-8772-1403','Body',10,blue,social['ORCID'])
y=section(170,'Appointments and education')
for e in data('experiences'):
    y=item(y,e['date'].replace('.','').replace(' – ','–'),e['role'],e['institution']+'  ·  '+e['location'])
y=section(y+15,'Teaching')
for t in data('teaching'):
    y=item(y,t['term'],t['name'],t['institution']+'  ·  '+t['role'])
y=section(y+15,'Selected honors')
for a in data('awards')[:3]:
    y=item(y,a['year'],a['title'],a['venue'])
print('Page 1 bottom',y)
foot(1)
cv.showPage()
line(43,60,'Selected publications','Title',25)
line(43,84,'Complete publication list','Body',10.2,blue,base+'publications/')
rule(99)
y=121
for key in ['huang2027measuring','huang2026advancing','li2026learning','huang2025measuringa','huang2025no','huang2023comprehensive','Huang2020gis']:
    p=papers[key]
    line(43,y,p['year'],'Body',10.4,blue)
    y=para(y,p['title'],'Bold',10.8,navy,104)
    y=para(y,p['names'],'Body',9.6,grey,104)
    y=para(y,p['venue']+'  ·  '+p['doi'],'Body',9.5,blue,104,mainlink(p))+13
y=section(y+12,'Academic service')
for g in data('services')[:2]:
    e=g['entries'][0]
    y=item(y,e.get('date',e.get('year')),e['role']+'  ·  '+e['title'],e['venue'])
print('Page 2 bottom',y)
foot(2)
cv.showPage()
cv.save()

