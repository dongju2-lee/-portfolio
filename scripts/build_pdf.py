"""Compose a paginated print edition using the same content, fonts and images."""
from pathlib import Path
from html import escape as e
from PIL import Image
from project_catalog import PROJECTS, COMPANIES
from project_narratives import NARRATIVES
from project_media import CATALOG

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'tmp/pdfs'
OUT.mkdir(parents=True, exist_ok=True)
ASSETS = (ROOT / 'site/assets').as_uri()
# Static font instances avoid Chromium's bulky Type 3 output for variable fonts.
weights = (400, 550, 600, 650, 700)
font_source = ROOT / 'site/assets/SUIT-Variable.woff2'
if any(not (OUT / f'SUIT-{w}.ttf').exists() or (OUT / f'SUIT-{w}.ttf').stat().st_mtime < font_source.stat().st_mtime for w in weights):
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
    variable = TTFont(font_source)
    for w in weights:
        static = instantiateVariableFont(variable, {'wght': w}, inplace=False)
        static.flavor = None
        static.save(OUT / f'SUIT-{w}.ttf')
font_faces = ''.join(f'@font-face{{font-family:SUIT;src:url("{(OUT / f"SUIT-{w}.ttf").as_uri()}") format("truetype");font-weight:{w};font-display:block}}' for w in weights)
ORDER = ['music','drive','fragrance','care','upgrade','growth','bike-case','bike','sports','dutyfree','d2c','seat48','bundle','senior','wifi','pss']
projects = {p['id']: p for p in PROJECTS}
companies = {c['id']: c for c in COMPANIES}
pages = []

def clean(text):
    return e(str(text).replace('—', '-').replace('–', '-').replace('\n', ' '))

def photo(item, cls=''):
    # Chromium expands WebP to lossless RGB in PDFs. Reuse high-quality JPEGs
    # to preserve photographic detail without a 20+ MB attachment.
    source = ROOT / 'site/assets' / item['file']
    destination = OUT / 'images' / (source.stem + '.jpg')
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists() or destination.stat().st_mtime < source.stat().st_mtime:
        image = Image.open(source).convert('RGB')
        image.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
        image.save(destination, quality=94 if item.get('type')=='screen' else 91, subsampling=0, optimize=True)
    return f'''<figure class="{cls}"><div class="image-frame"><img src="{destination.as_uri()}" alt="{clean(item['alt'])}"></div><figcaption><a href="{e(item['source'],quote=True)}">{clean(item['caption'])}</a></figcaption></figure>'''

def logo(company):
    return f'<img class="logo {company["id"]}" src="{ASSETS}/{company["logo"]}" alt="{clean(company["name"])}">'

def sheet(content, label, cls='', anchor=''):
    n = len(pages)+1
    pages.append(f'''<section class="sheet {cls}" id="{anchor or 'page-'+str(n)}"><header class="running"><a href="#contents">이윤정 <span>B2C SERVICE PLANNER</span></a><span>{clean(label)}</span></header><main class="page-body">{content}</main><footer class="folio"><span>LEE YOONJUNG · PORTFOLIO</span><a href="#contents">목차</a><span>{n:02d}</span></footer></section>''')

cover = '''<p class="eyebrow cover-kicker">B2C 서비스 기획 · 7년 차</p><h1 class="cover-title">고객이 선택할<br>이유를 만드는<br>기획자, 이윤정입니다.</h1><p class="cover-intro">고객의 불편과 관심에서 출발해<br>서비스 기획, 제휴, 출시 후 운영까지 연결합니다.</p><div class="cover-companies">'''
for company, pid in [('hankook','music'),('jeju','care')]:
    c=companies[company]
    cover+=f'<div>{logo(c)}<p>{clean(c["period"])}</p>{photo(CATALOG[pid]["images"][0])}<h2>{"브랜드 캠페인 · 고객 참여" if company=="hankook" else "부가서비스 · 예약·구매 기획"}</h2><p>{clean(c["intro"])}</p></div>'
cover+='</div><p class="cover-bottom">한국타이어앤테크놀로지 · 제주항공<br>16개 프로젝트의 문제, 실행, 성과와 인사이트</p>'
sheet(cover, 'PORTFOLIO', 'cover')

