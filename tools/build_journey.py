"""Builds docs/journey.html from DEVELOPMENT-JOURNEY.md.  Needs: pip install markdown"""
import re, markdown
from pathlib import Path
R=Path(__file__).resolve().parent.parent
t=(R/'DEVELOPMENT-JOURNEY.md').read_text().replace('](docs/','](')
b=markdown.markdown(t,extensions=['tables','fenced_code','toc','sane_lists'],extension_configs={'toc':{'toc_depth':'2-2'}})
b=re.sub(r'<p>(<img [^>]*>)</p>',lambda m:'<figure>'+re.sub(r'<img ','<img loading="lazy" ',m[1])+'<figcaption>'+re.search(r'alt="([^"]*)"',m[1])[1]+'</figcaption></figure>',b).replace('<table>','<div class="t"><table>').replace('</table>','</table></div>')
toc=''.join(f'<li><a href="#{i}">{h}</a></li>' for i,h in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>',b))
i=b.index('<hr'); b=b[:i]+f'<details open><summary>Contents</summary><ul class="toc">{toc}</ul></details>'+b[i:]
css=''':root{color-scheme:dark;--bg:#0f172a;--card:#1e293b;--text:#e2e8f0;--text2:#cbd5e1;--muted:#94a3b8;--a1:#fb923c;--a2:#2dd4bf;--line:#334155}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text2);font:17px/1.65 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}main{overflow-wrap:anywhere;max-width:860px;margin:0 auto;padding:24px 16px 80px}
h1,h2,h3{color:var(--text);line-height:1.25}h1{font-size:1.8rem}h2{margin-top:2.8rem;padding-top:1rem;border-top:1px solid var(--line)}h3{margin-top:2rem}a{color:var(--a2)}b,strong{color:var(--text)}hr{border:0}
blockquote{margin:1.2em 0;padding:.4em 1em;border-left:4px solid var(--a1);background:var(--card);border-radius:0 8px 8px 0}figure{margin:1.6em 0}img{width:100%;height:auto;border-radius:8px;border:1px solid var(--line);display:block}figcaption{color:var(--muted);font-size:.9rem;margin-top:.4em}
.t{overflow-x:auto;margin:1.2em 0}table{border-collapse:collapse;width:100%;font-size:.94rem}th,td{overflow-wrap:break-word;min-width:6em;border:1px solid var(--line);padding:7px 10px;text-align:left;vertical-align:top}th{background:var(--card);color:var(--text)}
code{background:var(--card);padding:.1em .35em;border-radius:4px;font-size:.88em;overflow-wrap:anywhere}pre{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:14px;overflow-x:auto;font-size:.86rem;line-height:1.5}pre code{padding:0;overflow-wrap:normal}
details{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 16px}summary{cursor:pointer;font-weight:600;color:var(--text)}.toc{padding-left:0;list-style:none}li{margin:.25em 0}'''
(R/'docs/journey.html').write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark"><title>The Last Chance: development journey</title><style>{css}</style></head><body><main><p><a href="index.html">Back to the film</a></p>{b}</main></body></html>')
