# -*- coding: utf-8 -*-
"""Generateur site statique hors-ligne. Scan dossier, produit HTML."""
import os, html, urllib.parse, json, math

ROOT = os.path.dirname(os.path.abspath(__file__))
IMAGE_EXTS = {'.jpg','.jpeg','.png','.gif','.webp','.bmp','.svg'}
AUDIO_EXTS = {'.mp3','.ogg','.wav','.flac','.m4a','.aac'}
VIDEO_EXTS = {'.mp4','.webm','.ogv','.mkv','.mov'}
CURSOR_EXTS = {'.cur','.ani'}
MODEL_EXTS = {'.obj','.fbx','.glb','.gltf','.stl'}
PER_PAGE = 50

EXT_CSS = '''<link rel="canonical" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/">
<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.png" type="image/png">
<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.ico" type="image/x-icon">
<link rel="stylesheet" type="text/css" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/style.css" onerror="this.remove()">
<script src="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/script.js" onerror="this.remove()"></script>
<script src="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/menu.js" defer onerror="this.remove()"></script>
<link rel="stylesheet" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/basedusite.css" onerror="this.remove()">'''

SOCIAL = '''<nav class="social-menu">
  <ul>
    <li><a href="https://fr.pinterest.com/pascal509/mes-tableaux-tous-genre/" target="_blank" rel="noopener">Pinterest</a></li>
    <li><a href="https://www.flickr.com/photos/delfossepascal" target="_blank" rel="noopener">Flickr</a></li>
    <li><a href="https://www.tumblr.com/lestoilesdepascal" target="_blank" rel="noopener">Tumblr</a></li>
    <li><a href="https://x.com/PascalDelfossee" target="_blank" rel="noopener">X</a></li>
    <li><a href="https://www.youtube.com/c/DelfossePascal" target="_blank" rel="noopener">YouTube</a></li>
  </ul>
</nav>'''

def rel(target_from_page):
    return target_from_page.replace('\\','/')

def url_encode(p):
    return urllib.parse.quote(p)

def header_tools(rel_root, rel_player):
    return f'''<div class="app-tb" role="toolbar" aria-label="Barre d'outils">
  <div class="app-tb-inner">
    <button type="button" class="tb-btn tb-music" onclick="openMusicPlayer('{rel_player}')">♪ Musique</button>
    <button type="button" class="tb-btn tb-font" onclick="cycleFont()">A Police</button>
    <a class="tb-btn tb-home" href="{rel_root}index.html">⌂ Accueil</a>
    <button type="button" class="tb-btn tb-theme" onclick="toggleTheme()">◐ Mode</button>
  </div>
</div>'''

def page_shell(title, body, rel_root, rel_player, css_class="", extra_head=""):
    return f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
{EXT_CSS}
<link rel="stylesheet" href="{rel_root}assets/site.css">
{extra_head}
</head>
<body class="{css_class}">
<div class="top-bar-wrap">
{SOCIAL}
<header class="ext-menu-host"></header>
{header_tools(rel_root, rel_player)}
</div>
<main class="content">
{body}
</main>
<script src="{rel_root}assets/site.js"></script>
</body>
</html>'''

def fmt_size(n):
    if n < 1024: return f"{n} o"
    if n < 1024*1024: return f"{n/1024:.1f} Ko"
    return f"{n/1024/1024:.2f} Mo"

def scan_folder(path):
    """Renvoie liste fichiers par categorie."""
    out = {'images':[], 'audios':[], 'videos':[], 'cursors':[], 'models':[], 'others':[]}
    try:
        for name in sorted(os.listdir(path)):
            full = os.path.join(path, name)
            if os.path.isdir(full): continue
            ext = os.path.splitext(name)[1].lower()
            stat = os.stat(full)
            entry = {'name':name, 'size':stat.st_size, 'ext':ext}
            if ext in IMAGE_EXTS: out['images'].append(entry)
            elif ext in AUDIO_EXTS: out['audios'].append(entry)
            elif ext in VIDEO_EXTS: out['videos'].append(entry)
            elif ext in CURSOR_EXTS: out['cursors'].append(entry)
            elif ext in MODEL_EXTS: out['models'].append(entry)
            else: out['others'].append(entry)
    except Exception:
        pass
    return out

def category(folder):
    items = scan_folder(folder)
    if items['cursors']: return 'cursors'
    if items['audios'] and not items['images']: return 'audio'
    if items['videos'] and not items['images']: return 'video'
    if items['images']: return 'images'
    if items['models']: return 'models'
    return 'mixed'

# ===== Page generators =====

def gen_image_page(folder_path, rel_folder, depth, page_idx, total_pages, all_images, layout_seed):
    rel_root = '../' * depth
    rel_player = rel_root + 'lecteur.html'
    start = page_idx * PER_PAGE
    chunk = all_images[start:start+PER_PAGE]
    title = f"Galerie {rel_folder} — page {page_idx+1}/{total_pages}" if total_pages>1 else f"Galerie {rel_folder}"
    layouts = ['layout-grid','layout-mosaic','layout-strip','layout-diamond','layout-cards']
    layout_cls = layouts[layout_seed % len(layouts)]

    intro = f'''<section class="intro {layout_cls}">
