"""Build every career project as a static, dependency-free GitHub Pages site."""
from pathlib import Path
from html import escape
from project_catalog import PROJECTS, COMPANIES
from project_media import render_media, render_media_credits, LIGHTBOX
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'site'
def e(value): return escape(str(value), quote=True)
def br(value): return '<br>'.join(e(value).split('\n'))
BY_ID = {p['id']: p for p in PROJECTS}

def head(title, kind=''):
    return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#f8f7f4"><title>{e(title)} · 이윤정</title><meta name="description" content="이윤정의 B2C 서비스 기획 포트폴리오. 한국타이어와 제주항공의 16개 프로젝트를 역량, 프로젝트, 성과, 인사이트 순서로 소개합니다."><link rel="icon" href="assets/favicon.svg" type="image/svg+xml"><link rel="preload" href="assets/SUIT-Variable.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="assets/capabilities.css"><link rel="stylesheet" href="assets/project-media.css"><script src="assets/project-media.js" defer></script><script src="assets/capabilities.js" defer></script></head><body class="{kind}"><a class="skip" href="#main">본문으로 이동</a><div class="reading-progress" aria-hidden="true"></div><header class="site-header"><a class="identity" href="index.html">이윤정<span>Service planner</span></a><nav aria-label="주 메뉴"><a href="index.html#capabilities">역량과 프로젝트</a><a href="resume.html">경력 요약</a></nav></header>'''

def footer():
    return '''<footer class="site-footer"><div><strong>이윤정</strong><p>B2C 서비스 기획 포트폴리오</p></div><a href="credits.html">자료·이미지 출처</a><a href="index.html#capabilities">처음으로</a></footer>''' + LIGHTBOX + '</body></html>'

def brand(c):
    return f'<img class="brand-logo {c["id"]}-logo" src="assets/{c["logo"]}" alt="{c["name"]}" width="240" height="60">'

def company_card(c):
    rows = ''
    for n, (label, ids) in enumerate(c['capabilities']):
        panel = f'links-{c["id"]}-{n}'
        links = ''.join(f'<a href="#{pid}"><span>{e(BY_ID[pid]["name"])}</span><small>프로젝트 보기</small></a>' for pid in ids)
        rows += f'''<div class="capability"><button class="capability-trigger" aria-expanded="false" aria-controls="{panel}"><span>{e(label)}</span><span class="capability-plus" aria-hidden="true">+</span></button><div class="capability-links" id="{panel}" hidden><span class="panel-label">관련 프로젝트</span>{links}</div></div>'''
    return f'''<section class="company-card {c['id']}"><div class="company-top">{brand(c)}<span class="company-period">{c['period']}</span></div><p class="company-intro">{c['intro']}</p><div class="capability-list">{rows}</div><a class="company-all" href="#company-{c['id']}">{c['name']} 프로젝트 순서대로 보기</a></section>'''

def visual(p):
    return render_media(p)

def stage(n, name): return f'<div class="stage-label"><span>0{n}</span><h3>{name}</h3></div>'

def project(p, index, detail=False):
    c = next(c for c in COMPANIES if c['id']==p['company'])
    actions = ''.join(f'<li>{e(a)}</li>' for a in p['actions'])
    results = ''.join(f'<p>{e(r)}</p>' for r in p['results'])
    heading = 'h1' if detail else 'h2'
    related = '' if detail else f'<a class="read-alone" href="{p["id"]}.html">이 프로젝트만 보기</a>'
    return f'''<article class="project chapter-{p['company']}" id="{p['id']}" data-project data-title="{e(p['name'])}"><div class="project-metadata"><span>{index:02d} / {e(p['name'])}</span><span>{e(p['period'])} <i>{e(p['status'])}</i></span></div><section class="capability-stage">{stage(1,'역량')}<p>{e(p['skill'])}</p></section><section class="project-stage">{stage(2,'프로젝트')}<div class="project-layout"><div class="project-copy"><{heading}>{br(p['title'])}</{heading}><p class="project-summary">{e(p['summary'])}</p><ol class="project-actions">{actions}</ol>{related}</div>{visual(p)}</div></section><section class="outcome-stage">{stage(3,'성과')}<div class="outcome-copy">{results}<small>{e(p['note'])}</small></div></section><section class="insight-stage">{stage(4,'인사이트')}<p>{e(p['insight'])}</p></section></article>'''

