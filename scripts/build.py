"""Build every career project as a static, dependency-free GitHub Pages site."""
from pathlib import Path
from html import escape
from project_catalog import PROJECTS, COMPANIES
from project_narratives import NARRATIVES
from project_media import render_media, render_media_credits, LIGHTBOX, CATALOG, process_summary
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'site'
def e(value): return escape(str(value), quote=True)
def br(value): return '<br>'.join(e(value).split('\n'))
BY_ID = {p['id']: p for p in PROJECTS}
ORDER = ['music','drive','fragrance','care','upgrade','growth','bike-case','bike','sports','dutyfree','d2c','seat48','bundle','senior','wifi','pss']
assert set(ORDER) == set(BY_ID) == set(NARRATIVES)
PROJECTS = [BY_ID[pid] for pid in ORDER]

def head(title, kind=''):
    return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#f8f7f4"><title>{e(title)} · 이윤정</title><meta name="description" content="이윤정의 B2C 서비스 기획 포트폴리오. 제주항공의 부가서비스 예약·판매 기획과 한국타이어의 브랜드 캠페인 경험을 고객의 문제, 실행, 성과로 소개합니다."><link rel="icon" href="assets/favicon.svg" type="image/svg+xml"><link rel="preload" href="assets/SUIT-Variable.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="assets/capabilities.css"><link rel="stylesheet" href="assets/project-media.css"><link rel="stylesheet" href="assets/page-navigation.css"><link rel="stylesheet" href="assets/editorial.css"><script src="assets/project-media.js" defer></script><script src="assets/capabilities.js" defer></script></head><body class="{kind}"><a class="skip" href="#main">본문으로 이동</a><div class="reading-progress" aria-hidden="true"></div><header class="site-header"><a class="identity" href="index.html">이윤정<span>B2C Service Planner</span></a><nav aria-label="주 메뉴"><a href="hankook.html" {'aria-current="page"' if kind=='company-hankook' else ''}>한국타이어</a><a href="jeju.html" {'aria-current="page"' if kind=='company-jeju' else ''}>제주항공</a><a href="resume.html" {'aria-current="page"' if kind=='resume' else ''}>경력 소개</a></nav></header>'''

def footer():
    return '''<footer class="site-footer"><div><strong>이윤정</strong><p>B2C 서비스 기획 포트폴리오</p></div><a href="credits.html">자료·이미지 출처</a><a href="index.html#capabilities">처음으로</a></footer>''' + LIGHTBOX + '</body></html>'

def brand(c):
    return f'<img class="brand-logo {c["id"]}-logo" src="assets/{c["logo"]}" alt="{c["name"]}" width="240" height="60">'

def company_card(c):
    rows = ''
    for n, (label, ids) in enumerate(c['capabilities']):
        panel = f'links-{c["id"]}-{n}'
        links = ''.join(f'<a href="{pid}.html"><span>{e(BY_ID[pid]["name"])}</span><small>상세 보기</small></a>' for pid in ids)
        rows += f'''<div class="capability"><button class="capability-trigger" aria-expanded="false" aria-controls="{panel}"><span>{e(label)}</span><span class="capability-plus" aria-hidden="true">+</span></button><div class="capability-links" id="{panel}" hidden><span class="panel-label">관련 프로젝트</span>{links}</div></div>'''
    entry = CATALOG['music' if c['id']=='hankook' else 'care']
    featured = entry.get('cover',entry['images'][0])
    return f'''<section class="company-card {c['id']}"><div class="company-top">{brand(c)}<span class="company-period">{c['period']}</span></div><p class="company-intro">{c['intro']}</p><a class="company-preview" href="{c['id']}.html" aria-label="{e(c['name'])} 프로젝트 목록"><img src="assets/{featured['file']}" alt="{e(featured['alt'])}" width="{featured['width']}" height="{featured['height']}" decoding="async"></a><div class="capability-list">{rows}</div><a class="company-all" href="{c['id']}.html">{c['name']} 프로젝트 전체 보기</a></section>'''

def visual(p):
    return render_media(p)

def stage(n, name): return f'<div class="stage-label"><span>0{n}</span><h3>{name}</h3></div>'

