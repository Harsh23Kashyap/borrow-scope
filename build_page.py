from pathlib import Path
root=Path(__file__).resolve().parent
source=root/'web-src'
s=(source/'page.html').read_text()
for key,value in {'STYLE':(source/'style.css').read_text(),'HASH':(root/'site/data-hash.txt').read_text().strip(),'EDITOR':(source/'editor.html').read_text()}.items():s=s.replace('@@'+key+'@@',value)
assert '@@' not in s
(root/'site/index.html').write_text(s)
