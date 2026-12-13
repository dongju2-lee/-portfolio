"""Public portfolio boundary. Private working documents must stay outside site/."""
from pathlib import Path
ALLOWED_PROVIDED = {'care-poster-1.webp','business-poster-1.webp','business-poster-2.webp','move-photo-170140393.webp','move-photo-01.webp','move-photo-02.webp','move-photo-03.webp','move-photo-04.webp','move-photo-05.webp','move-photo-06.webp','move-photo-07.webp','move-photo-08.webp','move-photo-09.webp','move-photo-172401324.webp'}
def validate_public_media(root, catalog):
    evidence=root/'site/assets/projects/evidence'
    unexpected={p.name for p in evidence.iterdir() if p.is_file()}-ALLOWED_PROVIDED
    if unexpected:raise ValueError('Unreviewed/private source captures in site: '+', '.join(sorted(unexpected)))
    for entry in catalog.values():
        for item in entry['images']:
            if item.get('source_kind')=='provided':
                if Path(item['file']).name not in ALLOWED_PROVIDED:raise ValueError('Private source capture in public catalog')
                if item.get('visibility') not in ('customer-facing','finished-product'):raise ValueError('Missing public media classification')