def project(p, index, detail=False):
    c = next(c for c in COMPANIES if c['id']==p['company'])
    actions = ''.join(f'<li>{e(a)}</li>' for a in p['actions'])
    results = ''.join(f'<p>{e(r)}</p>' for r in p['results'])
    story = NARRATIVES[p['id']]
    context = f'''<div class="case-context"><div><h3>어떤 문제가 있었나</h3><p>{e(story['problem'])}</p></div><div><h3>무엇을 판단하고 바꿨나</h3><p>{e(story['decision'])}</p></div></div>'''
    heading = 'h1' if detail else 'h2'
    related = '' if detail else f'<a class="read-alone" href="{p["id"]}.html">이 프로젝트만 보기</a>'
    return f'''<article class="project chapter-{p['company']}" id="{p['id']}" data-project data-title="{e(p['name'])}"><div class="project-metadata"><span>{index:02d} / {e(p['name'])}</span><span>{e(p['period'])} <i>{e(p['status'])}</i></span></div><section class="capability-stage" id="capability">{stage(1,'역량')}<div class="capability-evidence"><h2>{e(story['capability'])}</h2><p>{e(story['evidence'])}</p></div></section><section class="project-stage" id="project">{stage(2,'프로젝트')}<div class="project-layout"><div class="project-copy"><{heading}>{br(p['title'])}</{heading}><p class="project-summary">{e(p['summary'])}</p><ol class="project-actions">{actions}</ol>{related}</div>{context}{visual(p)}</div></section><section class="outcome-stage" id="outcome">{stage(3,'성과')}<div class="outcome-copy"><div class="result-highlights">{results}</div><div class="result-explanation"><h3>이 결과가 의미하는 것</h3><p>{e(story['outcome'])}</p></div><small>{e(p['note'])}</small></div></section><section class="insight-stage" id="insight">{stage(4,'인사이트')}<div class="case-reflection"><div><h3>이 경험에서 배운 점</h3><p>{e(story['learning'])}</p></div><details class="reflection-more"><summary>다음 기획에 적용할 점</summary><p>{e(story['next_step'])}</p></details></div></section></article>'''

def home():
    cards=''.join(company_card(c) for c in COMPANIES)
    photo=CATALOG['bike-case']['images'][0]
    strengths=[
        ('01','예약 과정을 설계합니다.','어린이 케어 신청을 전화에서 온라인으로 옮겼습니다. 보호자 인증과 현장 운영 조건을 함께 정리했습니다.','care','어린이 안심 케어'),
        ('02','참여할 이유를 만듭니다.','관객이 직접 사진과 영상을 올리는 이벤트를 기획했습니다. 네 페스티벌에서 참여 콘텐츠 500건 이상을 확보했습니다.','music','DRIVE 뮤직 프로젝트'),
        ('03','제휴를 실제 상품으로 만듭니다.','방콕 제조사를 직접 만나 계약하고 제주항공 전용 케이스를 제작·수입했습니다. 예약과 사용 안내도 함께 개선했습니다.','bike-case','자전거 캐링백')]
    rows=''.join(f'''<a class="strength-case" href="{pid}.html"><span class="strength-number">{n}</span><div><h3>{title}</h3><p>{copy}</p></div><span class="strength-project">{label}<small>프로젝트 보기</small></span></a>''' for n,title,copy,pid,label in strengths)
    s=head('고객이 선택할 이유를 만드는 기획자','portfolio')
    s+=f'''<main id="main"><section class="intro-cover wrap"><div class="intro-copy"><p class="eyebrow">B2C 서비스 기획 · 이윤정</p><h1>고객이 선택할 이유를<br>만드는 기획자.</h1><p class="intro-statement">서비스를 기획하고,<br>고객이 쓰는 순간까지 챙깁니다.</p><p class="intro-description">제주항공에서 6년간 예약·구매 과정을 개선하고,<br>한국타이어에서 브랜드 참여와 구매를 연결했습니다.</p><a class="intro-link" href="#capabilities">경력과 프로젝트 보기</a></div><figure class="intro-photo"><img src="assets/{photo['file']}" alt="본인이 제공한 제주항공과 MOVE의 완성 하드 케이스 사진" width="{photo['width']}" height="{photo['height']}"><figcaption><span>제휴사 발굴부터 완성 제품까지.</span><small>제주항공 × MOVE · 본인 제공 사진</small></figcaption></figure></section><section class="overview wrap" id="capabilities"><div class="section-heading"><h2>한국타이어, 그리고 제주항공.</h2><span>CAREER</span></div><div class="company-grid">{cards}</div><div class="overview-bottom"><span>한국타이어 3개 · 제주항공 13개 프로젝트</span><a href="resume.html">전체 경력 소개</a></div></section><section class="strengths wrap"><div class="section-heading"><div><p class="eyebrow">서비스 기획자로서의 강점</p><h2>제가 잘하는 일은<br>이 경험들로 설명할 수 있습니다.</h2></div></div><div class="strength-list">{rows}</div></section></main>'''
    return s+footer()

