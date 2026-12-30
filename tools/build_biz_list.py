"""업소용 상품을 AI와 검색 프로그램이 읽을 수 있는 글자 목록(/biz/list/)으로 만든다.
공개 페이지이므로 제조사 이름, 제조사 품번(JB, W-, MS- 등), 공급가는 절대 넣지 않는다.
사용: python3 tools/build_biz_list.py            (업소용 시트에서 받음)
      python3 tools/build_biz_list.py 목록.json  (시험용)"""
import datetime, html, json, os, re, sys, urllib.request
API = 'https://script.google.com/macros/s/AKfycbyRgH-OFZW0FDn7lmcXTIXF0-QZzFcFDTRwIJj_HpvVoyVuqHF7CPJG2k4yOsWWSorJsA/exec?action=products'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = ROOT + '/biz/list/index.html'
SECRET = re.compile(r'\bJ[BD]\s?-?\d|\bW-\d|\bMS-\d|제조사|공급가|지원', re.I)
HEAD = ['상품번호', '상품명', '분류', '모양', '가로 또는 지름(mm)', '세로(mm)', '높이(mm)', '용량(ml)', '칸 수', '색', '용기 재질', '뚜껑 크기(mm)', '박스 입수']

def size(t):
    m = re.search(r'[ØΦφ]\s*([\d.]+)\s*x\s*([\d.]+)', t)
    if m: return ['원형', m[1], m[1], m[2]]
    m = re.search(r'([\d.]+)\s*x\s*([\d.]+)\s*x\s*([\d.]+)', t)
    if m:
        a, b = sorted((float(m[1]), float(m[2])), reverse=True)
        return ['정사각' if a == b else '사각', '%g' % a, '%g' % b, m[3]]
    return ['확인 필요', '', '', '']

def row(p):
    blocks = {b.get('type'): str(b.get('value', '')) for b in p.get('detailBlocks') or []}
    spec = dict(x.split('=', 1) for x in blocks.get('bizSpec', '').split(';') if '=' in x)
    name, dim, mat = str(p['productName']).strip(), spec.get('사이즈', ''), spec.get('재질', '')
    cat = (blocks.get('category', '').split(',') + ['', ''])[1]
    only = '공용뚜껑' in name
    lid = re.search(r'뚜껑:\s*(\S+)', dim)
    body = re.search(r'용기:\s*(\S+)', mat)
    ml, kan = re.search(r'(\d+)\s*ml', name, re.I), re.search(r'(\d+)칸', name)
    n = '' if only or re.search(r'\d단 도시락', name) else '1'
    return [p['productCode'], name, cat + (' (뚜껑만)' if only else ''), *size(dim.split('용기:')[-1]), ml[1] if ml else '',
            kan[1] if kan else n, spec.get('색상', ''), body[1] if body else mat.split(':')[-1], lid[1].replace('mm', '') if lid and not only else '', spec.get('입수', '')]

def main():
    if len(sys.argv) > 1: r = json.load(open(sys.argv[1], encoding='utf-8'))
    else: r = json.load(urllib.request.urlopen(API, timeout=90))
    rows = [row(p) for p in r.get('products') or [] if re.fullmatch(r'[A-Z]+-\d+', str(p.get('productCode', '')))] if r.get('success') else []
    old = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
    before = old.count('<tr><td>')
    if not rows or len(rows) < before * 0.5:
        sys.exit(f'상품이 너무 적어 그대로 둡니다: {len(rows)}개 (전에는 {before}개)')
    for x in rows:
        if any(SECRET.search(str(c)) for c in x): sys.exit(f'{x[0]}: 공개하면 안 되는 글자가 있어 멈춥니다')
    rows.sort(key=lambda x: (x[3] != '원형', x[3], -float(x[4] or 0), -float(x[5] or 0), -float(x[6] or 0), x[0]))
    e = lambda t: html.escape(str(t))
    body = '<table>\n<thead><tr>' + ''.join(f'<th>{h}</th>' for h in HEAD) + '</tr></thead>\n<tbody>\n' + '\n'.join('<tr>' + ''.join(f'<td>{e(c)}</td>' for c in x) + '</tr>' for x in rows) + '\n</tbody></table>'
    if body in old: print('변경 없음', len(rows)); return
    day = (datetime.datetime.utcnow() + datetime.timedelta(hours=9)).strftime('%Y-%m-%d %H:%M')
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'w', encoding='utf-8').write(f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>비에스컴퍼니 업소용 용기 규격 목록</title>
<meta name="description" content="비에스컴퍼니 업소용 포장용기의 크기, 용량, 칸 수, 재질 목록">
<link rel="icon" type="image/png" href="/biz/favicon.png">
<style>body{{font:15px/1.5 "Malgun Gothic",sans-serif;margin:20px;color:#222}}table{{border-collapse:collapse;white-space:nowrap}}th,td{{border:1px solid #ccd;padding:4px 8px}}th{{background:#e4eaf5}}div{{overflow-x:auto}}</style>
</head><body>
<h1>비에스컴퍼니 업소용 용기 규격 목록</h1>
<p>상품 {len(rows)}개 · 목록이 바뀐 때 {day} · 상품 화면 주소: https://haenamgonggu.kr/biz/?product=상품번호 · <a href="/biz/">쇼핑몰로 가기</a></p>
<div>{body}</div>
</body></html>
''')
    print('만듦', len(rows))
main()
