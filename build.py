#!/usr/bin/env python3
"""Gera o blog a partir de posts/*.md (só biblioteca padrão do Python 3).

  python3 build.py              publica os posts (ignora rascunhos)
  python3 build.py --rascunhos  inclui rascunhos, para pré-visualizar

Saída: blog.html, blog/<slug>.html e a seção "Do caderno de estudos" da index.html.
Formato de cada post (posts/<slug>.md):

  ---
  titulo: Título do post
  data: 2027-01-15
  tema: Tarot
  resumo: Uma ou duas frases para o card.
  rascunho: sim        (opcional; tire a linha para publicar)
  ---
  Texto em Markdown: ## títulos, **negrito**, *itálico*, [link](url),
  listas com "- " ou "1. ", citações com "> ".
"""
import html, re, sys, unicodedata
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).parent
RASCUNHOS = '--rascunhos' in sys.argv
MESES = ['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro']
NA_HOME = 3

def slugify(t):
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')

def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', lambda m: '<a href="%s">%s</a>' % (m[2].replace('"', '%22'), m[1]), t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', t)
    return t

def markdown(src):
    out = []
    for bloco in re.split(r'\n\s*\n', src.strip()):
        ls = bloco.split('\n')
        if re.match(r'#{2,3} ', ls[0]):
            n = len(ls[0].split()[0])
            out.append('<h%d>%s</h%d>' % (n, inline(ls[0][n+1:]), n))
            if len(ls) > 1: out.append('<p>%s</p>' % inline(' '.join(ls[1:])))
        elif all(re.match(r'[-*] ', l) for l in ls):
            out.append('<ul>%s</ul>' % ''.join('<li>%s</li>' % inline(l[2:]) for l in ls))
        elif all(re.match(r'\d+\. ', l) for l in ls):
            out.append('<ol>%s</ol>' % ''.join('<li>%s</li>' % inline(re.sub(r'^\d+\. ', '', l)) for l in ls))
        elif all(l.startswith('>') for l in ls):
            out.append('<blockquote><p>%s</p></blockquote>' % inline(' '.join(l.lstrip('> ') for l in ls)))
        else:
            out.append('<p>%s</p>' % inline(' '.join(ls)))
    return '\n'.join(out)

def ler(caminho):
    m = re.match(r'---\n(.*?)\n---\n(.*)', caminho.read_text(encoding='utf-8'), re.S)
    if not m: raise SystemExit('%s: faltou o cabeçalho entre ---' % caminho.name)
    meta = dict(l.split(':', 1) for l in m[1].split('\n') if ':' in l)
    meta = {k.strip(): v.strip() for k, v in meta.items()}
    for k in ('titulo', 'data', 'tema', 'resumo'):
        if not meta.get(k): raise SystemExit('%s: falta "%s" no cabeçalho' % (caminho.name, k))
    meta['data'] = date.fromisoformat(meta['data'])
    meta['slug'] = caminho.stem
    meta['tema_slug'] = slugify(meta['tema'])
    meta['corpo'] = markdown(m[2])
    meta['min'] = max(1, round(len(re.findall(r'\w+', m[2])) / 200))
    meta['rascunho'] = meta.get('rascunho', '').lower() in ('sim', 'true', '1')
    return meta

def data_pt(d): return '%d de %s de %d' % (d.day, MESES[d.month-1], d.year)

def card(p, pre=''):
    return ('<a class="post" href="%sblog/%s.html" data-tema="%s"><span class="tema">%s</span>'
            '<h3>%s</h3><p>%s</p><span class="meta">%s · %d min de leitura</span></a>') % (
        pre, p['slug'], p['tema_slug'], html.escape(p['tema']), html.escape(p['titulo']),
        html.escape(p['resumo']), data_pt(p['data']), p['min'])

def temas_de(posts):
    vistos = {}
    for p in posts: vistos.setdefault(p['tema_slug'], p['tema'])
    return sorted(vistos.items(), key=lambda kv: kv[1])

def pagina(pre, titulo, desc, corpo, extra=''):
    cabeca = (RAIZ / 'index.html').read_text(encoding='utf-8')
    brand = re.search(r'<a class="brand".*?</a>', cabeca, re.S)[0].replace('href="./"', 'href="%s"' % (pre or './'))
    tema_btn = re.search(r'<button id="tema".*?</button>', cabeca, re.S)[0]
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titulo)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<meta property="og:title" content="{html.escape(titulo, quote=True)}">
<meta property="og:description" content="{html.escape(desc, quote=True)}">
<meta name="theme-color" content="#0E0D0B">
<link rel="icon" href="{pre}favicon.svg" type="image/svg+xml">
<link rel="icon" href="{pre}img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{pre}img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@400;600&family=Cormorant+Garamond:ital,wght@0,500;1,500&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{pre}style.css">
<script src="{pre}common.js"></script>
</head>
<body>
<header class="top"><nav class="wrap">
{brand}
<a href="{pre}horas.html">Horas<span class="longo"> planetárias</span></a><a href="{pre}blog.html">Blog</a><a class="opcional" href="{pre}./#sobre">Sobre</a>
{tema_btn}
</nav></header>