<h1 class="page-title">{html.escape(rel_folder)}</h1>
<p class="page-desc">Galerie d'images. {len(all_images)} fichiers au total. Page {page_idx+1} sur {total_pages}.</p>
</section>'''

    tiles = []
    for it in chunk:
        url = url_encode(it['name'])
        size = fmt_size(it['size'])
        tiles.append(f'''<figure class="media-tile" data-src="{url}" data-name="{html.escape(it['name'])}">
  <img src="{url}" alt="{html.escape(it['name'])}" loading="lazy" decoding="async" onload="setDims(this)">
  <figcaption>
    <span class="m-name">{html.escape(it['name'])}</span>
    <span class="m-meta"><span class="m-dim">…</span> · {size}</span>
  </figcaption>
</figure>''')
    grid = f'<section class="gallery {layout_cls}">{"".join(tiles)}</section>'

    nav_links = []
    if page_idx > 0:
        prev = "index.html" if page_idx==1 else f"page-{page_idx}.html"
        nav_links.append(f'<a class="nav-btn" href="{prev}">← Précédent</a>')
    for i in range(total_pages):
        href = "index.html" if i==0 else f"page-{i+1}.html"
        cls = "nav-num current" if i==page_idx else "nav-num"
        nav_links.append(f'<a class="{cls}" href="{href}">{i+1}</a>')
    if page_idx < total_pages-1:
        nav_links.append(f'<a class="nav-btn" href="page-{page_idx+2}.html">Suivant →</a>')
    pagination = f'<nav class="pagination">{"".join(nav_links)}</nav>' if total_pages>1 else ''

    lightbox = '''<div id="lightbox" class="lightbox" onclick="closeLightbox(event)">
  <button class="lb-close" onclick="closeLightbox(event,true)">✕</button>
  <button class="lb-prev" onclick="lbNav(-1,event)">‹</button>
  <button class="lb-next" onclick="lbNav(1,event)">›</button>
  <img id="lb-img" alt="">
  <div id="lb-cap"></div>
</div>'''

    body = intro + pagination + grid + pagination + lightbox
    return page_shell(title, body, rel_root, rel_player, css_class=f"page-images {layout_cls}")

def gen_audio_page(folder_path, rel_folder, depth, audios, layout_seed):
    rel_root = '../' * depth
    rel_player = rel_root + 'lecteur.html'
    title = f"Musique — {rel_folder}"
    items = []
    for it in audios:
        url = url_encode(it['name'])
        size = fmt_size(it['size'])
        items.append(f'''<article class="audio-card">
  <h3>{html.escape(it['name'])}</h3>
  <audio controls preload="metadata" src="{url}" onloadedmetadata="setDur(this)"></audio>
  <p class="m-meta">{size} · <span class="m-dur">…</span></p>
</article>''')
    body = f'''<section class="intro">
<h1 class="page-title">Lecteur musique</h1>
<p class="page-desc">Sélection audio du dossier <em>{html.escape(rel_folder)}</em>. {len(audios)} pistes.</p>
<p><button type="button" class="tb-btn tb-music" onclick="openMusicPlayer('{rel_player}')">Ouvrir lecteur indépendant</button></p>
</section>
<section class="audio-list">{"".join(items)}</section>'''
    return page_shell(title, body, rel_root, rel_player, css_class="page-audio")

def gen_video_page(folder_path, rel_folder, depth, videos, layout_seed):
    rel_root = '../' * depth
    rel_player = rel_root + 'lecteur.html'
    title = f"Vidéos — {rel_folder}"
    items = []
    for it in videos:
        url = url_encode(it['name'])
        size = fmt_size(it['size'])
        items.append(f'''<article class="video-card">
  <h3>{html.escape(it['name'])}</h3>
  <video controls preload="metadata" src="{url}" onloadedmetadata="setVideoMeta(this)"></video>
  <p class="m-meta">{size} · <span class="m-dim">…</span> · <span class="m-dur">…</span></p>
</article>''')
    body = f'<section class="intro"><h1 class="page-title">{html.escape(rel_folder)}</h1></section><section class="video-list">{"".join(items)}</section>'
    return page_shell(title, body, rel_root, rel_player, css_class="page-video")

def gen_cursor_page(folder_path, rel_folder, depth, cursors):
    rel_root = '../' * depth
    rel_player = rel_root + 'lecteur.html'
    title = f"Curseurs — {rel_folder}"
    items = []
    for it in cursors:
        url = url_encode(it['name'])
        size = fmt_size(it['size'])
        items.append(f'''<li class="cursor-item">
  <a href="{url}" download>{html.escape(it['name'])}</a>
  <span class="m-meta">{size}</span>
  <span class="hint">Clic droit → Enregistrer sous</span>
</li>''')
    body = f'''<section class="intro">
<h1 class="page-title">Curseurs</h1>
<p class="page-desc">Fichiers <code>.cur</code> et <code>.ani</code>. Téléchargez puis installez via Windows.</p>
</section>
<section class="howto">
<h2>Installation Windows</h2>
<ol>
  <li>Ouvrir <strong>Paramètres</strong> → <strong>Périphériques</strong> → <strong>Souris</strong>.</li>
  <li>Cliquer <strong>Paramètres supplémentaires de la souris</strong>.</li>
  <li>Onglet <strong>Pointeurs</strong> → sélectionner un rôle → <strong>Parcourir…</strong> → choisir le fichier .cur/.ani.</li>
  <li>Appliquer puis OK.</li>
