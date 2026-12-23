"""Gera PartiuLucro-site.html: o site inteiro num arquivo só (imagens, fonte e política de privacidade embutidas)."""
import base64, io, re, sys
from PIL import Image

def uri_img(path, size=None, fmt='WEBP', q=85):
    im = Image.open(path).convert('RGBA' if fmt == 'PNG' else 'RGB')
    if size: im = im.resize((size, size), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, fmt, quality=q) if fmt != 'PNG' else im.save(b, fmt)
    return f'data:image/{fmt.lower()};base64,' + base64.b64encode(b.getvalue()).decode()

logo = uri_img('assets/logo.png', 96)
s = open('index.html').read()
s = s.replace('assets/fontes/archivo.woff2', 'data:font/woff2;base64,' + base64.b64encode(open('assets/fontes/archivo.woff2', 'rb').read()).decode())
s = s.replace('assets/logo-completo.png', uri_img('assets/logo-completo.png', 320)).replace('assets/logo.png', logo)
s = s.replace('assets/favicon.png', uri_img('assets/favicon.png', 64, 'PNG')).replace('assets/apple-touch-icon.png', uri_img('assets/apple-touch-icon.png', 180, 'PNG'))
p = open('privacidade.html').read()
corpo = p[p.index('<main class="wrap">') + len('<main class="wrap">'):p.index('</main>')]
css = p[p.index('<style>') + 7:p.index('</style>')]
regras = []
for linha in css.strip().splitlines():
    if linha.startswith(('@font-face', '*{', 'body{', 'header{', '.topo', 'footer{')): continue
    sel, dec = linha.split('{', 1)
    regras.append(','.join('.priv ' + x.strip() for x in sel.split(',')) + '{' + dec)
priv = f'''
<section id="privacidade" class="priv" aria-label="Política de privacidade">
<style>
.priv{{display:none;position:fixed;inset:0;z-index:50;overflow-y:auto;background:#04090B;line-height:1.65}}
.priv:target{{display:block}}
.priv-topo{{position:sticky;top:0;display:flex;justify-content:space-between;align-items:center;padding:14px 24px;background:rgba(4,9,11,.94);border-bottom:1px solid #11241D;backdrop-filter:blur(10px)}}
.priv-topo a{{color:#F2F6F3;font-weight:700;border:1px solid #1D382C;border-radius:99px;padding:10px 18px}}
{chr(10).join(regras)}
</style>
<div class="priv-topo"><span class="marca" style="font-size:20px"><img src="{logo}" alt="" width="32" height="32" style="border-radius:8px"><span>Partiu <b>Lucro</b></span></span><a href="#">Voltar ao site</a></div>
<div class="wrap" style="padding-bottom:72px">{corpo}</div>
</section>
'''
s = s.replace('privacidade.html', '#privacidade').replace('</body>', priv + '</body>', 1)
saida = sys.argv[1] if len(sys.argv) > 1 else 'PartiuLucro-site.html'
open(saida, 'w').write(s)
print(saida, len(s) // 1024, 'KB')
