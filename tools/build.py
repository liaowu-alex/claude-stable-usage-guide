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
# Markdown keeps the other seven walkthroughs and troubleshooting notes
# inside native disclosures. Wrap them around the rendered sections on Pages.
chapter_fold = re.compile(r'(<a id="([a-z]+)"></a>\n)<details>\n<summary>([^<]+)</summary>(.*?)</details>',re.S)
notes = {m[2]: m[3] for m in chapter_fold.finditer(source)}
source = chapter_fold.sub(r'\1\4', source)
parts = re.split(r'<a id="([a-z]+)"></a>\s*',source)
ids = parts[1::2]
sections = {
    'orca': ('01', '我的七步搭建方法'),
    'goldcage': ('02', 'GoldCage 双容器'),
    'parallels': ('03', 'Parallels 虚拟机'),
    'native': ('04', '本机与静态 IP'),
    'zenmux': ('05', 'ZenMux 网关'),
    'copilot': ('06', 'VS Code 与 Copilot'),
    'macmini': ('07', 'Mac mini 与 KVM'),
    'hybrid': ('08', '自建网关与家宽'),
    'billing': ('A', '订阅与付款'),
    'help': ('B', '排错与申诉'),
    'comparison': ('横评', '八种方案怎么选'),
}
assert ids == list(sections)
assert list(notes) == ids[1:-1]
main_steps = ['算费用，买 VPS 并付款','检查私网、直连与中转','下载 Orca，装好两端','配对、上传、打开项目','Claude 付款与登录','改一句标题，远端预览','下载、对比和下次使用']
quick_links = [
    ('vps-pay','主机账单'),('relay-check','需要中转吗'),('orca-download','Orca 下载'),
    ('file-upload','上传项目'),('claude-pay','Claude 支付'),('file-return','取回文件')
]
def b64(raw,mime):
    return 'data:'+mime+';base64,'+base64.b64encode(raw).decode()
def markup(text):
    return markdown.markdown(text,extensions=['fenced_code','tables','sane_lists'])