</ol>
<h2>Utilisation</h2>
<p>Une fois installé, le pointeur s'applique globalement. Pour revenir à l'original : même menu → <strong>Utiliser la valeur par défaut</strong>.</p>
</section>
<section class="cursor-list">
<h2>Fichiers disponibles</h2>
<ul>{"".join(items)}</ul>
</section>'''
    return page_shell(title, body, rel_root, rel_player, css_class="page-cursor")

def gen_subfolder_index(folder_path, rel_folder, depth, subfolders):
    """Index de niveau 1 ex /images/index.html listant 00..10."""
    rel_root = '../' * depth
    rel_player = rel_root + 'lecteur.html'
    title = f"{rel_folder}"
    tiles = []
    shapes = ['shape-round','shape-square','shape-rect','shape-diamond','shape-trap']
    for i,sf in enumerate(subfolders):
        thumb = sf['thumb']
        thumb_html = f'<img src="{url_encode(sf["name"])}/{url_encode(thumb)}" alt="{html.escape(sf["name"])}" loading="lazy">' if thumb else f'<div class="tile-noimg">{html.escape(sf["name"])}</div>'
        shape = shapes[i % len(shapes)]
        tiles.append(f'''<a class="folder-tile {shape}" href="{url_encode(sf["name"])}/index.html">
  {thumb_html}
  <span class="tile-label">{html.escape(sf["name"])} <em>({sf["count"]})</em></span>
</a>''')
    body = f'''<section class="intro">
<h1 class="page-title">{html.escape(rel_folder)}</h1>
<p class="page-desc">{len(subfolders)} sous-dossier(s).</p>
</section>
<section class="folder-grid">{"".join(tiles)}</section>'''
    return page_shell(title, body, rel_root, rel_player, css_class="page-subindex")

def gen_root_index(root_entries):
    rel_root = ''
    rel_player = 'lecteur.html'
    shapes = ['shape-round','shape-square','shape-rect','shape-diamond','shape-trap']
    tiles = []
    for i,e in enumerate(root_entries):
        thumb_html = f'<img src="{e["thumb"]}" alt="{html.escape(e["label"])}" loading="lazy">' if e.get('thumb') else f'<div class="tile-noimg">{html.escape(e["label"])}</div>'
        shape = shapes[i % len(shapes)]
        tiles.append(f'''<a class="folder-tile {shape}" href="{e["href"]}">
  {thumb_html}
  <span class="tile-label">{html.escape(e["label"])} <em>({e["count"]})</em></span>
</a>''')
    body = f'''<section class="hero">
  <h1 class="page-title">Bibliothèque de fonds d'écran</h1>
  <p class="page-desc">Collection 2560×1600. Galeries d'images et sélection musicale. Navigation hors-ligne complète.</p>
  <p><button type="button" class="music-cta" onclick="openMusicPlayer('lecteur.html')">♪ Musique — Ouvrir lecteur</button></p>
</section>
<section class="folder-grid hero-grid">{"".join(tiles)}</section>'''
    return page_shell("Accueil — Bibliothèque", body, rel_root, rel_player, css_class="page-root")

def gen_player_page(audio_list):
    rel_root = ''
    items_json = json.dumps([{'name':a['name'],'src':'musique/'+url_encode(a['name'])} for a in audio_list], ensure_ascii=False)
    body = f'''<section class="player-wrap">
<h1 class="page-title">Lecteur musique</h1>
<audio id="player" controls preload="metadata" style="width:100%"></audio>
<div class="player-controls">
  <button onclick="prevTrack()">⏮ Précédent</button>
  <button onclick="nextTrack()">Suivant ⏭</button>
  <label><input type="checkbox" id="loopChk" onchange="setLoop()"> Boucle</label>
  <label><input type="checkbox" id="shufChk" onchange="setShuffle()"> Aléatoire</label>
