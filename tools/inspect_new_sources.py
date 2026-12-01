from pathlib import Path
from openpyxl import load_workbook
import json
from collections import Counter

files = [
    Path(r"E:/xwechat_files/wxid_4pdkigdub1do22_1275/msg/file/2026-12/六级高频500词 - 副本.xlsx"),
    Path(r"E:/xwechat_files/wxid_4pdkigdub1do22_1275/msg/file/2026-12/四级高频500词.xlsx"),
]

for path in files:
    print(f"\nFILE: {path} exists={path.exists()} size={path.stat().st_size if path.exists() else 0}")
    wb = load_workbook(path, read_only=True, data_only=False)
    print("SHEETS:", wb.sheetnames)
    for ws in wb.worksheets:
        print(f"SHEET {ws.title!r}: rows={ws.max_row} cols={ws.max_column}")
        for row in ws.iter_rows(min_row=1, max_row=min(ws.max_row, 12), values_only=True):
            print(json.dumps(row, ensure_ascii=True))
        words=[]
        for row in ws.iter_rows(min_row=3, values_only=True):
            word=str(row[0] or '').strip().lower()
            if word:
                words.append(word)
        counts=Counter(words)
        print(f"WORD_ROWS={len(words)} UNIQUE={len(counts)} DUPLICATES={sum(v-1 for v in counts.values())}")
        print("DUPLICATE_WORDS=", json.dumps([k for k,v in counts.items() if v>1][:30], ensure_ascii=True))