def project_card(p, i):
    entry=CATALOG[p['id']]
    image=entry['images'][0] if entry['images'] else None
    preview=(f'<div class="project-card-image type-{image.get("type","photo")}"><img src="assets/{image["file"]}" alt="{e(image["alt"])}" width="{image["width"]}" height="{image["height"]}" loading="lazy" decoding="async"></div>' if image else '<div class="project-card-image type-process">'+process_summary(p,True)+'</div>')
    return f'''<a class="project-card" href="{p['id']}.html" id="{p['id']}">{preview}<div class="project-card-copy"><div class="card-kicker"><span>{i:02d} / {e(p['status'])}</span><span>{e(p['period'])}</span></div><p class="card-skill">{e(NARRATIVES[p['id']]['capability'])}</p><h2>{e(p['name'])}</h2><p class="card-result">{e(p['results'][0])}</p><span class="card-open">프로젝트 상세 보기</span></div></a>'''

def company_page(c):
    projects=[p for p in PROJECTS if p['company']==c['id']]
    other=next(x for x in COMPANIES if x['id']!=c['id'])
    s=head(c['name']+' 프로젝트','company-'+c['id'])
    s+=f'''<main id="main" class="wrap collection"><nav class="breadcrumbs" aria-label="현재 위치"><a href="index.html">홈</a><span aria-current="page">{e(c['name'])}</span></nav><header class="collection-heading">{brand(c)}<p class="eyebrow">{e(c['team'])} · {e(c['period'])}</p><h1>{e(c['intro'])}</h1><p>각 프로젝트에서 문제를 정의한 과정, 담당 역할과 실행 결과를 소개합니다.</p></header><div class="project-index">{''.join(project_card(p,i+1) for i,p in enumerate(projects))}</div><a class="other-company" href="{other['id']}.html"><span>다른 회사의 프로젝트</span><strong>{e(other['name'])}</strong></a></main>'''
    return s+footer()

OUT.mkdir(exist_ok=True)
(OUT/'index.html').write_text(home())
for c in COMPANIES: (OUT/(c['id']+'.html')).write_text(company_page(c))
for i,p in enumerate(PROJECTS):
    c=next(c for c in COMPANIES if c['id']==p['company'])
    s = head(p['name'], 'detail') + f'''<main id="main" class="wrap detail-main"><nav class="breadcrumbs" aria-label="현재 위치"><a href="index.html">홈</a><a href="{c['id']}.html">{e(c['name'])}</a><span aria-current="page">{e(p['name'])}</span></nav><nav class="detail-sections" aria-label="프로젝트 목차"><a href="#capability">01 역량</a><a href="#project">02 프로젝트</a><a href="#outcome">03 성과</a><a href="#insight">04 인사이트</a></nav>''' + project(p,i+1,True)
    s+='<nav class="case-pagination" aria-label="프로젝트 탐색">'
    if i>0:
        prev=PROJECTS[i-1];s+=f'<a href="{prev["id"]}.html"><small>이전 프로젝트</small><strong>{e(prev["name"])}</strong></a>'
    s+=f'<a class="case-list" href="{c["id"]}.html#{p["id"]}">{e(c["name"])} 목록</a>'
    if i+1<len(PROJECTS):
        nxt=PROJECTS[i+1];s+=f'<a href="{nxt["id"]}.html"><small>다음 프로젝트</small><strong>{e(nxt["name"])}</strong></a>'
    s+='</nav>'
    (OUT/(p['id']+'.html')).write_text(s+'</main>'+footer())