def home():
    cards = ''.join(company_card(c) for c in COMPANIES)
    s = head('고객이 이용하는 과정을 바꾸는 기획', 'portfolio')
    s += f'''<main id="main"><section class="overview wrap" id="capabilities"><div class="overview-heading"><div><p class="eyebrow">이윤정 · B2C 서비스 기획자</p><h1><span>전화 예약을 온라인으로.</span><span>공연 관객을 브랜드의 팬으로.</span></h1></div><p class="overview-guide">어떤 일을 할 수 있는지 먼저 보세요.<br><span class="desktop-hint">역량에 마우스를 올리면</span><span class="touch-hint">역량을 누르면</span> 관련 프로젝트가 나옵니다.</p></div><div class="company-grid">{cards}</div><div class="overview-bottom"><span>한국타이어 3개 · 제주항공 13개 프로젝트</span><span>역량 <b>—</b> 프로젝트 <b>—</b> 성과 <b>—</b> 인사이트</span></div></section>'''
    for c in COMPANIES:
        projects=[p for p in PROJECTS if p['company']==c['id']]
        s += f'''<section class="company-chapter wrap" id="company-{c['id']}" aria-label="{c['name']} 프로젝트"><div class="company-heading"><div>{brand(c)}<p>{c['team']} · {c['period']}</p></div><a href="#capabilities">다른 역량으로 이동</a></div>'''
        for p in projects: s += project(p, PROJECTS.index(p)+1)
        s += '</section>'
    s += '''<section class="closing wrap" id="about"><p class="eyebrow">다음에도, 고객이 쓰는 서비스를.</p><h2>참여하는 이유부터<br>구매하고 이용하는 과정까지.</h2><p>제주항공에서는 예약과 구매 과정을, 한국타이어에서는 참여와 온라인 마케팅을 기획했습니다. 이 경험을 바탕으로 고객이 직접 쓰는 B2C 서비스를 계속 만들고 싶습니다.</p><a class="solid-link" href="resume.html">전체 경력 요약 보기</a></section></main><nav class="chapter-dock" aria-label="현재 프로젝트" hidden><a href="#capabilities">역량으로 찾기</a><span class="current-project"></span><a class="next-project" href="#music">다음 프로젝트</a></nav>'''
    return s + footer()

OUT.mkdir(exist_ok=True)
(OUT/'index.html').write_text(home())
for i,p in enumerate(PROJECTS):
    s = head(p['name'], 'detail') + '<main id="main" class="wrap detail-main"><a class="back-link" href="index.html#'+p['id']+'">전체 프로젝트로 돌아가기</a>' + project(p,i+1,True)
    if i+1<len(PROJECTS):
        nxt=PROJECTS[i+1]
        s += f'<a class="next-case" href="{nxt["id"]}.html"><small>다음 프로젝트</small><strong>{e(nxt["name"])}</strong></a>'
    (OUT/(p['id']+'.html')).write_text(s+'</main>'+footer())
s = head('경력 요약','resume') + '<main id="main" class="wrap document"><p class="eyebrow">CAREER OVERVIEW</p><h1>이윤정 <span>B2C 서비스 기획자</span></h1><button class="print-button" type="button">인쇄 / PDF 저장</button>'
for c in COMPANIES:
    s+=f'<section class="resume-company">{brand(c)}<p>{c["team"]} · {c["period"]}</p>'
    for p in PROJECTS:
        if p['company']!=c['id']: continue
        s+=f'<article class="resume-project"><h2><a href="{p["id"]}.html">{e(p["name"])}</a></h2><small>{p["period"]} · {p["status"]}</small><dl><dt>역량</dt><dd>{e(p["skill"])}</dd><dt>프로젝트</dt><dd>{e(p["summary"])}</dd><dt>성과</dt><dd>{e(" ".join(p["results"]))}</dd><dt>인사이트</dt><dd>{e(p["insight"])}</dd></dl><p class="evidence-note">{e(p["note"])}</p></article>'
    s+='</section>'
