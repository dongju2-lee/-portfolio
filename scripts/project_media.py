"""Project-specific public imagery; source metadata is kept beside each image."""
from pathlib import Path
from html import escape
import json
ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT/'site/assets/projects/catalog.json').read_text())

def render_media(project):
    entry = CATALOG[project['id']]
    figures = []
    for index, item in enumerate(entry['images']):
        src = 'assets/' + item['file']
        caption = escape(item['caption'])
        alt = escape(item['alt'], quote=True)
        figures.append(f'''<figure class="media-item media-{item.get('type','photo')}"><button class="media-enlarge" type="button" data-image="{escape(src)}" data-caption="{caption}" aria-label="{alt} 크게 보기"><span class="media-image-frame"><img src="{escape(src)}" alt="{alt}" width="{item['width']}" height="{item['height']}" loading="lazy" decoding="async"></span><span class="media-zoom-label">크게 보기</span></button><figcaption><span>{caption}</span><a href="{escape(item['source'],quote=True)}" target="_blank" rel="noopener noreferrer">출처</a></figcaption></figure>''')
    return f'''<div class="project-visual project-media media-layout-{entry['layout']}"><div class="media-gallery">{''.join(figures)}</div><p class="media-context">{escape(entry['context'])}</p></div>'''

def render_media_credits():
    result = '<h2>프로젝트별 이미지 자료</h2><p>공개 자료를 프로젝트 설명에 사용했습니다. 사진·화면의 제작자는 각 출처에 표시된 권리자이며, 포트폴리오 작성자가 직접 촬영·디자인한 결과물이라는 의미는 아닙니다. 현재 공개된 서비스 자료와 당시 프로젝트 자료는 캡션에서 구분합니다.</p><div class="media-credit-list">'
    for pid,entry in CATALOG.items():
        result += f'<section><h3><a href="{pid}.html">{escape(entry["name"])}</a></h3><p>{escape(entry["context"])}</p><ul>'
        for item in entry['images']:
            result += f'<li><a href="{escape(item["source"],quote=True)}" target="_blank" rel="noopener noreferrer">{escape(item["caption"])}</a></li>'
        result += '</ul></section>'
    return result + '</div>'

LIGHTBOX = '''<dialog class="media-dialog" aria-labelledby="media-dialog-caption"><div class="media-dialog-bar"><p id="media-dialog-caption"></p><button type="button" class="media-dialog-close">닫기</button></div><div class="media-dialog-stage"><img class="media-dialog-image" alt=""></div></dialog>'''
