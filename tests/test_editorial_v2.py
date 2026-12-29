import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))


class EditorialV2(unittest.TestCase):
    def test_next_edition_uses_six_soft_weights(self):
        from summarize import editorial_prompt
        self.assertIn('依次四个分区', editorial_prompt('2026-12-29'))
        prompt = editorial_prompt('2026-12-30')
        for label, weight in [('AI 行业动态与趋势',25),('AI 产品与应用',25),('商业模式与创业实践',20),('Agent 与自动化',15),('职业发展与个人成长',10),('底层技术与学术前沿',5)]:
            self.assertIn(f'{label}：{weight}%', prompt)
        self.assertIn('不是配额', prompt)

    def test_reader_contract_keeps_empty_lanes_and_story_fields(self):
        from editorial_v2 import reader_payload, COLUMNS
        from generate_site import parse_digest
        md = '> 🎯 今日一句话：测试\n\n' + '\n'.join(f'## {emoji} {zh}\n' + ('- **产品案例**：描述\n  - 重要性：★★★★☆ / 5\n  - 为什么重要：影响\n  - 谈资角度：问题\n  - 来源：[原文](https://example.com/story)\n' if i == 1 else '本期无符合标准的条目。\n') for i, (_,emoji,zh,_,_) in enumerate(COLUMNS))
        payload = reader_payload(parse_digest(md), '2026-12-30', True)
        self.assertEqual(len(payload['sections']), 6)
        self.assertEqual(payload['stats']['stories'], 1)
        self.assertEqual(payload['sections'][0]['items'], [])
        item = payload['sections'][1]['items'][0]
        self.assertEqual((item['importance'], item['why'], item['angle']), (4, '影响', '问题'))
        self.assertEqual(item['sources'][0]['url'], 'https://example.com/story')
        self.assertEqual(payload['audio'], '2026-12-30.mp3')

    def test_routine_price_watch_is_bounded_in_candidate_pool(self):
        from summarize import prioritize_global_candidates
        rows = [{'title': f'API pricing update {i}', 'importance_hint': 5, 'metadata': {}} for i in range(8)]
        rows.extend([{'title':'AI workplace case study', 'importance_hint':3, 'metadata':{}}])
        selected = prioritize_global_candidates({'news': rows})['news']
        self.assertEqual(selected[0]['title'], 'AI workplace case study')
        self.assertLessEqual(len(selected), 4)
