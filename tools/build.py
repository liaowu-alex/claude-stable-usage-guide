"""Build the Pages edition of the guide from its GitHub README."""
from pathlib import Path
import re, sys, base64, struct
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
assert ids == ['goldcage','parallels','native','orca','zenmux','copilot','macmini','hybrid','billing','help','comparison']
labels = ['GoldCage 双容器','Parallels 虚拟机','本机与静态 IP','VPS 与 Orca','ZenMux 网关','VS Code 与 Copilot','Mac mini 与 KVM','自建网关与家宽','订阅和付款','排错与申诉','八种方案横评']
numbers = [f'{n:02}' for n in range(1,9)]+['A','B','横评']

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
    tag.text=numbers[number-1]
    tag.tail=title.text
    title.text=None
    title.insert(0,tag)
    short_steps={
        'goldcage':['拿到项目','端口与目录','启动容器','打开桌面','连接 Mac'],
        'parallels':['安装系统','共享代码','SSH 授权','验证真机'],
        'native':['查旧配置','选地址','填代理','查出口'],
        'orca':['建主机','组私网','选安装包','启动','配对','远端浏览器','后台常驻'],
        'zenmux':['查模型','选账单','设上限','命令行','接入网关','核对扣费'],
        'copilot':['登录','查权限','建会话','选 Agent','选模型','查用量'],
        'macmini':['接线','本地登录','连私网','异地测试'],
        'hybrid':['家宽出口','内网网关','查日志','本机接入']
    }
    if name in short_steps:
        assert len(short_steps[name])==len(doc.findall('h3'))
        links=E.Element('div',{'class':'step-links','role':'group','aria-label':'本章步骤'})
        for i,label in enumerate(short_steps[name],1):
            E.SubElement(links,'a',href=f'#{name}-{i}').text=f'{i} {label}'
        doc.find('h3').addprevious(links)
    for i,h in enumerate(doc.findall('h3')):
        h.set('id',name+'-'+str(i+1))
        a=E.SubElement(h,'a',href='#'+h.get('id'),attrib={'class':'anchor','aria-label':'链接到'+h.text_content()})
        a.text='#'
    for a in doc.xpath('.//a[@href]'):
        target=a.get('href')
        if target.startswith(public):
            a.set('href',target[len(public):])
        elif target.startswith('docs/'):
            a.set('href',repo+'/blob/main/'+target)
        if a.get('href').startswith('https://'):
            a.set('target','_blank')
            a.set('rel','noopener noreferrer')
    for pic in doc.xpath('.//img'):
        src=pic.get('src').removeprefix('docs/')
        w,h=struct.unpack('>II',(docs/src).read_bytes()[16:24])
        p=pic.getparent()
        assert p.tag=="p" and len(p)==1 and not (p.text or "").strip(), src
        c=p.getnext()
        assert c.tag=='p' and c[0].tag=='em'
        p.tag='figure'
        pic.set('src',src)
        pic.set('width',str(w))
        pic.set('height',str(h))
        pic.set('loading','eager' if name==ids[0] and pic==doc.xpath('.//img')[0] else 'lazy')
        pic.set('decoding','async')
        b=E.SubElement(p,'button',{'type':'button','class':'zoom','aria-label':'放大图片 '+pic.get('alt')})
        b.append(pic)
        c.tag='figcaption'
        c[0].tag='span'
        p.append(c)
    if name in ('goldcage','orca','billing'):
        alias={'goldcage':'isolation','orca':'network','billing':'access'}[name]
        title.addprevious(E.Element('span',id=alias))
    for tbl in doc.findall('table'):
        wrap=E.Element('div',{'class':'matrix','role':'region','aria-label':title.text_content(),'tabindex':'0'})
        doc.replace(tbl,wrap)
        wrap.append(tbl)
    for pre in doc.findall('pre'):
        lang=pre[0].get('class','').removeprefix('language-')
        wrap=E.Element('div',{'class':'codeblock'})
        doc.replace(pre,wrap)
        legend=E.SubElement(wrap,'div',{'class':'legend'})
        legend.text={'bash':'终端','text':'工单提纲' if name=='help' else '配置示例','caddy':'Caddyfile','ini':'服务配置','json':'配置片段'}.get(lang,lang)
        if pre[0].text_content().strip():
            E.SubElement(legend,'button',{'class':'copy','type':'button'}).text='复制'
        wrap.append(pre)
    for p in doc.findall('p'):
        if p.text_content().startswith('检查结果'):
            p.set('class','check')
            p[0].text='检查结果'
    return H.tostring(doc,encoding='unicode')
toc=''.join(f'<a href="#{name}"><span>{numbers[n-1]}</span>{label}</a>' for n,(name,label) in enumerate(zip(ids,labels),1))
body=''.join(rich(name,n,text) for n,(name,text) in enumerate(zip(ids,parts[2::2]),1))
layout=(root/'tools/template.html').read_text()
def build(offline=False):
    out=layout.replace('<!-- toc -->',toc).replace('<!-- body -->',body)
    out=out.replace('<!-- artwork -->',(assets/'route.svg').read_text())
    if offline:
        for picture in sorted(assets.glob('*.png')):
            out=out.replace('src="assets/'+picture.name+'"','src="'+b64(picture.read_bytes(),'image/png')+'"')
        out=out.replace('href="assets/route.svg"','href="'+b64((assets/'route.svg').read_bytes(),'image/svg+xml')+'"')
    tree=H.fromstring(out)
    assert all(tree.xpath('//*[@id=$key]',key=k[1:]) for k in tree.xpath('//a/@href') if k.startswith('#'))
    if not offline:
        used={Path(img).name for img in tree.xpath('//figure//img/@src')}
        assert used=={p.name for p in assets.glob('*.png')},used.symmetric_difference({p.name for p in assets.glob('*.png')})
    for sec in tree.xpath('//article/section'):
        for h in sec.xpath('./h3'):
            node=h.getnext()
            found=False
            linked=False
            while node is not None and node.tag!='h3':
                found |= node.tag=='figure'
                linked |= any(url.startswith('https://') for url in node.xpath('.//a/@href'))
                node=node.getnext()
            assert found and linked, h.text_content()
    assert len(tree.xpath('//*[@id]'))==len(set(tree.xpath('//@id')))
    return out
(docs/'index.html').write_text(build(),encoding='utf-8')
if len(sys.argv)>1:
    Path(sys.argv[1]).write_text(build(True),encoding='utf-8')
print('OK:',len(ids),'chapters,',body.count('<figure>'),'figures')
