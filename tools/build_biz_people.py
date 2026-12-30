"""업소용 영업자마다 이름이 보이는 카톡 미리보기 페이지를 만든다.
  biz/r/RD-0002.html  개인 링크  → /biz/?ref=RD-0002
  biz/c/RD-0002.html  QR 명함    → /biz/card/?c=<주소에 붙은 열쇠글자>
명함 열쇠글자와 전화번호는 공개 저장소에 남지 않도록 절대 적지 않는다.
사용: python3 tools/build_biz_people.py            (업소용 시트에서 활동 중인 사람 목록을 받음)
      python3 tools/build_biz_people.py 목록.json  ([{"ref","name","title"}])"""
import hashlib, html, json, os, re, sys, urllib.request
from PIL import Image, ImageDraw, ImageFont
API = 'https://script.google.com/macros/s/AKfycbyRgH-OFZW0FDn7lmcXTIXF0-QZzFcFDTRwIJj_HpvVoyVuqHF7CPJG2k4yOsWWSorJsA/exec?action=people'
SITE = 'https://haenamgonggu.kr'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc'
VER = '2'  # 그림 모양을 바꾸면 올린다

def font(size, weight='Bold'):
    return ImageFont.truetype(FONT % weight, size, index=1)  # 1 = 한국어

def fit(d, text, width, size):
    while size > 28 and d.textlength(text, font=font(size)) > width:
        size -= 2
    return font(size)

def picture(kind, name, title, path):
    im = Image.open(f'{ROOT}/tools/biz-people/base-{kind}.png').convert('RGB')
    d = ImageDraw.Draw(im)
    full = (name + ' ' + title).strip()
    if kind == 'r':
        d.text((52, 530), full, font=fit(d, full, 490, 76), fill='#fff', anchor='lm')
    else:
        d.text((50, 340), full, font=fit(d, full, 500, 92), fill='#111', anchor='lm')
    im.save(path, quality=90)

def page(kind, ref, name, title, pic):
    full = (name + ' ' + title).strip()
    e = lambda t: html.escape(t, quote=True)
    if kind == 'r':
        head, desc = full + ' · 비에스컴퍼니 업소용 용기', '무료 샘플 신청 · 도시락·탕·반찬·소스 용기를 사업자 가격으로'
        dest, js = f'/?site=biz&ref={ref}', "var u=new URL('/?site=biz&ref=%s',location.origin);new URLSearchParams(location.search).forEach(function(v,k){if(k!=='ref'&&k!=='site')u.searchParams.set(k,v)});location.replace(u.pathname+u.search);" % ref
        say = '업소용 용기 화면'
    else:
        head, desc = full + ' 명함 · 비에스컴퍼니 업소용 용기', '전화 · 연락처 저장 · 용기 보기 · 무료 샘플 신청'
        dest, js = '', "var c=new URLSearchParams(location.search).get('c')||'';location.replace(/^[a-z0-9]{12}$/.test(c)?'/biz/card/?c='+c:'/biz/?ref=%s');" % ref
        say = '명함'
    url = f'{SITE}/biz/{kind}/{ref}'
    refresh = f'<noscript><meta http-equiv="refresh" content="0;url={e(dest)}"></noscript>\n' if dest else ''
    return f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(head)}</title>
<meta name="robots" content="noindex">
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="비에스컴퍼니">
<meta property="og:title" content="{e(head)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/biz/{kind}/{ref}.jpg?v={pic}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="/biz/favicon.png">
{refresh}</head><body style="font-family:sans-serif;text-align:center;padding:40px 16px">
<p><b>{e(full)}</b> {say}으로 이동합니다…</p>
<script>(function(){{{js}}})();</script>
</body></html>
'''

def main():
    if len(sys.argv) > 1:
        people = json.load(open(sys.argv[1], encoding='utf-8'))
    else:
        r = json.load(urllib.request.urlopen(API, timeout=60))
        if not r.get('success') or not isinstance(r.get('people'), list) or not r['people']:
            print('목록을 받지 못해 그대로 둡니다:', r.get('message')); return
        people = r['people']
    keep = set()
    for p in people:
        ref, name, title = str(p.get('ref', '')), str(p.get('name', '')).strip()[:20], str(p.get('title', '')).strip()[:12]
        if not re.fullmatch(r'RD-\d{4,}', ref) or not name:
            continue
        keep.add(ref)
        for kind in 'rc':
            folder = f'{ROOT}/biz/{kind}'; os.makedirs(folder, exist_ok=True)
            pic = hashlib.sha1('|'.join([VER, name, title]).encode()).hexdigest()[:8]
            text, at = page(kind, ref, name, title, pic), f'{folder}/{ref}.html'
            if os.path.exists(at) and open(at, encoding='utf-8').read() == text and os.path.exists(f'{folder}/{ref}.jpg'):
                continue
            picture(kind, name, title, f'{folder}/{ref}.jpg')
            open(at, 'w', encoding='utf-8').write(text); print('만듦', kind, ref)
    if len(sys.argv) == 1:  # 그만둔 사람 정리 (주소는 404.html이 일반 화면으로 보냄)
        for kind in 'rc':
            for f in os.listdir(f'{ROOT}/biz/{kind}'):
                if f.rsplit('.', 1)[0] not in keep:
                    os.remove(f'{ROOT}/biz/{kind}/{f}'); print('지움', kind, f)
main()
