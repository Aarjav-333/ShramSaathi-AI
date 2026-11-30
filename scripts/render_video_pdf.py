from pathlib import Path
import pymupdf
doc=pymupdf.open('tmp/video/grievance.pdf')
for i,p in enumerate(doc):p.get_pixmap(matrix=pymupdf.Matrix(1.5,1.5)).save(f'tmp/video/pdf-{i}.png')
html='<!doctype html><meta charset="utf-8"><title>Actual downloaded grievance PDF</title><style>body{background:#e8ece7;color:#154b45;font:20px Arial;text-align:center;margin:0;padding:20px}h1{font-size:24px}img{display:block;width:650px;margin:20px auto;box-shadow:0 3px 15px #0002}</style><h1>Downloaded grievance PDF · actual file preview</h1>'
html+=''.join(f'<img src="pdf-{i}.png" alt="PDF page {i+1}">' for i in range(len(doc)))
Path('tmp/video/pdf-preview.html').write_text(html,encoding='utf-8')