def rich(name,raw):
    doc = H.fragment_fromstring(markup(raw),create_parent='section')
    doc.set('id', name)
    doc.set('aria-labelledby','head-'+name)
    title=doc.find('h2')
    title.set('id','head-'+name)
    assert title.text.split('　',1)[0] == sections[name][0]
    title.text = title.text.split('　',1)[-1]
    tag=E.Element('span',{'class':'index'})
    tag.text=sections[name][0]
    tag.tail=title.text
    title.text=None
    title.insert(0,tag)
    short_steps={
        'goldcage':['拿到项目','端口与目录','启动容器','打开桌面','连接 Mac'],
        'parallels':['安装系统','共享代码','SSH 授权','验证真机'],
        'native':['查旧配置','选地址','填代理','查出口'],
        'orca':['主机与费用','连接与中转','下载 Orca','上传项目','支付与登录','修改预览','下载验证'],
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
    # Put the links on their visible headings instead of empty lines.
    for a in doc.xpath('./p/a[@id]'):
        p=a.getparent()
        if len(p)==1 and not p.text_content().strip():
            key=a.get('id')
            target=p.getnext()
            if key=='step-one':
                doc.remove(p)
                first = doc.find('h3')
                label = E.Element('span', id=key)
                label.text, first.text = first.text, None
                first.insert(0, label)
            elif target is not None and target.tag=='h4':
                target.set('id',key)
                doc.remove(p)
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
        src=pic.get('src').removeprefix(public).removeprefix('docs/')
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
        terminal='终端'
        if name=='orca':
            previous = wrap.xpath('preceding-sibling::h3[1]|preceding-sibling::h4[@id][1]')
            area=previous[-1].get('id')
            if area in ('relay-check','ssh-name','file-upload','file-return'):
                terminal='Mac · 本机终端'
            elif area in ('orca-files','claude-login','orca-6'):
                terminal='Orca · 远端终端'
            else:
                terminal='VPS · SSH 窗口'
        legend.text={'bash':terminal,'sshconfig':'Mac · ~/.ssh/config 文件','diff':'内容对比示例','text':'工单提纲' if name=='help' else '配置示例','caddy':'Caddyfile','ini':'服务配置','json':'配置片段'}.get(lang,lang)
        if lang!='diff' and pre[0].text_content().strip():
            E.SubElement(legend,'button',{'class':'copy','type':'button'}).text='复制'
        wrap.append(pre)
    for p in doc.findall('p'):
        if p.text_content().startswith('检查结果'):
            p.set('class','check')
            p[0].text='检查结果'
    if name in notes:
        fold=E.Element('details', {'class':'annex'})
        E.SubElement(fold,'summary').text=notes[name]
        fold.append(doc)
        doc=fold
    return H.tostring(doc,encoding='unicode')
def chapter_link(name):
    num,label=sections[name]
    return f'<a class="chapter" href="#{name}"><span>{num}</span>{label}</a>'

toc=chapter_link('orca')+'<div class="outline">'
toc+=''.join(f'<a href="#orca-{i}"><span>{i}</span>{label}</a>' for i,label in enumerate(main_steps,1))
toc+='</div><div class="stores"><a href="#buy-bwh">搬瓦工</a><a href="#buy-dmit">DMIT</a></div>'+chapter_link('comparison')
toc+='<details id="others"><summary>另外七种方法</summary>'
toc+=''.join(chapter_link(k) for k in ids[1:8])+'</details>'
toc+='<div class="appendix">常见问题</div>'+chapter_link('billing')+chapter_link('help')
body=''.join(rich(name,text) for name,text in zip(ids,parts[2::2]))
lead=H.fragment_fromstring(markup(parts[0]),create_parent='div')
headline=lead.find('h1').text_content()
# Use the same wording and public download URL as GitHub, including in the offline HTML.
setup_note, = lead.xpath('./h1/following-sibling::*[1][self::blockquote]/p/sub[a]')
setup_note.tag='small'
setup_note.set('class','setup-note')
setup_note.find('a').attrib.update({'target':'_blank','rel':'noopener noreferrer'})
# GitHub has a separate cover. The web edition draws the landscape in its hero.
paras=lead.xpath('./p[not(.//img)]')
opening=''.join(H.tostring(x,encoding='unicode') for x in paras[:3])
# The trailing Markdown shortcuts and byline already live in the website navigation.
intro=''.join(H.tostring(x,encoding='unicode') for x in paras[3:-2])
body='<div class="preface">'+intro+'</div>'+body
quick=''.join(f'<a href="#{key}">{title}</a>' for key,title in quick_links)
layout=(root/'tools/template.html').read_text().replace('<!-- quick -->',quick)
def build(offline=False):
    out=layout.replace('<!-- toc -->',toc).replace('<!-- body -->',body)
    lines=headline.split('，')
    display=''.join('<span>'+line+('，' if n<len(lines)-1 else '')+'</span>' for n,line in enumerate(lines))
    out=out.replace('<!-- display title -->',display)
    out=out.replace('<!-- setup note -->',H.tostring(setup_note,encoding='unicode'))
    out=out.replace('<!-- headline -->',headline).replace('<!-- opening -->',opening)
    out=out.replace('<!-- artwork -->',(assets/'route.svg').read_text())
    if offline:
        for picture in sorted(assets.glob('*.png')):
            out=out.replace('src="assets/'+picture.name+'"','src="'+b64(picture.read_bytes(),'image/png')+'"')
        out=out.replace('href="assets/route.svg"','href="'+b64((assets/'route.svg').read_bytes(),'image/svg+xml')+'"')
    tree=H.fromstring(out)
    assert tree.xpath('//h1/following-sibling::*[1][self::small]/a/@href') == [setup_note.find('a').get('href')]
    assert all(tree.xpath('//*[@id=$key]',key=k[1:]) for k in tree.xpath('//a/@href') if k.startswith('#'))
    if not offline:
        used={Path(img).name for img in tree.xpath('//figure//img/@src')}
        assert used=={p.name for p in assets.glob('*.png')},used.symmetric_difference({p.name for p in assets.glob('*.png')})
    for sec in tree.xpath('//article//section'):
        for h in sec.xpath('./h3'):
            node=h.getnext()
            found=False
            linked=False
            while node is not None and node.tag!='h3':
                found |= node.tag=='figure'
                linked |= any(url.startswith('https://') for url in node.xpath('.//a/@href'))
                node=node.getnext()
            assert found and linked, h.text_content()
    assert tree.xpath('//article//section/@id') == ids
    assert len(tree.xpath('//section[@id="orca"]/h3'))==len(main_steps)
    assert all(tree.xpath('//section[@id="orca"]/h4[@id=$key]', key=key) for key,_ in quick_links)
    assert len(tree.xpath('//section[@id="orca"]/p[@class="check"]')) == len(main_steps)
    assert tree.xpath('//section[@id="comparison"]//tbody/tr/td[1]/a/@href')==['#'+k for k in ['orca']+ids[1:8]]
    assert len(tree.xpath('//*[@id]'))==len(set(tree.xpath('//@id')))
    return out
(docs/'index.html').write_text(build(),encoding='utf-8')
if len(sys.argv)>1:
    Path(sys.argv[1]).write_text(build(True),encoding='utf-8')
print('OK:',len(ids),'chapters,',body.count('<figure>'),'figures')
