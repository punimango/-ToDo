"""Web版(claude.aiの成果物)用に www/index.html を書き出す。
違いはフォントの読み込み先だけ(端末内のfonts/ → Google Fonts)。"""
import sys
src,dst=sys.argv[1],sys.argv[2]
s=open(src,encoding='utf-8').read()
a='<link href="fonts/fonts.css" rel="stylesheet">'
assert s.count(a)==1
s=s.replace(a,'<link rel="preconnect" href="https://fonts.googleapis.com">\n<link href="https://fonts.googleapis.com/css2?family=Anton&family=Space+Grotesk:wght@500;700&family=Zen+Kaku+Gothic+New:wght@500;700;900&display=swap" rel="stylesheet">')
open(dst,'w',encoding='utf-8').write(s)