contents='''<p class="eyebrow">CAREER & CONTENTS</p><h1>서비스 기획에서<br>제휴와 고객 참여까지.</h1><p class="intro">제주항공에서 6년간 부가서비스의 상품·예약·판매 과정을 기획하고, 개발 요건 정의부터 출시 후 운영 개선까지 맡았습니다. 한국타이어에서는 브랜드 캠페인, 제휴, 온라인 마케팅으로 고객의 참여와 구매 접점을 넓혔습니다.</p>'''
for cid in ['hankook','jeju']:
    c=companies[cid]
    contents+=f'<section class="contents-company"><div class="contents-brand">{logo(c)}<p>{clean(c["team"])}<br>{clean(c["period"])}</p></div><ol class="contents-list">'
    for pid in ORDER:
        p=projects[pid]
        if p['company']!=cid: continue
        start=3+ORDER.index(pid)*2
        contents+=f'<li><a href="#case-{pid}"><span>{clean(p["name"])}</span><span>{start:02d} - {start+1:02d}</span></a></li>'
    contents+='</ol></section>'
contents+='<p class="contents-note">모든 사례는 역량 · 프로젝트 · 성과 · 인사이트 순서입니다. <a href="#sources">자료와 이미지 출처 35 - 36</a></p>'
sheet(contents, '경력 요약 · 목차', 'contents', 'contents')

for idx,pid in enumerate(ORDER,1):
    p=projects[pid];s=NARRATIVES[pid];c=companies[p['company']];media=CATALOG[pid]
    heading=f'<div class="case-meta"><span>PROJECT {idx:02d} / {clean(c["name"])}</span><span>{clean(p["period"])}</span></div>'
    heading+=f'<h1 class="case-title">{clean(p["name"])}</h1><p class="status">{clean(p["status"])}</p>'
    first=heading+f'''<section class="case-block"><h2 class="section-title"><b>01</b> 역량</h2><h3 class="capability-title">{clean(s['capability'])}</h3><p>{clean(s['evidence'])}</p></section><section class="case-block project-block"><h2 class="section-title"><b>02</b> 프로젝트</h2><p class="case-summary">{clean(p['summary'])}</p><div class="two-columns"><div><h3>어떤 문제가 있었나</h3><p>{clean(s['problem'])}</p></div><div><h3>무엇을 판단하고 바꿨나</h3><p>{clean(s['decision'])}</p></div></div><h3 class="actions-title">담당 업무</h3><ol class="actions">{''.join('<li>'+clean(a)+'</li>' for a in p['actions'])}</ol></section>'''
    first+=f'<div class="hero-media">{photo(media["images"][0])}<p class="image-context">{clean(media["context"])}</p></div>'
    sheet(first, '역량 · 프로젝트', 'case-page', 'case-'+pid)
    second=heading+f'''<section class="case-block"><h2 class="section-title"><b>03</b> 성과</h2><div class="results">{''.join('<p>'+clean(r)+'</p>' for r in p['results'])}</div><h3>이 결과가 의미하는 것</h3><p>{clean(s['outcome'])}</p><p class="result-note">{clean(p['note'])}</p></section><section class="case-block reflection"><h2 class="section-title"><b>04</b> 인사이트</h2><h3>이 경험에서 배운 점</h3><p>{clean(s['learning'])}</p><h3>다음 기획의 기준</h3><p>{clean(s['next_step'])}</p></section>'''
    if len(media['images'])>1:
        second+='<div class="supporting-media">'+''.join(photo(i) for i in media['images'][1:])+'</div>'
    else:
        second+=f'<div class="closing-thought"><span>이 프로젝트에서 보여준 역량</span><p>{clean(s["capability"])}</p></div>'
    sheet(second, '성과 · 인사이트', 'case-page results-page')

for pageindex in range(2):
    source='<p class="eyebrow">SOURCES & NOTES</p><h1>자료와 이미지 출처</h1>'
    if pageindex==0:
        source+='''<p class="source-intro">제공받은 경력기술서와 확인된 담당 업무를 바탕으로 구성했습니다. 진행 상태는 경력기술서 작성 시점 기준입니다. 실적과 목표를 구분하고, 비교 기간·계절성·공동 기여 등 수치 해석에 필요한 조건은 각 사례에 표시했습니다. 인사이트는 해당 경험을 바탕으로 편집한 회고입니다.</p>'''
    else:
        source+='''<p class="source-intro">사진·화면·로고의 권리는 각 원 권리자에게 있습니다. 공개 이미지를 프로젝트 설명에 사용했으며, 작성자가 직접 촬영·디자인한 결과물이라는 의미는 아닙니다. 아래 자료명을 누르면 원 출처로 이동합니다.</p>'''
    source+='<div class="source-grid">'
    for pid in ORDER[pageindex*8:(pageindex+1)*8]:
        item=CATALOG[pid]
        source+=f'<section><h2>{clean(projects[pid]["name"])}</h2><p>{clean(item["context"])}</p><ul>'+''.join(f'<li><a href="{e(i["source"],quote=True)}">{clean(i["caption"])}</a></li>' for i in item['images'])+'</ul></section>'
    source+='</div><p class="source-end">한글 서체 SUIT · 회사 워드마크는 공식 로고 원본 사용<br>개인 연락처 및 비공개 경력기술서 원문은 포함하지 않았습니다.</p>'
    sheet(source, f'출처 {pageindex+1} / 2', 'source-page', 'sources' if pageindex==0 else 'sources-2')