{corpo}

<footer><div class="wrap">Contato: <a href="mailto:contato@osaberoculto.com.br">contato@osaberoculto.com.br</a></div></footer>
{extra}</body>
</html>
'''

FILTRO = '''<script>
const chips=[...document.querySelectorAll('.chips a')],posts=[...document.querySelectorAll('.post')];
function filtrar(){
  const t=decodeURIComponent(location.hash.slice(1));
  const ativo=chips.some(c=>c.dataset.tema===t)?t:'';
  chips.forEach(c=>c.toggleAttribute('aria-current',c.dataset.tema===ativo));
  posts.forEach(p=>p.hidden=!!ativo&&p.dataset.tema!==ativo);
}
addEventListener('hashchange',filtrar);filtrar();
</script>
'''

def main():
    posts = [ler(f) for f in sorted((RAIZ / 'posts').glob('*.md'))]
    posts = [p for p in posts if RASCUNHOS or not p['rascunho']]
    posts.sort(key=lambda p: p['data'], reverse=True)

    # páginas dos posts
    (RAIZ / 'blog').mkdir(exist_ok=True)
    for velho in (RAIZ / 'blog').glob('*.html'): velho.unlink()
    for p in posts:
        corpo = f'''<main class="wrap narrow texto artigo">
<article>
<p class="voltar"><a href="../blog.html#{p['tema_slug']}">← {html.escape(p['tema'])}</a></p>
<h1>{html.escape(p['titulo'])}</h1>
<p class="meta">{data_pt(p['data'])} · {p['min']} min de leitura</p>
{p['corpo']}
</article>
<p class="mais-blog"><a class="mais" href="../blog.html">← Todos os posts</a></p>
</main>'''
        (RAIZ / 'blog' / (p['slug'] + '.html')).write_text(
            pagina('../', p['titulo'] + ' · O Saber Oculto', p['resumo'], corpo), encoding='utf-8')

    # página do blog
    if posts:
        chips = '<a href="#" data-tema="">Todos</a>' + ''.join(
            '<a href="#%s" data-tema="%s">%s</a>' % (s, s, html.escape(n)) for s, n in temas_de(posts))
        lista = '<div class="chips" aria-label="Filtrar por tema">%s</div>\n<div class="posts">\n%s\n</div>' % (
            chips, '\n'.join(card(p) for p in posts))
        extra = FILTRO
    else:
        lista, extra = '<p class="nota">Os primeiros textos estão a caminho.</p>', ''
    corpo = f'''<main class="wrap blog">
<section>
<h1>Caderno de estudos</h1>
<p class="lead">Anotações de quem está estudando: tarot, rituais e tudo o que aparece pelo caminho enquanto preparo os vídeos.</p>
{lista}
</section>
</main>'''
    (RAIZ / 'blog.html').write_text(pagina('', 'Blog · O Saber Oculto',
        'Estudos sobre tarot, rituais e ocultismo, por O Saber Oculto.', corpo, extra), encoding='utf-8')

    # seção da home (entre os marcadores)
    if posts:
        chips = ''.join('<a href="blog.html#%s">%s</a>' % (s, html.escape(n)) for s, n in temas_de(posts))
        secao = f'''<section class="blog-home" aria-labelledby="blog-t">
<h2 id="blog-t">Do caderno de estudos</h2>
<div class="chips">{chips}</div>
<div class="posts">
{chr(10).join(card(p) for p in posts[:NA_HOME])}
</div>
<a class="mais" href="blog.html">Ver todos os posts →</a>
</section>

{DIVISOR}
'''
    else:
        secao = ''
    idx = (RAIZ / 'index.html').read_text(encoding='utf-8')
    novo = re.sub(r'(<!--posts-->\n).*?(<!--/posts-->)', lambda m: m[1] + secao + m[2], idx, flags=re.S)
    if novo == idx and '<!--posts-->' not in idx: raise SystemExit('index.html sem os marcadores <!--posts-->')
    (RAIZ / 'index.html').write_text(novo, encoding='utf-8')
    print('%d post(s) publicados%s' % (len(posts), ' (com rascunhos)' if RASCUNHOS else ''))

DIVISOR = re.search(r'<div class="divisor".*?</div>', (RAIZ / 'index.html').read_text(encoding='utf-8'), re.S)[0]

if __name__ == '__main__': main()
