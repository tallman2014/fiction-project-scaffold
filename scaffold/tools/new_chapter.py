#!/usr/bin/env python3
from __future__ import annotations
import argparse
import json
from pathlib import Path

CN = {
    0:'零',1:'一',2:'二',3:'三',4:'四',5:'五',6:'六',7:'七',8:'八',9:'九',10:'十',
    11:'十一',12:'十二',13:'十三',14:'十四',15:'十五',16:'十六',17:'十七',18:'十八',19:'十九',
    20:'二十',21:'二十一',22:'二十二',23:'二十三',24:'二十四',25:'二十五',26:'二十六',27:'二十七',28:'二十八',29:'二十九',30:'三十',
    31:'三十一',32:'三十二',33:'三十三',34:'三十四',35:'三十五',36:'三十六',37:'三十七',38:'三十八',39:'三十九',40:'四十',
    41:'四十一',42:'四十二',43:'四十三',44:'四十四',45:'四十五',46:'四十六',47:'四十七',48:'四十八',49:'四十九',50:'五十',
    51:'五十一',52:'五十二',53:'五十三',54:'五十四',55:'五十五',56:'五十六',57:'五十七',58:'五十八',59:'五十九',60:'六十'
}


def cn_num(n: int) -> str:
    return CN.get(n, str(n))


def safe_title(title: str) -> str:
    return title.replace('/', '／').replace(':', '：').strip()


def main() -> None:
    parser = argparse.ArgumentParser(description='Create draft / summary / prep files for a new chapter.')
    parser.add_argument('--number', type=int, required=True)
    parser.add_argument('--title', required=True)
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[1]
    config = json.loads((project_root / 'project.json').read_text(encoding='utf-8'))
    unit = config.get('unitLabel', '章')
    title = safe_title(args.title)
    num_cn = cn_num(args.number)
    prefix = f'第{args.number:02d}{unit}_{title}'
    heading = f'第{num_cn}{unit} {title}'

    draft = project_root / config['draftDir'] / f'{prefix}.md'
    summary = project_root / config['summaryDir'] / f'{prefix}_摘要.md'
    prep = project_root / config['prepDir'] / f'{prefix}_章节准备包.md'

    draft.parent.mkdir(parents=True, exist_ok=True)
    summary.parent.mkdir(parents=True, exist_ok=True)
    prep.parent.mkdir(parents=True, exist_ok=True)

    if not draft.exists():
        draft.write_text(f'# {heading}\n\n这里开始写正文。\n', encoding='utf-8')
    if not summary.exists():
        summary.write_text(
            f'# {heading}_摘要\n\n## 本{unit}完成内容\n\n## 关键推进\n\n## 人物变化\n\n## 伏笔推进 / 回收\n\n## 与下一{unit}接口\n',
            encoding='utf-8'
        )
    if not prep.exists():
        prep.write_text(
            f'# {heading}_章节准备包\n\n## 本{unit}功能\n\n## 主要人物\n\n## 关键场景\n\n## 必须推进\n\n## 不能写歪的地方\n\n## 接口\n',
            encoding='utf-8'
        )

    print('Created:')
    print(' -', draft)
    print(' -', summary)
    print(' -', prep)


if __name__ == '__main__':
    main()
