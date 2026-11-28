#!/usr/bin/env python3
"""파트너별 추천 링크 페이지(r/<코드>.html) 만들기.
카톡 미리보기 카드에 '○○ 파트너님이 추천하는 해남공구마켓'이 보이게 하고,
열면 바로 https://haenamgonggu.kr/?ref=<코드>&by=<이름> 으로 이동한다.
사용: python3 tools/make_ref_pages.py partners.tsv   (각 줄: 코드<TAB>이름)
"""
import sys, html, os, urllib.parse

TPL = """<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="robots" content="noindex">
<meta property="og:type" content="website">
<meta property="og:site_name" content="해남공구마켓">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://haenamgonggu.kr/r/{code}">
<meta property="og:image" content="https://haenamgonggu.kr/share.png?v=2">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:image" content="https://haenamgonggu.kr/share.png?v=2">
<meta http-equiv="refresh" content="0;url={dest_attr}">
</head><body style="font-family:sans-serif;text-align:center;padding:40px 16px">
<p>🤝 <b>{name_h}</b> 파트너님이 추천하는 해남공구마켓으로 이동합니다…</p>
<p><a href="{dest_attr}">바로 가기</a></p>
<script>(function(){{try{{var u=new URL({dest_js},location.origin),q=new URLSearchParams(location.search);['utm_source','utm_medium','utm_campaign','utm_content','pick','product','cat'].forEach(function(k){{var v=q.get(k);if(v)u.searchParams.set(k,v)}});location.replace(u.pathname+u.search);}}catch(e){{location.replace({dest_js});}}}})();</script>
</body></html>
"""

def main(path):
    os.makedirs('r', exist_ok=True)
    n = 0
    for line in open(path, encoding='utf-8'):
        parts = line.rstrip('\n').split('\t')
        if len(parts) < 2 or not parts[0].startswith('PT-'):
            continue
        code, name = parts[0].strip(), parts[1].strip()
        dest = '/?ref=' + code + '&by=' + urllib.parse.quote(name)
        title = name + ' 파트너님이 추천하는 해남공구마켓'
        desc = '해남 농부가 직접 전하는 농·수·축산물 공동구매 · ' + name + ' 파트너 추천 링크'
        page = TPL.format(title=html.escape(title), desc=html.escape(desc), code=code,
                          name_h=html.escape(name), dest_attr=html.escape(dest),
                          dest_js='"' + dest + '"')
        open(os.path.join('r', code + '.html'), 'w', encoding='utf-8').write(page)
        n += 1
    print(n, 'pages')

if __name__ == '__main__':
    main(sys.argv[1])