</div>
<ol id="playlist" class="playlist"></ol>
</section>
<script>
const TRACKS = {items_json};
let idx = 0, shuffle=false;
const player = document.getElementById('player');
const list = document.getElementById('playlist');
TRACKS.forEach((t,i)=>{{
  const li=document.createElement('li');
  li.textContent=t.name;
  li.onclick=()=>play(i);
  list.appendChild(li);
}});
function play(i){{
  idx=i;
  player.src=TRACKS[i].src;
  player.play();
  [...list.children].forEach((el,j)=>el.classList.toggle('active',j===i));
}}
function nextTrack(){{
  if(shuffle) idx=Math.floor(Math.random()*TRACKS.length);
  else idx=(idx+1)%TRACKS.length;
  play(idx);
}}
function prevTrack(){{
  idx=(idx-1+TRACKS.length)%TRACKS.length;
  play(idx);
}}
function setLoop(){{ player.loop=document.getElementById('loopChk').checked; }}
function setShuffle(){{ shuffle=document.getElementById('shufChk').checked; }}
player.addEventListener('ended', nextTrack);
if(TRACKS.length) play(0);
</script>'''
    return page_shell("Lecteur musique", body, '', 'lecteur.html', css_class="page-player")

# ===== Static assets =====

CSS = r"""
:root{
  --wood:#5D4037;
  --wood-dark:#3E2723;
  --green:#1B3A2A;
  --green-light:#2E5D44;
  --gold:#C9A227;
  --gold-light:#E6C04C;
  --cream:#F5EBDD;
  --cream-dark:#E8D9BF;
  --ink:#2C1810;
  --shadow:rgba(0,0,0,.35);
  --font-current: 'Palatino Linotype','Book Antiqua',serif;
}
[data-theme="dark"]{
  --wood:#2A1A12;
  --wood-dark:#1A0F08;
  --green:#0E2419;
  --green-light:#1B3A2A;
  --gold:#B8941E;
  --cream:#1E1812;
  --cream-dark:#2A2218;
  --ink:#E8D9BF;
  --shadow:rgba(0,0,0,.7);
}
*{box-sizing:border-box}
html,body{margin:0 !important;padding:0 !important;display:block !important;float:none !important;width:100% !important}
body{
  font-family:var(--font-current);
  background:var(--cream);
  color:var(--ink);
  min-height:100vh;
  background-image:
    radial-gradient(ellipse at top,rgba(201,162,39,.08),transparent 60%),
    repeating-linear-gradient(90deg,rgba(93,64,55,.04) 0 2px,transparent 2px 80px),
    linear-gradient(180deg,var(--cream),var(--cream-dark));
  background-attachment:fixed;
  transition:background .3s,color .3s;
}
[data-theme="dark"] body{
  background-image:
    radial-gradient(ellipse at top,rgba(184,148,30,.12),transparent 60%),
    repeating-linear-gradient(90deg,rgba(255,255,255,.02) 0 2px,transparent 2px 80px),
    linear-gradient(180deg,var(--cream),var(--cream-dark));
}

/* top-bar wrapper isolates from external injected content */
body > .top-bar-wrap{
  display:flex !important;
  flex-direction:column !important;
  width:100% !important;
  position:relative !important;
  z-index:200 !important;
  isolation:isolate !important;
  margin:0 !important;
  padding:0 !important;
  background:var(--wood-dark);
}
body > .top-bar-wrap::after{content:"";display:block;clear:both}
body > .top-bar-wrap > *{flex:0 0 auto;width:100% !important}
body > .top-bar-wrap > header.ext-menu-host{
  display:block !important;
  width:100% !important;
  margin:0 !important;
  padding:0 !important;
  background:transparent !important;
  border:0 !important;
}
body > .top-bar-wrap > header.ext-menu-host:empty{display:none !important}

/* social menu — force centered, override external CSS */
body > .top-bar-wrap > nav.social-menu,
body > nav.social-menu{
  display:flex !important;
  justify-content:center !important;
  align-items:center !important;
  width:100% !important;
  margin:0 !important;
  padding:.5rem 0 !important;
  background:linear-gradient(180deg,var(--wood-dark),var(--wood)) !important;
  border-bottom:3px solid var(--gold) !important;
  box-shadow:0 2px 8px var(--shadow) !important;
  position:relative !important;
  z-index:60 !important;
  float:none !important;
  clear:both !important;
}
body > nav.social-menu > ul{
  display:flex !important;
  flex-wrap:wrap !important;
  justify-content:center !important;
  align-items:center !important;
  gap:1rem !important;
  list-style:none !important;
  margin:0 !important;
  padding:0 !important;
  width:auto !important;
}
body > nav.social-menu li{display:inline-flex !important;margin:0 !important;padding:0 !important}
body > nav.social-menu a{
  color:var(--cream) !important;
  text-decoration:none !important;
  padding:.35rem .9rem !important;
  border:1px solid var(--gold) !important;
  border-radius:4px !important;
  font-weight:600 !important;
  letter-spacing:.05em !important;
  background:transparent !important;
  transition:.2s !important;
}
body > nav.social-menu a:hover{background:var(--gold) !important;color:var(--wood-dark) !important}

/* toolbar — force centered, full row, override externals */
body > .top-bar-wrap > .app-tb,
body .app-tb{
  display:flex !important;
  justify-content:center !important;
  align-items:center !important;
  width:100% !important;
  margin:0 !important;
  padding:.6rem 0 !important;
  background:linear-gradient(180deg,var(--green),var(--green-light)) !important;
  border-bottom:2px solid var(--gold) !important;
  position:sticky !important;
  top:0 !important;
  z-index:55 !important;
  float:none !important;
  clear:both !important;
  box-shadow:0 2px 10px var(--shadow) !important;
}
body .app-tb > .app-tb-inner{
  display:flex !important;
  justify-content:center !important;
  align-items:center !important;
  gap:.75rem !important;
  flex-wrap:wrap !important;
  width:auto !important;
  max-width:100% !important;
  margin:0 auto !important;
  padding:0 1rem !important;
}
.tb-btn{
  display:inline-flex;align-items:center;justify-content:center;
  background:linear-gradient(180deg,var(--gold-light),var(--gold));
  color:var(--wood-dark);
  border:1px solid var(--wood-dark);
  padding:.5rem 1.1rem;border-radius:6px;
  font-family:inherit;font-weight:700;font-size:.95rem;
  cursor:pointer;text-decoration:none;
  box-shadow:0 2px 4px var(--shadow),inset 0 1px 0 rgba(255,255,255,.4);
  transition:.15s;
  line-height:1.2;white-space:nowrap;
}
.tb-btn:hover{transform:translateY(-1px);box-shadow:0 4px 10px var(--shadow)}
.tb-btn:active{transform:translateY(1px)}
.app-tb-inner > .tb-btn{
  display:inline-flex !important;
  align-items:center !important;
  justify-content:center !important;
  background:linear-gradient(180deg,var(--gold-light),var(--gold)) !important;
  color:var(--wood-dark) !important;
  border:1px solid var(--wood-dark) !important;
  padding:.5rem 1.1rem !important;
  border-radius:6px !important;
  font-family:inherit !important;
  font-weight:700 !important;
  font-size:.95rem !important;
  cursor:pointer !important;
  text-decoration:none !important;
  box-shadow:0 2px 4px var(--shadow),inset 0 1px 0 rgba(255,255,255,.4) !important;
  transition:.15s !important;
  margin:0 !important;
  line-height:1.2 !important;
  white-space:nowrap !important;
}
.app-tb-inner > .tb-btn:hover{transform:translateY(-1px);box-shadow:0 4px 10px var(--shadow) !important}
.app-tb-inner > .tb-btn:active{transform:translateY(1px)}

/* content */
.content{max-width:1400px;margin:0 auto;padding:1.5rem 1rem}
.intro,.hero{
  background:linear-gradient(135deg,rgba(93,64,55,.08),rgba(201,162,39,.08));
  border:1px solid var(--wood);
  border-radius:10px;
  padding:1.2rem 1.5rem;margin-bottom:1.5rem;
  box-shadow:0 4px 12px var(--shadow);
}
.page-title{
  font-family:'Brush Script MT','Segoe Script',cursive;
  color:var(--green);
  font-size:2.6rem;margin:0 0 .3rem;
  text-shadow:1px 1px 0 var(--gold);
}
[data-theme="dark"] .page-title{color:var(--gold-light)}
.page-desc{margin:0;font-size:1.05rem;line-height:1.5}

/* hero */
.hero{text-align:center;padding:2rem}
.music-cta{
  display:inline-block;margin-top:1rem;
  padding:.8rem 2rem;font-size:1.2rem;font-weight:700;
  border:2px solid var(--wood-dark);border-radius:8px;
  background:linear-gradient(90deg,#c0392b,#e67e22,#f1c40f,#27ae60,#2980b9,#8e44ad);
  background-size:300% 100%;
  color:#fff;cursor:pointer;
  animation:rainbow 8s linear infinite;
  text-shadow:1px 1px 2px rgba(0,0,0,.6);
  box-shadow:0 4px 12px var(--shadow);
}
@keyframes rainbow{0%{background-position:0 0}100%{background-position:300% 0}}

/* folder tiles grid */
.folder-grid{
  display:grid;
  grid-template-columns:repeat(auto-fill,minmax(180px,1fr));
  gap:1.2rem;
}
.hero-grid{grid-template-columns:repeat(auto-fill,minmax(220px,1fr))}
.folder-tile{
  display:flex;flex-direction:column;align-items:center;justify-content:center;
  text-decoration:none;color:var(--ink);
  background:var(--cream-dark);
  border:2px solid var(--wood);
  box-shadow:0 4px 10px var(--shadow);
  overflow:hidden;
  transition:transform .25s,box-shadow .25s;
  aspect-ratio:1/1;
  position:relative;
}
.folder-tile:hover{transform:translateY(-4px) scale(1.02);box-shadow:0 8px 20px var(--shadow)}
.folder-tile img{width:100%;height:100%;object-fit:cover;display:block}
.tile-noimg{
  display:flex;align-items:center;justify-content:center;
  width:100%;height:100%;
  background:linear-gradient(135deg,var(--green),var(--wood));
  color:var(--cream);font-weight:700;text-align:center;padding:1rem;
}
.tile-label{
  position:absolute;left:0;right:0;bottom:0;
  background:linear-gradient(180deg,transparent,rgba(0,0,0,.75));
  color:#fff;padding:.6rem .5rem .5rem;font-weight:700;
  text-align:center;font-size:.95rem;
}
.tile-label em{font-style:normal;opacity:.8;font-size:.85em}
.shape-round{border-radius:50%}
.shape-square{border-radius:8px}
.shape-rect{aspect-ratio:16/10;border-radius:8px}
.shape-diamond{clip-path:polygon(50% 0,100% 50%,50% 100%,0 50%)}
.shape-trap{clip-path:polygon(10% 0,90% 0,100% 100%,0 100%)}

/* gallery */
.gallery{
  display:grid;
  grid-template-columns:repeat(auto-fill,minmax(220px,1fr));
  gap:1rem;
}
.layout-mosaic{grid-template-columns:repeat(auto-fill,minmax(200px,1fr));grid-auto-rows:200px}
.layout-mosaic .media-tile:nth-child(7n){grid-row:span 2;grid-column:span 2}
.layout-strip{grid-template-columns:repeat(auto-fill,minmax(280px,1fr))}
.layout-cards{grid-template-columns:repeat(auto-fill,minmax(260px,1fr))}
.media-tile{
  margin:0;background:var(--cream-dark);
  border:1px solid var(--wood);border-radius:6px;
  overflow:hidden;cursor:zoom-in;
  box-shadow:0 3px 8px var(--shadow);
  transition:transform .2s;
  display:flex;flex-direction:column;
}
.media-tile:hover{transform:scale(1.03)}
.media-tile img{width:100%;height:180px;object-fit:cover;display:block}
.layout-mosaic .media-tile img{height:100%}
.media-tile figcaption{
  padding:.4rem .6rem;
  background:linear-gradient(180deg,var(--cream-dark),var(--cream));
  font-size:.78rem;
  display:flex;flex-direction:column;gap:.15rem;
}
.m-name{font-weight:700;color:var(--green);word-break:break-all}
[data-theme="dark"] .m-name{color:var(--gold-light)}
.m-meta{color:var(--wood);opacity:.85}

/* pagination */
.pagination{
  display:flex;justify-content:center;align-items:center;gap:.4rem;
  flex-wrap:wrap;margin:1rem 0;
}
.pagination a{
  padding:.4rem .8rem;
  background:var(--cream-dark);
  border:1px solid var(--wood);
  color:var(--ink);text-decoration:none;border-radius:4px;
  font-weight:600;
}
.pagination a:hover{background:var(--gold);color:var(--wood-dark)}
.pagination .current{background:var(--green);color:var(--cream);border-color:var(--gold)}

/* lightbox */
.lightbox{
  position:fixed;inset:0;
  background:rgba(0,0,0,.92);
  display:none;align-items:center;justify-content:center;
  z-index:1000;
}
.lightbox.open{display:flex;animation:fade .2s}
@keyframes fade{from{opacity:0}to{opacity:1}}
.lightbox img{max-width:95vw;max-height:88vh;object-fit:contain;box-shadow:0 0 40px rgba(201,162,39,.4)}
.lb-close,.lb-prev,.lb-next{
  position:absolute;background:rgba(0,0,0,.6);color:#fff;border:1px solid var(--gold);
  font-size:1.6rem;width:48px;height:48px;border-radius:50%;cursor:pointer;
  display:flex;align-items:center;justify-content:center;
}
.lb-close{top:1rem;right:1rem}
.lb-prev{left:1rem;top:50%;transform:translateY(-50%)}
.lb-next{right:1rem;top:50%;transform:translateY(-50%)}
#lb-cap{position:absolute;bottom:1rem;left:0;right:0;text-align:center;color:var(--gold-light);font-weight:600}

/* audio/video lists */
.audio-list,.video-list{
  display:grid;
  grid-template-columns:repeat(auto-fill,minmax(320px,1fr));
  gap:1rem;
}
.audio-card,.video-card{
  background:var(--cream-dark);
  border:1px solid var(--wood);border-radius:8px;
  padding:.8rem;box-shadow:0 3px 8px var(--shadow);
}
.audio-card h3,.video-card h3{margin:0 0 .5rem;color:var(--green);font-size:1rem;word-break:break-all}
[data-theme="dark"] .audio-card h3,[data-theme="dark"] .video-card h3{color:var(--gold-light)}
.audio-card audio,.video-card video{width:100%}

/* cursors */
.cursor-list ul{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:.5rem}
.cursor-item{
  background:var(--cream-dark);border:1px solid var(--wood);
  padding:.6rem .8rem;border-radius:6px;
  display:flex;flex-direction:column;gap:.2rem;
}
.cursor-item .hint{font-size:.8rem;color:var(--wood);font-style:italic}
.howto{background:rgba(201,162,39,.08);border:1px solid var(--gold);border-radius:8px;padding:1rem 1.5rem;margin-bottom:1rem}
.howto h2{color:var(--green);margin-top:0}
[data-theme="dark"] .howto h2{color:var(--gold-light)}

/* player */
.player-wrap{max-width:600px;margin:0 auto}
.playlist{list-style:none;padding:0;max-height:60vh;overflow-y:auto;border:1px solid var(--wood);border-radius:6px;background:var(--cream-dark)}
.playlist li{padding:.5rem .8rem;border-bottom:1px solid rgba(93,64,55,.2);cursor:pointer}
.playlist li:hover{background:var(--gold);color:var(--wood-dark)}
.playlist li.active{background:var(--green);color:var(--cream);font-weight:700}
.player-controls{display:flex;gap:.5rem;flex-wrap:wrap;margin:1rem 0;align-items:center}
.player-controls button{padding:.4rem .9rem;border:1px solid var(--wood);background:var(--gold);color:var(--wood-dark);border-radius:4px;cursor:pointer;font-weight:700}

/* font swap classes */
.font-1{--font-current:'Brush Script MT','Segoe Script','Lucida Handwriting',cursive}
.font-2{--font-current:'Georgia','Cambria',serif}
.font-3{--font-current:'Segoe UI','Helvetica',sans-serif}
.font-4{--font-current:'Consolas','Courier New',monospace}
.font-5{--font-current:'Palatino Linotype','Book Antiqua',serif}
"""

JS = r"""
// keep external menu intact, only protect MY toolbar/social from injection
(function(){
  let obs;
  let running=false;
  function clean(){
    if(running) return;
    running=true;
    if(obs) obs.disconnect();
    const wrap = document.querySelector('.top-bar-wrap');
    if(wrap){
      const tb = wrap.querySelector('.app-tb');
      if(tb){
        [...tb.children].forEach(c=>{
          if(!c.classList.contains('app-tb-inner')) c.remove();
        });
      }
      const sm = wrap.querySelector('.social-menu');
      if(sm){
        [...sm.children].forEach(c=>{
          if(c.tagName!=='UL') c.remove();
        });
      }
    }
    if(obs) obs.observe(document.body,{childList:true,subtree:true});
    running=false;
  }
  clean();
  obs = new MutationObserver(()=>requestAnimationFrame(clean));
  obs.observe(document.body,{childList:true,subtree:true});
  setTimeout(()=>{if(obs)obs.disconnect();}, 8000);
})();

// theme persist
(function(){
  const t = localStorage.getItem('theme') || 'light';
  document.documentElement.setAttribute('data-theme', t);
  const f = localStorage.getItem('fontIdx') || '5';
  document.body.classList.add('font-'+f);
})();
function toggleTheme(){
  const cur = document.documentElement.getAttribute('data-theme')==='dark'?'light':'dark';
  document.documentElement.setAttribute('data-theme', cur);
  localStorage.setItem('theme', cur);
}
function cycleFont(){
  let cur = parseInt(localStorage.getItem('fontIdx')||'5',10);
  for(let i=1;i<=5;i++) document.body.classList.remove('font-'+i);
  cur = cur>=5?1:cur+1;
  document.body.classList.add('font-'+cur);
  localStorage.setItem('fontIdx', cur);
}
// music popup
let MUSIC_WIN = null;
function openMusicPlayer(href){
  try{
    if(MUSIC_WIN && !MUSIC_WIN.closed){ MUSIC_WIN.focus(); return; }
    MUSIC_WIN = window.open(href,'lecteurMusique','width=460,height=640,menubar=no,toolbar=no,location=no,status=no,resizable=yes,scrollbars=yes');
    if(!MUSIC_WIN){ location.href = href; }
  }catch(e){ location.href = href; }
}
// dims/duration callbacks
function setDims(img){
  const fig = img.closest('.media-tile');
  if(!fig) return;
  const el = fig.querySelector('.m-dim');
  if(el) el.textContent = img.naturalWidth+'×'+img.naturalHeight;
}
function setDur(au){
  const card = au.closest('.audio-card');
  if(!card) return;
  const el = card.querySelector('.m-dur');
  if(el){
    const d = au.duration;
    if(isFinite(d)){
      const m = Math.floor(d/60), s = Math.floor(d%60).toString().padStart(2,'0');
      el.textContent = m+':'+s;
    }
  }
}
function setVideoMeta(v){
  const card = v.closest('.video-card');
  if(!card) return;
  const dim = card.querySelector('.m-dim');
  if(dim) dim.textContent = v.videoWidth+'×'+v.videoHeight;
  const dur = card.querySelector('.m-dur');
  if(dur && isFinite(v.duration)){
    const m = Math.floor(v.duration/60), s = Math.floor(v.duration%60).toString().padStart(2,'0');
    dur.textContent = m+':'+s;
  }
}
// lightbox
let LB_LIST = [], LB_IDX = 0;
function buildLB(){
  LB_LIST = [...document.querySelectorAll('.media-tile')].map(t=>({
    src: t.dataset.src, name: t.dataset.name
  }));
  document.querySelectorAll('.media-tile').forEach((t,i)=>{
    t.addEventListener('click', e=>openLB(i));
  });
}
function openLB(i){
  const lb = document.getElementById('lightbox'); if(!lb) return;
  LB_IDX = i;
  const it = LB_LIST[i]; if(!it) return;
  document.getElementById('lb-img').src = it.src;
  document.getElementById('lb-cap').textContent = it.name;
  lb.classList.add('open');
}
function closeLightbox(e, force){
  const lb = document.getElementById('lightbox');
  if(!lb) return;
  if(force || e.target === lb || e.target.classList.contains('lb-close')){
    lb.classList.remove('open');
  }
}
function lbNav(d,e){
  e && e.stopPropagation();
  if(!LB_LIST.length) return;
  LB_IDX = (LB_IDX + d + LB_LIST.length) % LB_LIST.length;
  openLB(LB_IDX);
}
document.addEventListener('keydown', e=>{
  const lb = document.getElementById('lightbox');
  if(!lb || !lb.classList.contains('open')) return;
  if(e.key==='Escape') lb.classList.remove('open');
  else if(e.key==='ArrowLeft') lbNav(-1,e);
  else if(e.key==='ArrowRight') lbNav(1,e);
});
document.addEventListener('DOMContentLoaded', buildLB);
"""

README = """# Bibliothèque de fonds d'écran — 931 Wallpapers 2560×1600

Site statique hors-ligne généré automatiquement. Aucun framework, HTML/CSS/JS pur.

## Structure

```
/index.html              Accueil racine
/lecteur.html            Lecteur musique (fenêtre indépendante)
/assets/site.css         Charte visuelle locale
/assets/site.js          Thème, polices, lightbox, lecteur
/images/index.html       Index des sous-dossiers d'images
/images/01/index.html    Galerie page 1
/images/01/page-2.html   Galerie page 2 (pagination > 50 médias)
/images/...
/musique/index.html      Liste audio + lecteur
/README.md
```

## Ouvrir localement

Double-cliquer sur `index.html` à la racine. Aucune installation requise.
Compatible Chrome, Firefox, Edge récents. Fonctionne via `file://`.

## Fonctionnalités

- **Barre d'outils centrée** (toutes pages) : Musique · Police · Accueil · Mode clair/sombre
- **Mode clair/sombre** persisté via `localStorage`
- **5 polices** cyclables (calligraphique par défaut + 4 autres), persisté
- **Lightbox** plein écran avec navigation flèches + touche `Échap`
- **Lecteur musique** indépendant via `window.open` → persistance audio entre navigations
- **Pagination** automatique au-delà de ~50 médias par dossier
- **Grille adaptative** (CSS Grid auto-fill) avec mises en page variées
- **Méta-données** : nom, taille, dimensions (images/vidéos), durée (audio/vidéo)

## Ressources externes

Le site charge en supplément quelques feuilles de style et scripts depuis `filedn.eu`.
Toutes échouent silencieusement (`onerror="this.remove()"`) si Internet est inaccessible.
Le site reste pleinement opérationnel sans connexion.

## Curseurs

Si présents, les fichiers `.cur` / `.ani` ont leur propre page avec instructions
d'installation Windows complètes (Paramètres → Périphériques → Souris → Pointeurs).

## Régénération

```powershell
py generate.py
```

Le script `generate.py` scanne tous les sous-dossiers et reconstruit les pages.

## Charte visuelle

Brun bois, vert foncé, or, crème. Motifs subtils de fibre de bois et lueur dorée.
Chaque page possède une mise en page distincte (grille, mosaïque, bande, cartes).
"""

# ===== Main =====

def first_image(folder_path):
    for n in sorted(os.listdir(folder_path)):
        full = os.path.join(folder_path,n)
        if os.path.isfile(full) and os.path.splitext(n)[1].lower() in IMAGE_EXTS:
            return n
    return None

def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path,'w',encoding='utf-8',newline='\n') as f:
        f.write(content)
    print('write', os.path.relpath(path, ROOT))

def main():
    # assets
    write(os.path.join(ROOT,'assets','site.css'), CSS)
    write(os.path.join(ROOT,'assets','site.js'), JS)
    # readme
    write(os.path.join(ROOT,'README.md'), README)

    # walk top-level
    top_entries = []
    audio_top = []
    for name in sorted(os.listdir(ROOT)):
        full = os.path.join(ROOT,name)
        if not os.path.isdir(full): continue
        if name.startswith('.'): continue
        if name == 'assets': continue

        # check subfolders (one level)
        subs = sorted([d for d in os.listdir(full) if os.path.isdir(os.path.join(full,d))])
        files = scan_folder(full)

        if subs and not any(files[k] for k in ['images','audios','videos']):
            # level container e.g. images/00..10
            sf_meta = []
            for sd in subs:
                sd_full = os.path.join(full,sd)
                sd_files = scan_folder(sd_full)
                if not any(sd_files[k] for k in ['images','audios','videos','cursors','models']):
                    continue
                thumb = first_image(sd_full)
                count = sum(len(sd_files[k]) for k in ['images','audios','videos','cursors','models'])
                sf_meta.append({'name':sd,'thumb':thumb,'count':count,'files':sd_files,'path':sd_full})
                # generate child pages
                gen_for_folder(sd_full, sd, depth=2, layout_seed=hash(sd)&0xff, files=sd_files)
            # index for this container
            idx_html = gen_subfolder_index(full, name, depth=1, subfolders=sf_meta)
            write(os.path.join(full,'index.html'), idx_html)
            # add to root index
            first_sub = sf_meta[0] if sf_meta else None
            thumb_path = f"{name}/{url_encode(first_sub['name'])}/{url_encode(first_sub['thumb'])}" if first_sub and first_sub['thumb'] else None
            total = sum(s['count'] for s in sf_meta)
            top_entries.append({'label':name,'href':f"{url_encode(name)}/index.html",'thumb':thumb_path,'count':total})
        else:
            # leaf folder
            gen_for_folder(full, name, depth=1, layout_seed=hash(name)&0xff, files=files)
            thumb = first_image(full)
            count = sum(len(files[k]) for k in ['images','audios','videos','cursors','models'])
            top_entries.append({'label':name,'href':f"{url_encode(name)}/index.html",'thumb':f"{url_encode(name)}/{url_encode(thumb)}" if thumb else None,'count':count})
            if files['audios']:
                audio_top.extend(files['audios'])

    # player page uses musique folder if present
    musique = os.path.join(ROOT,'musique')
    if os.path.isdir(musique):
        ml = scan_folder(musique)['audios']
        write(os.path.join(ROOT,'lecteur.html'), gen_player_page(ml))
    else:
        write(os.path.join(ROOT,'lecteur.html'), gen_player_page([]))

    # root index
    write(os.path.join(ROOT,'index.html'), gen_root_index(top_entries))
    print('\nGénération terminée')
    print('Pages produites :')
    print(f"  /index.html (racine)")
    print(f"  /lecteur.html")
    print(f"  /README.md")
    print(f"  /assets/site.css")
    print(f"  /assets/site.js")
    for e in top_entries:
        print(f"  /{e['label']}/...")

def gen_for_folder(folder_path, label, depth, layout_seed, files):
    """Genere les pages pour un dossier feuille."""
    if files['cursors']:
        write(os.path.join(folder_path,'index.html'),
              gen_cursor_page(folder_path,label,depth,files['cursors']))
        return
    if files['images']:
        imgs = files['images']
        total_pages = max(1, math.ceil(len(imgs)/PER_PAGE))
        for p in range(total_pages):
            name = 'index.html' if p==0 else f'page-{p+1}.html'
            html_out = gen_image_page(folder_path,label,depth,p,total_pages,imgs,layout_seed+p)
            write(os.path.join(folder_path,name), html_out)
        return
    if files['audios']:
        write(os.path.join(folder_path,'index.html'),
              gen_audio_page(folder_path,label,depth,files['audios'],layout_seed))
        return
    if files['videos']:
        write(os.path.join(folder_path,'index.html'),
              gen_video_page(folder_path,label,depth,files['videos'],layout_seed))
        return

if __name__ == '__main__':
    main()
