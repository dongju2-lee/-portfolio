"""Reviewed project evidence, with original proportions and explicit provenance."""
from pathlib import Path
from html import escape
import json
ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT/'site/assets/projects/catalog.json').read_text())
from public_media_policy import validate_public_media
validate_public_media(ROOT, CATALOG)

def figure(item):
    src='assets/'+item['file']
    caption=escape(item['caption'])
    alt=escape(item['alt'],quote=True)
    ratio=item['width']/item['height']
    orientation='portrait' if ratio<.85 else 'landscape' if ratio>1.2 else 'square'
    provided=item.get('source_kind')=='provided'
    provenance=escape(item.get('source_document','공개 자료'))
    return f'''<figure class="media-item media-{item.get('type','photo')} orientation-{orientation}" style="--source-width:{item['width']}px"><button class="media-enlarge" type="button" data-image="{escape(src)}" data-caption="{caption}" aria-label="{alt} 크게 보기"><span class="media-image-frame"><img src="{escape(src)}" alt="{alt}" width="{item['width']}" height="{item['height']}" loading="lazy" decoding="async"></span><span class="media-zoom-label">크게 보기</span></button><figcaption><span>{caption}<small>{provenance}</small></span><a href="{escape(item['source'],quote=True)}" target="_blank" rel="noopener noreferrer">{'캡처 원본' if provided else '출처'}</a></figcaption></figure>'''

def process_summary(project, compact=False):
    labels=project['steps']
    items=''.join(f'<li><span>{n:02d}</span><strong>{escape(label)}</strong></li>' for n,label in enumerate(labels,1))
    return f'''<div class="process-summary {'process-compact' if compact else ''}"><p class="process-caption">{'CUSTOMER EXPERIENCE' if compact else '프로젝트 설명용 요약'}</p><ol>{items}</ol></div>'''

def render_media(project):
    entry=CATALOG[project['id']]
    if not entry['images']: return process_summary(project)
    groups=entry.get('groups')
    if not groups:
        return f'''<div class="project-visual project-media media-layout-natural"><div class="media-gallery">{''.join(figure(i) for i in entry['images'])}</div><p class="media-context">{escape(entry['context'])}</p></div>'''
    parts=[]
    for number,g in enumerate(groups,1):
        items=[i for i in entry['images'] if i.get('group')==g['id']]
        if not items: continue
        layout=g['layout']
        count=0 if g.get('collapsed') else g.get('visible',4 if layout=='photos' else len(items))
        gallery='<div class="media-gallery">'+''.join(figure(i) for i in items[:count])+'</div>' if count else ''
        if len(items)>count:
            label='관련 자료' if g.get('collapsed') else '추가 자료'
            gallery+=f'<details class="evidence-more"><summary>{label} {len(items)-count}장 보기<span aria-hidden="true">+</span></summary><div class="media-gallery">'+''.join(figure(i) for i in items[count:])+'</div></details>'
        parts.append(f'''<section class="evidence-group evidence-{layout}"><header class="evidence-heading"><span class="evidence-index">PROJECT MATERIAL / {number:02d}</span><h3>{escape(g['title'])}</h3><p>{escape(g['description'])}</p></header><div class="evidence-content">{gallery}</div></section>''')
    return '<div class="project-visual project-media media-layout-evidence">'+''.join(parts)+f'<p class="media-context">{escape(entry["context"])}</p></div>'

def render_media_credits():
    result='<h2>프로젝트별 이미지 자료</h2><p>본인이 제공한 완성 제품 사진과 고객용 안내물, 출처가 있는 공개 참고 이미지를 사용합니다. 내부 시스템·운영 화면·요건정의서·미공개 기획 문서는 포함하지 않습니다. 공개 참고 자료를 본인이 촬영하거나 디자인한 작업물로 제시하지 않습니다.</p><div class="media-credit-list">'
    for pid,entry in CATALOG.items():
        result+=f'<section><h3><a href="{pid}.html">{escape(entry["name"])}</a></h3><p>{escape(entry["context"])}</p><ul>'
        for item in entry['images']:
            result+=f'<li><a href="{escape(item["source"],quote=True)}" target="_blank" rel="noopener noreferrer">{escape(item["caption"])}</a></li>'
        result+='</ul></section>'
    return result+'</div>'

LIGHTBOX='''<dialog class="media-dialog" aria-labelledby="media-dialog-caption"><div class="media-dialog-bar"><p id="media-dialog-caption"></p><button type="button" class="media-dialog-size" aria-pressed="false">원본 크기</button><button type="button" class="media-dialog-close">닫기</button></div><div class="media-dialog-stage"><img class="media-dialog-image" alt=""></div></dialog>'''
