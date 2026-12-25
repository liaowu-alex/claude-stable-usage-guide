"""Build the Pages edition of the guide from its GitHub README."""
from pathlib import Path
import copy, io, re, sys, zipfile, base64, struct
from html import escape
from urllib.parse import urlsplit
from lxml import html as H, etree as E
import markdown

root = Path(__file__).resolve().parents[1]
docs = root / 'docs'
assets = docs / 'assets'
repo = 'https://github.com/liaowu-alex/claude-stable-usage-guide'
public = 'https://liaowu-alex.github.io/claude-stable-usage-guide/'
source = (root / 'README.md').read_text(encoding='utf-8')
parts = re.split(r'<a id="([a-z]+)"></a>\s*',source)
ids = parts[1::2]
assert ids == ['access','lab','setup','fix','keep','help','routes','comparison']
labels = ['使用资格与账单','准备练习页','安装与登录','修改与验收','用量与备份','排错与申诉','八种环境实操','方案横评']
data = (docs/'lab/start/index.html').read_bytes()
assert data.replace(b'href="#rewrite"', b'href="#revision"') == (docs/'lab/answer/index.html').read_bytes()
with zipfile.ZipFile(docs/'lab/reader.zip','w') as z:
    z.writestr(zipfile.ZipInfo('reader/index.html',(2026,12,25,0,0,0)),data,compress_type=zipfile.ZIP_DEFLATED)
def b64(raw,mime):
    return 'data:'+mime+';base64,'+base64.b64encode(raw).decode()
def markup(text):
    return markdown.markdown(text,extensions=['fenced_code','tables','sane_lists'])
def rich(name,number,raw):
    doc = H.fragment_fromstring(markup(raw),create_parent='section')
    doc.set('id', name)
    doc.set('aria-labelledby','head-'+name)
    title=doc.find('h2')
    title.set('id','head-'+name)
    title.text = title.text.split('　',1)[-1]
    tag=E.Element('span',{'class':'index'})
    tag.text='%02d'%number
    tag.tail=title.text
    title.text=None
    title.insert(0,tag)
    for i,h in enumerate(doc.findall('h3')):
        h.set('id',name+'-'+str(i+1))
        a=E.SubElement(h,'a',href='#'+h.get('id'),attrib={'class':'anchor','aria-label':'链接到'+h.text_content()})
        a.text='#'
    for a in doc.xpath('.//a[@href]'):
        target=a.get('href')
        if target.startswith(public):
            a.set('href',target[len(public):])
            if target.endswith('.zip'):
                a.set('download','reader.zip')
                a.set('class','download')
        elif target.startswith('docs/'):
            a.set('href',repo+'/blob/main/'+target)
        if a.get('href').startswith(('https://','lab/')) and not a.get('download'):
            a.set('target','_blank')
            a.set('rel','noopener noreferrer')
    for pic in doc.xpath('.//img'):
        src=pic.get('src').removeprefix('docs/')
        w,h=struct.unpack('>II',(docs/src).read_bytes()[16:24])
        p=pic.getparent()
        c=p.getnext()
        assert c.tag=='p' and c[0].tag=='em'
        p.tag='figure'
        pic.set('src',src)
        pic.set('width',str(w))
        pic.set('height',str(h))
        pic.set('loading','eager' if src.endswith('regions.png') else 'lazy')
        pic.set('decoding','async')
        b=E.SubElement(p,'button',{'type':'button','class':'zoom','aria-label':'放大图片 '+pic.get('alt')})
        b.append(pic)
        c.tag='figcaption'
        c[0].tag='span'
        p.append(c)
    for tbl in doc.findall('table'):
        wrap=E.Element('div',{'class':'matrix','role':'region','aria-label':title.text_content(),'tabindex':'0'})
        doc.replace(tbl,wrap)
        wrap.append(tbl)
    for pre in doc.findall('pre'):
        lang=pre[0].get('class','').removeprefix('language-')
        wrap=E.Element('div',{'class':'codeblock'})
        doc.replace(pre,wrap)
        legend=E.SubElement(wrap,'div',{'class':'legend'})
        legend.text={'bash':'终端','diff':'修改对照','text':'提问示例' if name=='fix' else '填写模板'}.get(lang,lang)
        if lang!='diff':
            E.SubElement(legend,'button',{'class':'copy','type':'button'}).text='复制'
        wrap.append(pre)
    for p in doc.findall('p'):
        if p.text_content().startswith('过关标准'):
            p.set('class','check')
            p[0].text='过关标准'
    return H.tostring(doc,encoding='unicode')
toc=''.join(f'<a href="#{name}"><span>{n:02}</span>{label}</a>' for n,(name,label) in enumerate(zip(ids,labels),1))
body=''.join(rich(name,n,text) for n,(name,text) in enumerate(zip(ids,parts[2::2]),1))
layout=(root/'tools/template.html').read_text()
def build(offline=False):
    out=layout.replace('<!-- toc -->',toc).replace('<!-- body -->',body)
    out=out.replace('<!-- artwork -->',(assets/'route.svg').read_text())
    if offline:
        for picture in sorted(assets.glob('*.png')):
            out=out.replace('src="assets/'+picture.name+'"','src="'+b64(picture.read_bytes(),'image/png')+'"')
        out=out.replace('href="lab/reader.zip"', 'href="'+b64((docs/'lab/reader.zip').read_bytes(),'application/zip')+'"')
        out=out.replace('href="lab/', 'href="'+public+'lab/')
        out=out.replace('href="assets/route.svg"','href="'+b64((assets/'route.svg').read_bytes(),'image/svg+xml')+'"')
    tree=H.fromstring(out)
    assert all(tree.xpath('//*[@id=$key]',key=k[1:]) for k in tree.xpath('//a/@href') if k.startswith('#'))
    assert len(tree.xpath('//figure'))==len(list(assets.glob('*.png')))
    assert len(tree.xpath('//*[@id]'))==len(set(tree.xpath('//@id')))
    return out
(docs/'index.html').write_text(build(),encoding='utf-8')
if len(sys.argv)>1:
    Path(sys.argv[1]).write_text(build(True),encoding='utf-8')
print('OK:',len(ids),'chapters,',body.count('<figure>'),'figures')