(OUT/'resume.html').write_text(s+'</main>'+footer())
credits=[('한국타이어 공식 로고','https://asset.hankooktire.com/content/dam/hankooktire/local/img/main/main-key-visual/pc/logo.svg'),('제주항공 공식 로고','https://static.jejuair.net/hpgg/resources/images/etc/logo-header-jejuair.png'),('에어 하우스 공간 콘셉트 이미지','https://www.hankooktire.com/kr/ko/company/media-list/media-detail.633273.html'),('월드 디제이 페스티벌 공식 포스터','https://www.hankooktire.com/global/ko/company/media-list/media-detail.633390.html'),('S2O KOREA 공식 포스터','https://www.hankooktire.com/kr/ko/company/media-list/media-detail.633540.html'),('DRIVE CARMEET 공식 이미지','https://www.hankooktire.com/kr/ko/company/media-list/media-detail.633837.html'),('어린이 안심 케어 사진 / 제주항공 제공','https://www.jejumaeil.net/news/articleView.html?idxno=331832'),('라운델 자전거 케이스 이미지','https://www.roundel.cc/CS/?bmode=view&idx=12373248'),('자전거 하드 케이스 공식 제품 이미지','https://static.jejuair.net/hpgg/resources/images/etc/img_carringbag_spec_1.jpg')]
s=head('자료와 이미지 출처')+'<main id="main" class="wrap document"><h1>자료와 이미지 출처</h1><h2>내용과 성과</h2><p>제공받은 경력기술서 13페이지의 16개 프로젝트와 본인이 확인한 담당 업무를 바탕으로 구성했습니다. 진행 상태는 경력기술서 작성 시점 기준입니다. 비공개 원문은 사이트에 포함하지 않습니다. 인사이트는 해당 경험을 바탕으로 편집한 회고이며, 본인의 최종 검토가 필요합니다.</p><p>실제 실적과 계획·목표를 구분합니다. 프로모션 전후 수치에는 기간·혜택·계절성 등의 영향이 포함될 수 있으며, 모든 수치를 개인 단독 기여나 인과 효과로 해석하지 않습니다. 이미지의 출처와 당시 프로젝트 자료 여부는 각 캡션에 표시했습니다.</p><h2>회사 로고와 공개 이미지</h2><ul>'
s+=''.join(f'<li><a href="{url}" target="_blank" rel="noopener noreferrer">{name}</a></li>' for name,url in credits)
s+='</ul><p>로고·이미지의 권리는 각 원 권리자에게 있습니다. 한국타이어의 에어 하우스 이미지는 실제 현장 사진이 아닌 공식 공간 콘셉트 이미지입니다.</p><h2>서체</h2><p>한글 SUIT Variable, 영문 Figtree를 로컬에서 제공합니다. 회사 워드마크는 공식 로고 원본을 사용합니다.</p><p><a href="assets/SUIT-LICENSE.txt">SUIT 라이선스</a> · <a href="assets/FIGTREE-LICENSE.txt">Figtree 라이선스</a></p></main>'
s=s.replace('</main>',render_media_credits()+'</main>')
(OUT/'credits.html').write_text(s+footer())
(OUT/'404.html').write_text(head('페이지를 찾지 못했습니다')+'<main id="main" class="wrap document"><h1>페이지를 찾지 못했습니다.</h1><a href="index.html">포트폴리오 처음으로</a></main>'+footer())
print(f'Built {len(PROJECTS)} projects / {len(PROJECTS)+4} pages. No network or deployment.')
