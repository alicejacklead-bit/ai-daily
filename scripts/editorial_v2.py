"""Editorial contract for the public Global edition and its reading preview."""
from datetime import date
import re

START = '2026-12-30'
EMPTY = '本期无符合标准的条目。'
COLUMNS = (
    ('industry', '🌐', 'AI 行业动态与趋势', 'AI Industry & Trends', 25),
    ('products', '🎨', 'AI 产品与应用', 'AI Products & Applications', 25),
    ('business', '💼', '商业模式与创业实践', 'Business Models & Startup Practice', 20),
    ('automation', '🤖', 'Agent 与自动化', 'Agents & Automation', 15),
    ('career', '🌱', '职业发展与个人成长', 'Careers & Personal Growth', 10),
    ('research', '🔬', '底层技术与学术前沿', 'Foundational Tech & Research', 5),
)

PRICE = re.compile(r'\b(?:api pricing|model pricing|price cuts?|per token|model price)\b|(?:API|模型).{0,5}(?:报价|定价|价格|降价)|聚合商.{0,4}(?:报价|调价)', re.I)


def routine_price(item):
    label = item.get('source', '') + ' ' + item.get('title', '')
    return bool(PRICE.search(label) or ('[页面变动]' in label and re.search(r'价格|定价|pricing', label, re.I)))


def reader_payload(digest, edition, has_audio):
    by_name = {cat['name']: cat['items'] for cat in digest['categories']}
    if not all(zh in by_name for _, _, zh, _, _ in COLUMNS):
        return None
    day = date.fromisoformat(edition)
    sections, stories = [], []
    for i, (slug, _, zh, en, weight) in enumerate(COLUMNS, 1):
        items = [dict(id=f'{slug}-{n}', rank=f'{n:02d}', title=row['title'], desc=row['desc'],
                      importance=row['star_count'], why=row['value'], angle=row['app'], sources=row['sources'], section=zh)
                 for n, row in enumerate(by_name[zh], 1)]
        stories.extend(items)
        sections.append(dict(slug=slug, label=zh, en=en, no=f'{i:02d}', weight=weight, tone='brand', items=items))
    thesis = digest.get('headline', '')
    obs = digest['observation'].removeprefix(f'🎯 {thesis} ').strip() if thesis else digest['observation']
    opps = []
    for _, lines in digest.get('insights', []):
        for line in lines:
            title, delim, body = line.partition('：')
            opps.append(dict(title=title if delim else '', desc=body if delim else line))
    return dict(date=edition, weekday='星期'+'一二三四五六日'[day.weekday()], week=f'第 {day.isocalendar().week} 周',
                thesis=thesis, observation=obs, opportunities=opps, sections=sections,
                audio=f'{edition}.mp3' if has_audio else None, keywords=[],
                top3=[x['id'] for x in sorted(stories, key=lambda x: -x['importance'])[:3]],
                stats=dict(stories=len(stories), sections=len(sections),
                           sources=len({s['url'] for x in stories for s in x['sources']}),
                           minutes=max(1, round(sum(len(x['desc'])+len(x['why'])+len(x['angle']) for x in stories)/500))))