css=f'''@font-face{{font-family:SUIT;src:url("{ASSETS}/SUIT-Variable.woff2") format("woff2");font-weight:100 900;font-display:block}}
@page{{size:A4;margin:0}}
*{{box-sizing:border-box}}html,body{{margin:0;padding:0}}body{{font-family:SUIT,sans-serif;color:#222423;background:#e2e0db;font-size:9.4pt;line-height:1.6;word-break:keep-all;overflow-wrap:break-word;-webkit-print-color-adjust:exact;print-color-adjust:exact}}h1,h2,h3,p,figure,ol,ul{{margin:0}}a{{color:inherit;text-decoration:none}}h1,h2,h3{{letter-spacing:-.035em}}h1{{font-size:26pt;line-height:1.22;font-weight:650}}h3{{font-size:9.7pt;line-height:1.45;margin-bottom:5pt;font-weight:650}}p{{color:#545c52}}.sheet{{width:210mm;height:297mm;padding:13mm 17mm 11mm;display:flex;flex-direction:column;background:#f8f7f4;break-after:page;page-break-after:always;position:relative}}.sheet:last-child{{break-after:auto;page-break-after:auto}}.running{{display:flex;justify-content:space-between;align-items:center;padding-bottom:9pt;border-bottom:1px solid #d8dbd1;font-size:8pt;margin-bottom:14pt;flex-shrink:0}}.running>a{{font-weight:700;font-size:10pt}}.running>a span{{font-size:6pt;letter-spacing:.06em;color:#757c72;margin-left:7pt;font-weight:400}}.running>span{{font-size:7pt;color:#757c72}}.page-body{{flex:1;min-height:0}}.folio{{display:flex;justify-content:space-between;align-items:center;font-size:6.5pt;color:#7a8076;border-top:1px solid #d8dbd1;padding-top:7pt;margin-top:12pt;flex-shrink:0;letter-spacing:.03em}}.folio a{{margin-left:auto;margin-right:18pt}}.eyebrow{{font-size:8pt;letter-spacing:.08em;color:#72796b;margin-bottom:14pt}}.logo{{width:142pt;height:35pt;object-fit:contain;object-position:left center}}.logo.jeju{{width:112pt}}.cover-kicker{{margin-top:27pt;margin-bottom:22pt}}.cover-title{{font-size:36pt;line-height:1.27;letter-spacing:-.055em}}.cover-intro{{margin-top:20pt;font-size:12pt;line-height:1.7}}.cover-companies{{display:grid;grid-template-columns:1fr 1fr;gap:17pt;margin-top:33pt}}.cover-companies>div{{min-width:0}}.cover-companies>div>p{{font-size:8pt;line-height:1.7;margin-top:5pt}}.cover-companies h2{{font-size:10pt;margin-top:12pt;font-weight:650}}.cover-companies figure{{margin-top:12pt}}.cover-companies .image-frame{{height:110pt;background:#ecece6}}.cover-companies .image-frame img{{width:100%;height:100%;object-fit:cover}}.cover-companies figcaption{{display:none}}.cover-bottom{{font-size:8pt;margin-top:26pt;color:#7a8076}}.intro{{font-size:10pt;line-height:1.8;margin-top:15pt;margin-bottom:18pt}}.contents-brand{{display:flex;justify-content:space-between;align-items:center;margin-bottom:6pt}}.contents-brand .logo{{width:115pt;height:28pt}}.contents-brand .logo.jeju{{width:95pt}}.contents-brand>p{{font-size:7.2pt;text-align:right;color:#7a8076}}.contents-company{{margin-top:14pt}}.contents-list{{list-style:none;padding:0}}.contents-list li a{{display:flex;justify-content:space-between;gap:15pt;border-bottom:1px solid #e3e3dc;padding:4.8pt 0;font-size:8.5pt;line-height:1.25}}.contents-list li a>span:last-child{{white-space:nowrap;color:#a04d32;font-size:7.5pt}}.contents-note{{font-size:7pt;margin-top:12pt;color:#7a8076}}.contents-note a{{display:block;color:#a04d32}}.case-meta{{display:flex;justify-content:space-between;gap:12pt;font-size:6.8pt;letter-spacing:.02em;color:#7a8076;margin-bottom:9pt}}.case-title{{font-size:22pt;line-height:1.3}}.status{{font-size:7.5pt;color:#8b5843;margin-top:5pt}}.case-block{{margin-top:15pt}}.section-title{{font-size:8pt;font-weight:550;color:#777d72;margin-bottom:9pt;letter-spacing:0;display:flex;align-items:center;gap:7pt}}.section-title b{{font-weight:400;color:#a1a694}}.capability-title{{font-size:13pt;line-height:1.4;margin-bottom:7pt}}.case-summary{{font-size:9.6pt;line-height:1.7;margin-bottom:10pt}}.two-columns{{display:grid;grid-template-columns:1fr 1fr;gap:17pt}}.two-columns p{{font-size:8.7pt;line-height:1.7}}.actions-title{{margin-top:11pt}}.actions{{padding-left:13pt;font-size:8.2pt;line-height:1.65;color:#60685b}}.actions li+li{{margin-top:3pt}}.hero-media{{margin-top:14pt}}.image-frame{{width:100%;height:135pt;display:flex;align-items:center;justify-content:center;background:#efeee9}}.image-frame img{{display:block;width:100%;height:100%;object-fit:contain}}figcaption{{font-size:6.5pt;line-height:1.45;color:#7d8378;margin-top:5pt}}.image-context{{font-size:6.5pt;line-height:1.5;color:#858a80;margin-top:3pt}}.results{{padding:11pt 14pt;background:#ecebe3;border-left:2px solid #b14d2c;margin-bottom:12pt}}.results p{{font-size:10.5pt;line-height:1.7;font-weight:600;color:#30382d}}.results p+p{{margin-top:5pt}}.result-note{{font-size:7pt;line-height:1.6;margin-top:7pt;color:#82887c}}.reflection{{border-top:1px solid #d8dbd1;padding-top:13pt}}.reflection h3:not(:first-child){{margin-top:10pt}}.reflection p{{font-size:9.4pt;line-height:1.8}}.supporting-media{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:13pt;margin-top:16pt}}.supporting-media .image-frame{{height:148pt}}.supporting-media figure:only-child{{grid-column:1/-1}}.closing-thought{{margin-top:28pt;padding-top:17pt;border-top:1px solid #d8dbd1}}.closing-thought span{{font-size:7pt;color:#7a8076}}.closing-thought p{{font-size:17pt;line-height:1.5;color:#3e4b35;margin-top:9pt}}.source-intro{{font-size:9pt;line-height:1.8;margin-top:16pt;margin-bottom:22pt}}.source-grid{{display:grid;grid-template-columns:1fr 1fr;gap:19pt 22pt}}.source-grid section{{border-top:1px solid #d8dbd1;padding-top:8pt}}.source-grid h2{{font-size:10pt;line-height:1.4;margin-bottom:6pt}}.source-grid p{{font-size:7.5pt;line-height:1.65}}.source-grid ul{{font-size:7.5pt;line-height:1.7;padding-left:11pt;margin-top:5pt;color:#8d4b31}}.source-end{{margin-top:18pt;font-size:7pt;line-height:1.7;color:#848a7f}}
/* Compact variants are applied only when measured content needs a little room. */
.sheet.compact .case-title{{font-size:20pt}}.sheet.compact .case-block{{margin-top:12pt}}.sheet.compact .hero-media .image-frame{{height:110pt}}.sheet.compact .supporting-media .image-frame{{height:125pt}}.sheet.compact .case-summary{{margin-bottom:8pt}}.sheet.compact .reflection p{{line-height:1.7}}.sheet.compact .two-columns p{{line-height:1.6}}.sheet.compact .hero-media{{margin-top:10pt}}
@media screen{{.sheet{{margin:20px auto;box-shadow:0 3px 24px #0002}}}}'''
css = css[css.index('@page'):]
css = font_faces + css
css = css.replace('font-size:9.4pt', 'font-size:9.8pt').replace('font-size:8.7pt', 'font-size:9.2pt').replace('font-size:8.2pt', 'font-size:8.7pt').replace('height:135pt', 'height:170pt').replace('height:148pt', 'height:168pt').replace('font-size:6.5pt;line-height', 'font-size:7pt;line-height')
html='<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>이윤정 | B2C 서비스 기획 포트폴리오</title><style>'+css+'</style></head><body>'+''.join(pages)+'</body></html>'
(OUT/'portfolio-print.html').write_text(html)
print(f'Composed {len(pages)} A4 pages at {OUT / "portfolio-print.html"}')