s = head('경력 소개','resume') + '<main id="main" class="wrap document"><p class="eyebrow">CAREER OVERVIEW</p><h1>이윤정 <span>B2C 서비스 기획자</span></h1><p>고객이 선택할 이유를 만드는 7년 차 B2C 서비스 기획자입니다. 제주항공에서 6년간 부가서비스의 상품·예약·판매 과정을 기획하고, 개발 요건 정의부터 출시 후 운영 개선까지 맡았습니다. 한국타이어에서는 브랜드 캠페인, 제휴, 온라인 마케팅으로 고객이 참여하고 구매 화면에 도달하는 과정을 기획했습니다.</p><p>예약 서비스 설계에 제휴 상품 출시와 캠페인 운영 경험을 더해, 고객이 서비스를 발견하고 이용하는 과정을 함께 다룹니다.</p><button class="print-button" type="button">경력 요약 인쇄</button>'
for c in COMPANIES:
    s+=f'<section class="resume-company">{brand(c)}<p>{c["team"]} · {c["period"]}</p>'
    for p in PROJECTS:
        if p['company']!=c['id']: continue
        s+=f'<article class="resume-project"><h2><a href="{p["id"]}.html">{e(p["name"])}</a></h2><small>{p["period"]} · {p["status"]}</small><p class="resume-skill">{e(NARRATIVES[p["id"]]["capability"])}</p><a class="resume-detail" href="{p["id"]}.html">담당 업무와 성과 보기</a></article>'
    s+='</section>'
(OUT/'resume.html').write_text(s+'</main>'+footer())
credits=[('한국타이어 공식 로고','https://asset.hankooktire.com/content/dam/hankooktire/local/img/main/main-key-visual/pc/logo.svg'),('제주항공 공식 로고','https://static.jejuair.net/hpgg/resources/images/etc/logo-header-jejuair.png'),('에어 하우스 공간 콘셉트 이미지','https://www.hankooktire.com/kr/ko/company/media-list/media-detail.633273.html'),('월드 디제이 페스티벌 공식 포스터','https://www.hankooktire.com/global/ko/company/media-list/media-detail.633390.html'),('S2O KOREA 공식 포스터','https://www.hankooktire.com/kr/ko/company/media-list/media-detail.633540.html'),('DRIVE CARMEET 공식 이미지','https://www.hankooktire.com/kr/ko/company/media-list/media-detail.633837.html'),('어린이 안심 케어 사진 / 제주항공 제공','https://www.jejumaeil.net/news/articleView.html?idxno=331832'),('라운델 자전거 케이스 이미지','https://www.roundel.cc/CS/?bmode=view&idx=12373248'),('자전거 하드 케이스 공식 제품 이미지','https://static.jejuair.net/hpgg/resources/images/etc/img_carringbag_spec_1.jpg')]
s=head('자료와 이미지 출처')+'<main id="main" class="wrap document"><h1>자료와 이미지 출처</h1><h2>내용과 성과</h2><p>제공받은 경력기술서 13페이지의 16개 프로젝트와 본인이 확인한 담당 업무를 바탕으로 구성했습니다. 진행 상태는 경력기술서 작성 시점 기준입니다. 비공개 원문은 사이트에 포함하지 않습니다. 인사이트는 해당 경험을 바탕으로 편집한 회고이며, 본인의 최종 검토가 필요합니다.</p><p>실제 실적과 계획·목표를 구분합니다. 프로모션 전후 수치에는 기간·혜택·계절성 등의 영향이 포함될 수 있으며, 모든 수치를 개인 단독 기여나 인과 효과로 해석하지 않습니다. 이미지의 출처와 당시 프로젝트 자료 여부는 각 캡션에 표시했습니다.</p><h2>회사 로고와 공개 이미지</h2><ul>'
s+=''.join(f'<li><a href="{url}" target="_blank" rel="noopener noreferrer">{name}</a></li>' for name,url in credits)
s+='</ul><p>로고·이미지의 권리는 각 원 권리자에게 있습니다. 한국타이어의 에어 하우스 이미지는 실제 현장 사진이 아닌 공식 공간 콘셉트 이미지입니다.</p><h2>서체</h2><p>한글 SUIT Variable, 영문 Figtree를 로컬에서 제공합니다. 회사 워드마크는 공식 로고 원본을 사용합니다.</p><p><a href="assets/SUIT-LICENSE.txt">SUIT 라이선스</a> · <a href="assets/FIGTREE-LICENSE.txt">Figtree 라이선스</a></p></main>'
s=s.replace('</main>',render_media_credits()+'</main>')
(OUT/'credits.html').write_text(s+footer())
(OUT/'404.html').write_text(head('페이지를 찾지 못했습니다')+'<main id="main" class="wrap document"><h1>페이지를 찾지 못했습니다.</h1><a href="index.html">포트폴리오 처음으로</a></main>'+footer())
print(f'Built {len(PROJECTS)} projects / {len(PROJECTS)+6} pages. No network or deployment.')
