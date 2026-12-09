"""Static site generator: content/articles/*.json -> public/"""
import html, shutil, urllib.parse
from datetime import datetime, timezone
from pathlib import Path

E = html.escape

CSS = """:root{
  color-scheme:light;
  --bg:#f3f5ef;--surface:#fbfcf8;--paper:#fffefa;--ink:#263b34;
  --muted:#718078;--line:#e1e8df;--accent:#547b68;--accent-deep:#365b4a;
  --accent-soft:#e7eee6;--sage:#dce8dc;--sand:#eee9df;--shadow:0 14px 40px rgba(43,66,54,.07);
  --serif:Georgia,'Times New Roman',serif;--sans:Inter,ui-sans-serif,system-ui,-apple-system,'Segoe UI',sans-serif
}
@media(prefers-color-scheme:dark){:root{color-scheme:dark;--bg:#18241f;--surface:#202f28;--paper:#24352d;--ink:#edf2eb;--muted:#b3c0b7;--line:#394a40;--accent:#a6c4ad;--accent-deep:#c3d9c7;--accent-soft:#2c4034;--sage:#344a3b;--sand:#393b31;--shadow:0 14px 40px rgba(0,0,0,.16)}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.72 var(--sans);letter-spacing:-.012em}
a{color:var(--accent-deep);text-underline-offset:3px}
a:hover{color:var(--accent)}
.wrap{width:min(1120px,100%);margin:0 auto;padding:0 24px}
.top{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--surface) 92%,transparent);backdrop-filter:blur(16px);border-bottom:1px solid var(--line)}
.nav{display:flex;justify-content:space-between;align-items:center;gap:20px;min-height:76px;padding-top:10px;padding-bottom:10px;font-family:var(--sans)}
.brand{display:inline-flex;align-items:center;gap:11px;font-weight:760;font-size:17px;text-decoration:none;color:var(--ink);letter-spacing:-.035em;white-space:nowrap}
.brand:before{content:"";width:13px;height:13px;border-radius:4px 10px 4px 10px;background:var(--accent);box-shadow:8px 0 0 var(--sage)}
.links{display:flex;align-items:center;gap:7px;flex-wrap:wrap}
.links a{margin:0;padding:9px 13px;border-radius:999px;text-decoration:none;color:var(--muted);font-size:13px;font-weight:650;transition:background .2s,color .2s}
.links a:hover,.links a:focus-visible{background:var(--accent-soft);color:var(--accent-deep)}
.hero{position:relative;isolation:isolate;overflow:hidden;margin:34px 0 28px;padding:clamp(30px,6vw,68px);border:1px solid var(--line);border-radius:30px;background:radial-gradient(ellipse at 90% 12%,color-mix(in srgb,var(--sage) 78%,transparent),transparent 38%),linear-gradient(135deg,var(--surface),var(--paper) 58%,var(--sand));box-shadow:var(--shadow)}
.hero:before{content:"";position:absolute;z-index:-1;width:240px;height:240px;right:-80px;bottom:-120px;border:1px solid color-mix(in srgb,var(--accent) 20%,transparent);border-radius:50%;box-shadow:0 0 0 24px color-mix(in srgb,var(--accent) 4%,transparent),0 0 0 52px color-mix(in srgb,var(--accent) 3%,transparent)}
.hero:after{content:"";display:block;width:54px;height:3px;margin-top:28px;border-radius:99px;background:var(--accent)}
.hero h1{max-width:760px;margin:0 0 16px;font:500 clamp(34px,5.4vw,58px)/1.08 var(--serif);letter-spacing:-.045em}
.hero p{max-width:650px;margin:0;color:var(--muted);font-size:16px}
.hero .search{position:relative;z-index:1}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:20px;padding:12px 0 54px}
.card{position:relative;min-width:0;padding:25px 25px 23px;border:1px solid var(--line);border-radius:22px;background:var(--paper);font-family:var(--sans);box-shadow:0 5px 20px rgba(43,66,54,.035);transition:transform .22s ease,border-color .22s ease,box-shadow .22s ease}
.card:hover{transform:translateY(-4px);border-color:color-mix(in srgb,var(--accent) 35%,var(--line));box-shadow:var(--shadow)}
.card h2,.card h3{margin:12px 0 10px;font:500 22px/1.28 var(--serif);letter-spacing:-.025em}
.card h2 a,.card h3 a{color:var(--ink);text-decoration:none}
.card h2 a:hover,.card h3 a:hover{color:var(--accent-deep)}
.card p{margin:0;color:var(--muted);font-size:14px;line-height:1.65}
.card .meta{margin-top:15px!important;padding-top:12px;border-top:1px solid var(--line);font-size:12px}
.tag{display:inline-flex;align-items:center;gap:7px;color:var(--accent-deep);font:750 11px/1.3 var(--sans);text-transform:uppercase;letter-spacing:.09em;text-decoration:none}
.tag:before{content:"";width:6px;height:6px;border-radius:50%;background:var(--accent)}
.meta{color:var(--muted);font:13px/1.5 var(--sans)}
.search{max-width:590px;margin:27px 0 0}
.search label{display:block;margin-bottom:9px;font:700 13px var(--sans);letter-spacing:.02em}
.search input{width:100%;min-height:54px;padding:14px 18px;border:1px solid var(--line);border-radius:15px;background:var(--surface);color:var(--ink);font:15px var(--sans);box-shadow:0 4px 14px rgba(43,66,54,.035)}
.search input::placeholder{color:var(--muted)}
.search input:focus{border-color:var(--accent);outline:3px solid color-mix(in srgb,var(--accent) 18%,transparent)}
.search-status{min-height:1.5em;margin:8px 0 0;font:12px var(--sans);color:var(--muted)}
.article{max-width:780px;margin:0 auto;padding:clamp(30px,6vw,62px) 24px 72px}
.article>h1{margin:12px 0 14px;font:500 clamp(32px,5vw,48px)/1.12 var(--serif);letter-spacing:-.04em}
.article>p.meta{padding-bottom:20px;border-bottom:1px solid var(--line)}
.article p,.article li{font-size:16px;line-height:1.85}
.article h2{margin:2.1em 0 .65em;color:var(--accent-deep);font:500 29px/1.2 var(--serif);letter-spacing:-.025em}
.article h3{margin:1.7em 0 .55em;font:600 20px/1.3 var(--sans)}
.article ul,.article ol{padding-left:1.35em}
.article li{padding-left:.25em;margin:.35em 0}
.article a{font-weight:600}
.article table{display:block;max-width:100%;overflow-x:auto;border-collapse:collapse;width:100%;font:14px var(--sans)}
.article th,.article td{padding:12px 14px;border:1px solid var(--line);text-align:left}
.article th{background:var(--accent-soft);color:var(--ink)}
.article blockquote{margin:1.6em 0;padding:17px 22px;border-left:3px solid var(--accent);border-radius:0 14px 14px 0;background:var(--accent-soft);color:var(--ink)}
.box{margin:30px 0;padding:22px 24px;border:1px solid var(--line);border-radius:18px;background:var(--accent-soft);font:14px/1.65 var(--sans)}
.box strong{font-size:15px}.box ul{margin:12px 0;padding-left:20px}
.calc{padding:22px;border:1px solid var(--line);border-radius:20px;background:var(--surface)}
.calc label{display:block;margin:15px 0 6px;font:650 13px var(--sans)}
.calc input,.calc select{width:100%;min-height:48px;padding:11px 13px;border:1px solid var(--line);border-radius:12px;background:var(--paper);color:var(--ink);font:15px var(--sans)}
.calc button{min-height:46px;margin-top:18px;padding:10px 20px;border:0;border-radius:999px;background:var(--accent-deep);color:white;font:700 14px var(--sans)}
.calc .row{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.result{margin-top:22px;padding:18px 20px;border:1px solid var(--line);border-radius:16px;background:var(--accent-soft);font:15px/1.65 var(--sans)}
.result b{font-size:23px;color:var(--accent-deep)}
.small{font:12px/1.6 var(--sans);color:var(--muted)}
.skip{position:absolute;left:-9999px;top:8px;padding:10px 14px;border-radius:10px;background:var(--paper);color:var(--ink);z-index:30}
.skip:focus{left:8px}
a:focus-visible,button:focus-visible,input:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
footer{margin-top:44px;padding:38px 0 30px;border-top:1px solid var(--line);background:var(--surface);font:13px/1.7 var(--sans);color:var(--muted)}
footer .wrap{display:flex;flex-wrap:wrap;align-items:center;gap:12px 22px}
footer a{color:var(--muted);text-decoration:none}footer a:hover{color:var(--accent-deep)}
footer p{flex-basis:100%;margin:8px 0 0;padding-top:16px;border-top:1px solid var(--line)}
.eyebrow{display:inline-block;margin-bottom:12px;color:var(--accent-deep);font:750 11px var(--sans);letter-spacing:.14em;text-transform:uppercase}
.hero-split{display:grid;grid-template-columns:1.1fr .9fr;align-items:center;gap:26px}
.hero-art{min-height:260px;display:grid;place-items:center;overflow:hidden;border:1px solid var(--line);border-radius:24px;background:linear-gradient(145deg,var(--sage),var(--sand))}
.hero-art svg{width:min(100%,420px);height:auto}
.section-head{display:flex;justify-content:space-between;align-items:end;gap:16px;margin:42px 0 14px}
.section-head h2{margin:0;font:500 clamp(25px,3vw,34px)/1.15 var(--serif);letter-spacing:-.03em}
.section-head p{max-width:420px;margin:0;color:var(--muted);font-size:13px}
.feature-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin:16px 0 48px}
.feature{min-height:190px;padding:22px;border:1px solid var(--line);border-radius:21px;background:var(--paper);box-shadow:0 5px 20px rgba(43,66,54,.035)}
.feature .num{display:block;margin-bottom:28px;color:var(--accent);font:500 28px var(--serif)}
.feature h3{margin:0 0 8px;font:500 21px/1.2 var(--serif)}
.feature p{margin:0 0 15px;color:var(--muted);font-size:13px;line-height:1.6}
.feature a{font-size:13px;font-weight:700;text-decoration:none}
.note-band{display:flex;justify-content:space-between;align-items:center;gap:20px;margin:34px 0 50px;padding:26px 30px;border:1px solid var(--line);border-radius:22px;background:linear-gradient(110deg,var(--accent-soft),var(--surface))}
.note-band h2{margin:0 0 5px;font:500 24px var(--serif)}
.note-band p{margin:0;color:var(--muted);font-size:13px}
.pill-link{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:10px 18px;border-radius:999px;background:var(--accent-deep);color:#fff;text-decoration:none;font:700 13px var(--sans);white-space:nowrap}
.pill-link:hover{color:#fff;filter:brightness(1.08)}
.hub-intro{max-width:700px;margin:0 auto 24px;text-align:center}
.hub-intro h1{margin:0 0 12px;font:500 clamp(34px,5vw,52px)/1.08 var(--serif);letter-spacing:-.04em}
.hub-intro p{margin:0;color:var(--muted)}
.checklist{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:22px 0 42px}
.check{padding:17px 18px;border:1px solid var(--line);border-radius:15px;background:var(--surface);font-size:14px}
.check strong{display:block;margin-bottom:4px;color:var(--accent-deep)}
.visual-page{background:#f7f4ec;color:#26382f;overflow:hidden}
.visual-page .wrap{width:min(1200px,100%)}
.visual-nav{display:flex;align-items:center;justify-content:space-between;gap:18px;padding:24px 0;border-bottom:1px solid rgba(51,75,58,.16);font-size:12px;letter-spacing:.08em;text-transform:uppercase}
.visual-nav a{text-decoration:none;color:#526c55}
.visual-brand{font:500 22px var(--serif);letter-spacing:.02em;text-transform:none}
.visual-hero{display:grid;grid-template-columns:1fr 1fr;align-items:center;gap:7vw;min-height:570px;padding:72px 0}
.visual-kicker{font-size:10px;letter-spacing:.2em;text-transform:uppercase;color:#71836d}
.visual-hero h1{margin:16px 0 20px;font:400 clamp(42px,6vw,76px)/.98 var(--serif);letter-spacing:-.045em;color:#26382f}
.visual-hero p{max-width:440px;color:#687568;font:15px/1.8 var(--sans)}
.visual-actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:28px}
.visual-btn{display:inline-flex;align-items:center;justify-content:center;padding:13px 21px;border-radius:999px;background:#4f6b50;color:white;text-decoration:none;font:600 11px var(--sans);letter-spacing:.04em}
.visual-btn.alt{background:transparent;color:#4f6b50;border:1px solid #9aa68f}
.visual-art{position:relative;min-height:430px;border-radius:48% 48% 22px 22px;background:linear-gradient(145deg,#d9dfca,#aab89c 48%,#e9e1d2);overflow:hidden}
.visual-art:before{content:"";position:absolute;inset:8% 14% 0;border-radius:48% 48% 10px 10px;background:linear-gradient(150deg,#f7f1e4 0 32%,#c6cdb5 33% 57%,#75866d 58%);box-shadow:0 25px 50px #56684c33}
.visual-art:after{content:"";position:absolute;width:58%;height:75%;left:20%;bottom:-9%;border-radius:48% 48% 0 0;background:radial-gradient(ellipse at 50% 28%,#f6ead2 0 8%,transparent 9%),linear-gradient(100deg,#9ba98d,#e4d8c1 45%,#77896f);opacity:.9}
.visual-art .sun{position:absolute;width:130px;height:130px;right:9%;top:10%;border-radius:50%;background:#f7e5b7;filter:blur(1px);opacity:.8}
.visual-art .leaf{position:absolute;z-index:2;width:110px;height:42px;border-radius:100% 0 100% 0;background:#647d5e;transform:rotate(-28deg);box-shadow:0 0 0 1px #e8edda55}
.visual-art .leaf.one{left:6%;top:25%}.visual-art .leaf.two{right:3%;bottom:28%;transform:rotate(145deg);background:#899a76}
.visual-caption{position:absolute;z-index:3;left:12%;bottom:9%;font:italic 16px var(--serif);color:#354b38}
.visual-section{padding:66px 0;border-top:1px solid #dce0d2}
.visual-section h2{font:400 clamp(30px,4vw,48px)/1.1 var(--serif);letter-spacing:-.03em;margin:0 0 18px}
.visual-section p{color:#687568;max-width:650px}
.visual-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin:30px 0}
.visual-card{min-height:250px;padding:25px;border:1px solid #dce0d2;border-radius:4px;background:#fbf9f2}
.visual-card .index{font:italic 22px var(--serif);color:#8b9a7c}
.visual-card h3{font:400 24px var(--serif);margin:30px 0 8px}
.visual-card p{font-size:13px;line-height:1.7}
.visual-photo{min-height:300px;position:relative;overflow:hidden;background:linear-gradient(145deg,#b4c1a2,#e9e1cf 48%,#8c9a79)}
.visual-photo.olive{background:radial-gradient(ellipse at 55% 55%,#71805d 0 15%,transparent 16%),linear-gradient(135deg,#d5d2b9,#66765c)}
.visual-photo.citrus{background:radial-gradient(circle at 55% 50%,#e7d66e 0 18%,#f7efcc 19% 22%,transparent 23%),linear-gradient(120deg,#e6dfcb,#a8b99b)}
.visual-photo.kitchen{background:linear-gradient(90deg,#d6c5a5 0 22%,transparent 22%),linear-gradient(0deg,#9b886b 0 18%,transparent 18%),linear-gradient(135deg,#f2ead9,#9cab91)}
.visual-photo:after{content:"";position:absolute;inset:12%;border:1px solid #fff9;border-radius:48% 48% 4px 4px}
.palette{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin:35px 0}
.swatch{height:180px;padding:14px;display:flex;align-items:end;border-radius:3px;font:11px var(--sans);color:#344236}
.swatch:nth-child(1){background:#c8d7bd}.swatch:nth-child(2){background:#f4f0e5}.swatch:nth-child(3){background:#75866d;color:white}.swatch:nth-child(4){background:#d9c9ad}.swatch:nth-child(5){background:#333d32;color:white}
.quote-panel{padding:58px 7%;background:#e6e9dc;text-align:center;margin:38px 0}
.quote-panel blockquote{max-width:760px;margin:0 auto;font:italic 32px/1.3 var(--serif);color:#3c513e}
.minimal-contact{display:grid;grid-template-columns:1fr 1fr;gap:40px;padding:70px 0}
.minimal-contact h1{font:400 clamp(42px,6vw,70px)/1 var(--serif)}
.visual-footer{padding:30px 0;border-top:1px solid #dce0d2;color:#73816f;font-size:11px;letter-spacing:.08em;text-transform:uppercase}
[hidden]{display:none!important}
@media(max-width:680px){
 .wrap{padding-left:17px;padding-right:17px}
 .nav{align-items:flex-start;flex-direction:column;gap:8px;padding-top:13px;padding-bottom:11px}
 .links{width:100%;flex-wrap:nowrap;overflow-x:auto;padding:0 0 3px;scrollbar-width:none}
 .links::-webkit-scrollbar{display:none}
 .links a{flex:0 0 auto;padding:8px 11px;font-size:12px}
 .hero{margin:18px 0 20px;padding:30px 23px;border-radius:23px}
 .hero h1{font-size:clamp(34px,10vw,46px)}
 .hero p{font-size:14px}
 .grid{grid-template-columns:1fr;gap:13px;padding-top:8px}
 .card{padding:21px;border-radius:18px}
 .card h2,.card h3{font-size:21px}
 .article{padding:32px 19px 55px}
 .article p,.article li{font-size:15px}
 .article h2{font-size:26px}
 .calc .row{grid-template-columns:1fr}
 footer .wrap{gap:10px 16px}
}


/* Premium interaction and responsive finish */
.home-discovery{grid-template-columns:repeat(3,minmax(0,1fr));grid-template-rows:repeat(2,minmax(270px,24vw));gap:12px}
.home-discovery .mosaic-card{min-height:270px;isolation:isolate;transition:transform .28s ease,filter .28s ease}
.home-discovery .mosaic-card:before{z-index:-1;pointer-events:none;background:linear-gradient(0deg,rgba(18,29,22,.82),rgba(18,29,22,.08) 82%)}
.home-discovery .mosaic-card:hover{transform:translateY(-3px);filter:saturate(1.06)}
.home-discovery .mosaic-card:focus-visible,.hero-button:focus-visible,.hero-text-link:focus-visible,.underlink:focus-visible,.visual-btn:focus-visible,.links a:focus-visible{outline:3px solid #a6b99b;outline-offset:4px}
.home-discovery .mosaic-food{background-image:url("https://images.unsplash.com/photo-1490645935967-10de6ba17061?auto=format&fit=crop&w=1100&q=85");background-position:center}
.home-discovery .mosaic-clean{background-image:url("https://images.unsplash.com/photo-1581578731548-c64695cc6952?auto=format&fit=crop&w=1100&q=85");background-position:center}
.home-discovery .mosaic-manage{background-image:url("https://images.unsplash.com/photo-1556911220-bff31c812dba?auto=format&fit=crop&w=1100&q=85");background-position:center}
.home-discovery .mosaic-interior{background-image:url("https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?auto=format&fit=crop&w=1100&q=85");background-position:center}
.home-discovery .mosaic-smart{background-image:url("https://images.unsplash.com/photo-1556912172-45b7abe8b7e1?auto=format&fit=crop&w=1100&q=85");background-position:center}
.home-discovery .mosaic-help{background-image:url("https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=1100&q=85");background-position:center}
.home-discovery .mosaic-card em{display:inline-flex;align-items:center;gap:8px;width:max-content;max-width:100%;padding-bottom:5px;border-bottom:1px solid rgba(255,255,255,.65)}
.editorial-grid .card{min-width:0}
.editorial-grid .card-image{display:block;position:relative}
.editorial-grid .card-image:focus-visible{outline:3px solid #6e8065;outline-offset:4px}
.editorial-grid .card-copy h3 a{display:inline;text-decoration-thickness:1px;text-underline-offset:5px}
.editorial-grid .card-copy h3 a:hover{text-decoration:underline}
.topic-feature-grid .feature{position:relative;display:flex;flex-direction:column;align-items:flex-start;transition:transform .22s ease,background .22s ease}
.topic-feature-grid .feature:hover{transform:translateY(-3px)}
.topic-feature-grid .feature a{display:inline-flex;align-items:center;gap:8px;margin-top:auto;padding:10px 0 5px;border-bottom:1px solid #8c9a83}
.topic-feature-grid .feature a:focus-visible{outline:3px solid #6e8065;outline-offset:4px}
.topic-photo img,.feature-story-image img{display:block}
.search-status:empty{display:none}
@media(max-width:900px){
 .home-discovery{grid-template-columns:repeat(2,minmax(0,1fr));grid-template-rows:repeat(3,260px)}
 .home-hero{min-height:540px}
 .topic-feature-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media(max-width:600px){
 .home-discovery{grid-template-columns:1fr 1fr;grid-template-rows:repeat(3,230px);gap:9px}
 .home-discovery .mosaic-card{min-height:230px;padding:18px}
 .home-discovery .mosaic-card strong{font-size:clamp(22px,6vw,30px)}
 .home-discovery .mosaic-card span{font-size:8px;letter-spacing:.12em}
 .home-discovery .mosaic-card em{font-size:9px;line-height:1.4}
 .editorial-grid{grid-template-columns:1fr;gap:34px}
 .editorial-grid .card-image{height:250px}
 .topic-feature-grid{grid-template-columns:1fr;gap:10px}
 .topic-feature-grid .feature{min-height:210px}
 .hero-actions{flex-wrap:wrap;gap:16px}
 .home-hero{min-height:610px}
 .intro-strip{padding-top:42px;padding-bottom:46px}
 .editorial-section{padding-top:52px}
}

/* Premium editorial redesign — photographic, restrained and responsive */
:root{--bg:#f5f3ec;--surface:#faf9f4;--paper:#fffdf8;--ink:#26372e;--muted:#747b70;--line:#e5e2d8;--accent:#6e8065;--accent-deep:#354b3a;--accent-soft:#e8ebdf;--sage:#dce2d2;--sand:#e9e0d1;--shadow:0 18px 50px rgba(38,55,46,.08);--serif:"Iowan Old Style",Baskerville,"Palatino Linotype",Georgia,serif}
body{background:#f5f3ec;color:#26372e;letter-spacing:0}
.top{background:rgba(250,249,244,.94);border-color:#e8e4d9}
.nav{min-height:84px}
.brand{font:500 22px var(--serif);letter-spacing:-.04em}
.brand:before{width:8px;height:8px;border-radius:50%;box-shadow:8px 0 0 #c3cdb6;background:#6e8065}
.links{gap:15px}
.links a{font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:#687365;font-weight:600;padding:10px 4px}
.links a:hover{background:transparent;color:#26372e}
.links .nav-contact{padding:11px 18px;border:1px solid #78866f;border-radius:999px;color:#354b3a}
.premium-home{max-width:1440px;padding-left:32px;padding-right:32px}
.home-hero{height:min(720px,74vw);min-height:560px;position:relative;overflow:hidden;margin:22px 0 0;background:#d9ded1;color:#fff}
.home-hero-photo{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 55%}
.home-hero-shade{position:absolute;inset:0;background:linear-gradient(90deg,rgba(24,34,27,.72) 0%,rgba(24,34,27,.48) 43%,rgba(24,34,27,.04) 100%),linear-gradient(0deg,rgba(22,31,25,.22),transparent 40%)}
.home-hero-copy{position:absolute;left:8%;top:50%;transform:translateY(-46%);max-width:590px}
.home-hero .eyebrow{color:#e5e9d9}
.hero-index{font:10px var(--sans)!important;letter-spacing:.2em;text-transform:uppercase;color:#e1e6d8!important;margin:0 0 22px!important}
.home-hero h1{font:400 clamp(48px,6.7vw,88px)/.99 var(--serif);letter-spacing:-.055em;margin:0 0 23px;max-width:650px}
.hero-lede{max-width:440px;font:15px/1.8 var(--sans);color:#f0f0e8}
.hero-actions{display:flex;align-items:center;gap:25px;margin-top:32px}
.hero-button{display:inline-flex;align-items:center;gap:20px;padding:15px 22px;background:#f5f3ec;color:#26372e;border-radius:2px;text-decoration:none;font:650 11px var(--sans);letter-spacing:.08em;text-transform:uppercase}
.hero-button:hover{color:#26372e;background:#fff}
.hero-button.dark{background:#354b3a;color:#fff}
.hero-text-link{font:11px var(--sans);letter-spacing:.08em;text-transform:uppercase;color:#fff;text-decoration:none;border-bottom:1px solid #ffffff88;padding-bottom:6px}
.hero-caption{position:absolute;right:34px;bottom:25px;font:10px var(--sans);letter-spacing:.16em;text-transform:uppercase;color:#fff}
.intro-strip{display:grid;grid-template-columns:.7fr 1.3fr;gap:30px;align-items:start;padding:76px 9% 82px;border-bottom:1px solid #e2ded2}
.intro-strip .eyebrow{margin:7px 0;color:#6e8065}
.intro-strip p{max-width:720px;margin:0;font:clamp(22px,2.8vw,34px)/1.35 var(--serif);letter-spacing:-.025em;color:#344438}
.editorial-section{padding:82px 2% 65px}
.editorial-heading{display:flex;justify-content:space-between;align-items:end;gap:30px;margin-bottom:30px}
.editorial-heading h2{font:400 clamp(36px,4.5vw,58px)/1.05 var(--serif);letter-spacing:-.045em;margin:0;max-width:620px}
.editorial-heading>p{max-width:270px;color:#73796f;font:13px/1.7 var(--sans);margin:0 0 5px}
.underlink{color:#354b3a;font:650 11px var(--sans);letter-spacing:.07em;text-transform:uppercase;text-decoration:none;border-bottom:1px solid #a8b09f;padding-bottom:7px;white-space:nowrap}
.category-mosaic{display:grid;grid-template-columns:1.15fr .85fr;grid-template-rows:260px 260px;gap:15px}
.mosaic-card{position:relative;overflow:hidden;display:flex;flex-direction:column;justify-content:end;padding:30px;color:#fff;text-decoration:none;background-size:cover;background-position:center}
.mosaic-card:before{content:"";position:absolute;inset:0;background:linear-gradient(0deg,rgba(22,31,24,.74),rgba(22,31,24,.03) 75%);transition:background .3s}
.mosaic-card:hover:before{background:linear-gradient(0deg,rgba(22,31,24,.82),rgba(22,31,24,.12))}
.mosaic-card>*{position:relative}
.mosaic-card span{font:10px var(--sans);letter-spacing:.18em;margin-bottom:14px}
.mosaic-card strong{font:400 clamp(28px,3vw,42px)/1.05 var(--serif);letter-spacing:-.035em}
.mosaic-card em{font:11px var(--sans);font-style:normal;margin-top:15px}
.mosaic-space{grid-row:span 2;background-image:url("https://images.unsplash.com/photo-1770989231010-c736f3aeffd2?auto=format&fit=crop&w=1400&q=85")}
.mosaic-appliance{background-image:url("https://images.unsplash.com/photo-1759239572496-4ec13e7643d6?auto=format&fit=crop&w=1200&q=85");background-position:center 54%}
.mosaic-care{background-image:url("https://images.unsplash.com/photo-1770989231010-c736f3aeffd2?auto=format&fit=crop&w=1200&q=85");background-position:left 40%}
.latest-section{padding-top:45px}
.editorial-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:24px}
.card{padding:0;border:0;border-radius:0;background:transparent;box-shadow:none;overflow:hidden}
.card-image{display:block;height:300px;overflow:hidden;background:#e4e4d8}
.card-image img{display:block;width:100%;height:100%;object-fit:cover;transition:transform .7s cubic-bezier(.2,.7,.2,1)}
.card:hover .card-image img{transform:scale(1.035)}
.card-copy{padding:20px 2px 10px}
.card .tag{display:inline-block;margin-bottom:12px;color:#77836c;background:transparent;padding:0;font-size:10px;letter-spacing:.13em;text-transform:uppercase}
.card h3{font:400 clamp(24px,2.7vw,34px)/1.13 var(--serif);letter-spacing:-.03em;margin:0 0 10px}
.card h3 a{color:#26372e;text-decoration:none}
.card-copy>p:not(.meta){font:13px/1.7 var(--sans);color:#70786e}
.card .meta{font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:#8b8f83}
.feature-story{display:grid;grid-template-columns:1.15fr .85fr;align-items:center;background:#e8e9df;margin:20px 0 80px}
.feature-story-image{height:460px;overflow:hidden}
.feature-story-image img{width:100%;height:100%;object-fit:cover}
.feature-story-copy{padding:clamp(28px,5vw,68px)}
.feature-story-copy h2{font:400 clamp(34px,4vw,52px)/1.04 var(--serif);letter-spacing:-.045em;margin:8px 0 18px}
.feature-story-copy p{font:14px/1.8 var(--sans);color:#70786e;margin-bottom:24px}
.closing-note{text-align:center;padding:70px 20px 95px;border-top:1px solid #e2ded2}
.closing-note h2{font:400 clamp(40px,5vw,62px)/1.05 var(--serif);letter-spacing:-.05em;margin:10px auto 15px}
.closing-note p{font:14px/1.7 var(--sans);color:#747b70;margin:0 auto 25px;max-width:500px}
.visual-page{background:#f5f3ec;color:#26372e}
.visual-page .wrap{max-width:1320px}
.visual-art{min-height:500px;border-radius:0;box-shadow:0 22px 55px rgba(32,43,33,.12)}
.visual-art img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.visual-art:before,.visual-art:after{display:none}
.visual-caption{left:25px;bottom:24px;color:#fff;background:#26372e99;padding:10px 13px;font-size:12px}
.visual-photo{border-radius:0;background-size:cover;background-position:center;min-height:360px}
.visual-photo.olive{background-image:url("https://images.unsplash.com/photo-1759239572496-4ec13e7643d6?auto=format&fit=crop&w=1400&q=85");background-position:center}
.visual-photo.citrus{background-image:url("https://images.unsplash.com/photo-1770989231010-c736f3aeffd2?auto=format&fit=crop&w=1400&q=85")}
.visual-photo.kitchen{background-image:url("https://images.unsplash.com/photo-1759239572496-4ec13e7643d6?auto=format&fit=crop&w=1400&q=85")}
.visual-card{border:0;border-top:1px solid #d9ded2;border-radius:0;background:transparent;padding:24px 4px;min-height:210px}
.visual-card h3{font-size:29px}
.visual-section{padding:75px 0;border-color:#e2ded2}
.visual-grid{gap:30px}
.palette{gap:5px}
.swatch{height:220px;border-radius:0}
.visual-footer{margin-top:50px}
@media(max-width:760px){
 .premium-home{padding-left:0;padding-right:0}
 .home-hero{height:680px;min-height:620px;margin:0}
 .home-hero-photo{object-position:58% center}
 .home-hero-shade{background:linear-gradient(0deg,rgba(24,34,27,.78),rgba(24,34,27,.2) 100%)}
 .home-hero-copy{left:23px;right:23px;top:auto;bottom:72px;transform:none}
 .home-hero h1{font-size:clamp(45px,13vw,64px)}
 .hero-lede{font-size:14px}
 .hero-caption{right:20px;bottom:18px;font-size:8px}
 .intro-strip{grid-template-columns:1fr;gap:12px;padding:48px 25px 54px}
 .editorial-section{padding:55px 20px 42px}
 .editorial-heading{display:block}
 .editorial-heading h2{font-size:39px}
 .editorial-heading>p{margin-top:12px}
 .category-mosaic{grid-template-columns:1fr 1fr;grid-template-rows:300px 210px}
 .mosaic-space{grid-column:span 2;grid-row:auto}
 .mosaic-card{padding:20px}
 .mosaic-card strong{font-size:30px}
 .editorial-grid{grid-template-columns:1fr;gap:28px}
 .card-image{height:260px}
 .card h3{font-size:29px}
 .feature-story{grid-template-columns:1fr;margin:0 20px 45px}
 .feature-story-image{height:270px}
 .feature-story-copy{padding:30px 24px}
 .closing-note{padding:52px 24px 65px}
 .visual-hero{grid-template-columns:1fr;gap:28px;min-height:0;padding:52px 0}
 .visual-hero h1{font-size:50px}
 .visual-art{min-height:360px}
 .visual-grid{grid-template-columns:1fr;gap:5px}
 .palette{grid-template-columns:repeat(2,1fr)}
 .swatch{height:140px}
 .minimal-contact{grid-template-columns:1fr;padding:48px 0}
}

/* Page-specific editorial art direction */
/* Six-category discovery layout */
.category-mosaic.home-discovery{grid-template-columns:repeat(3,minmax(0,1fr));grid-template-rows:300px 300px;gap:14px}
.home-discovery .mosaic-card{grid-row:auto;min-height:260px;padding:25px}
.home-discovery .mosaic-card strong{font-size:clamp(25px,2.6vw,36px)}
.home-discovery .mosaic-food{background-image:url("https://images.unsplash.com/photo-1490645935967-10de6ba17061?auto=format&fit=crop&w=1200&q=85")}
.home-discovery .mosaic-clean{background-image:url("https://images.unsplash.com/photo-1581578731548-c64695cc6952?auto=format&fit=crop&w=1200&q=85")}
.home-discovery .mosaic-manage{background-image:url("https://images.unsplash.com/photo-1556911220-bff31c812dba?auto=format&fit=crop&w=1200&q=85")}
.home-discovery .mosaic-interior{background-image:url("https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?auto=format&fit=crop&w=1200&q=85")}
.home-discovery .mosaic-smart{background-image:url("https://images.unsplash.com/photo-1556912172-45b7abe8b7e1?auto=format&fit=crop&w=1200&q=85")}
.home-discovery .mosaic-help{background-image:url("https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=1200&q=85")}
@media(max-width:760px){.category-mosaic.home-discovery{grid-template-columns:1fr;grid-template-rows:none}.home-discovery .mosaic-card{min-height:245px}}
.visual-wrap{max-width:1280px;padding-top:24px}.page-index{display:flex;justify-content:space-between;padding:12px 0 22px;border-bottom:1px solid #deded3;color:#7a8175;font:10px var(--sans);letter-spacing:.17em}
.visual-kicker{display:block;color:#75836b;font:600 10px/1.4 var(--sans);letter-spacing:.18em;text-transform:uppercase}.visual-page h1,.visual-page h2,.visual-page h3{color:#2c3b31}.visual-page h1{font:400 clamp(48px,7vw,88px)/.99 var(--serif);letter-spacing:-.055em}.visual-page h1 i,.visual-page h2 i{font-weight:400;color:#788a70}.visual-page p{color:#727a70}.visual-page .lead{font:clamp(19px,2.2vw,25px)/1.5 var(--serif);color:#4b5b4c;max-width:620px}.visual-page .visual-btn{display:inline-flex;align-items:center;justify-content:center;padding:14px 20px;background:#435a45;color:#fff;text-decoration:none;font:600 10px var(--sans);letter-spacing:.1em;text-transform:uppercase;border:1px solid #435a45}.visual-page .visual-btn:hover{background:#2e4133}.visual-page .text-link{font:600 10px var(--sans);letter-spacing:.1em;text-transform:uppercase;color:#465c48;text-decoration:none;border-bottom:1px solid #aeb8a7;padding-bottom:5px}.visual-page .visual-actions{display:flex;gap:25px;align-items:center;margin-top:30px}
.about-opening{display:grid;grid-template-columns:.9fr 1.1fr;gap:7%;align-items:center;padding:65px 0 95px}.about-copy h1{font-size:clamp(48px,6.4vw,82px);margin:20px 0 24px}.about-copy>p:not(.lead){max-width:500px;font:14px/1.9 var(--sans)}.about-image{height:610px;position:relative;background:#e5e4d9}.about-image img,.philosophy-image img,.journal-feature>img,.process-image img,.palette-image img,.collection-image img{width:100%;height:100%;object-fit:cover;display:block}.about-image span,.philosophy-image span{position:absolute;bottom:18px;left:18px;padding:10px 13px;background:#f5f3eced;color:#53614f;font:10px var(--sans);letter-spacing:.08em}
.manifesto{padding:90px 10%;background:#e7e9df;text-align:center}.manifesto p{font:clamp(30px,4.5vw,58px)/1.18 var(--serif);letter-spacing:-.04em;color:#344438;max-width:920px;margin:22px auto 0}.about-values{display:grid;grid-template-columns:.8fr 1.2fr;gap:10%;padding:100px 5%}.about-values-heading h2{font:400 clamp(38px,4.5vw,58px)/1.05 var(--serif);letter-spacing:-.04em;margin:20px 0}.value-list article{display:grid;grid-template-columns:50px 1fr;gap:20px;padding:24px 0;border-bottom:1px solid #d9ded3}.value-list article>b{font:12px var(--sans);color:#829078}.value-list h3{font:400 27px var(--serif);margin:0 0 8px}.value-list p{font:13px/1.8 var(--sans);margin:0;max-width:550px}.about-bottom{display:grid;grid-template-columns:1fr 1fr;gap:30px 10%;padding:65px 8%;background:#e5e7dc;align-items:center}.about-bottom h2{font:400 38px/1.1 var(--serif);margin:15px 0}.about-bottom p{font:14px/1.8 var(--sans)}.about-bottom .underlink{grid-column:2}
.philosophy-hero{display:grid;grid-template-columns:.8fr 1.2fr;gap:7%;align-items:center;padding:75px 0}.philosophy-hero h1{margin:22px 0}.philosophy-image{height:550px;position:relative}.philosophy-image span{bottom:20px}.philosophy-columns{display:grid;grid-template-columns:repeat(3,1fr);gap:35px;padding:60px 0 100px;border-top:1px solid #deded3}.philosophy-columns article{padding-top:18px;border-top:2px solid #a6b09c}.philosophy-columns article>span{font:10px var(--sans);letter-spacing:.13em;color:#829078}.philosophy-columns h2{font:400 34px/1.1 var(--serif);margin:22px 0 12px}.philosophy-columns p{font:13px/1.8 var(--sans)}.philosophy-quote{background:#e7e9df;padding:100px 12%;text-align:center}.philosophy-quote p{font:clamp(30px,4.5vw,58px)/1.15 var(--serif);color:#344438;margin:0}
.journal-heading{display:flex;justify-content:space-between;gap:40px;align-items:end;padding:70px 0 55px}.journal-heading h1{max-width:760px;margin:18px 0 0}.journal-heading>p{max-width:300px;font:14px/1.8 var(--sans)}.journal-feature{display:grid;grid-template-columns:1.25fr .75fr;min-height:440px;background:#e7e9df}.journal-feature>img{min-height:440px}.journal-feature>div{padding:clamp(28px,5vw,70px);align-self:center}.journal-feature h2{font:400 clamp(34px,4vw,48px)/1.05 var(--serif);margin:20px 0}.journal-feature p{font:13px/1.8 var(--sans)}.journal-index{padding:75px 5% 95px}.journal-index-head{display:flex;justify-content:space-between;padding-bottom:18px;border-bottom:1px solid #d9ded3;font:10px var(--sans);letter-spacing:.15em;color:#75836b}.journal-row{display:grid;grid-template-columns:60px 1fr 100px;gap:20px;align-items:center;padding:28px 0;border-bottom:1px solid #d9ded3}.journal-row>b{font:12px var(--sans);color:#84917b}.journal-row h3{font:400 30px var(--serif);margin:0 0 4px}.journal-row p{font:13px var(--sans);margin:0}.journal-row>a{font:10px var(--sans);text-transform:uppercase;letter-spacing:.1em;color:#465c48;text-decoration:none}
.process-hero{padding:70px 0 50px}.process-hero h1{max-width:950px;margin:20px 0}.process-image{height:440px;margin-top:45px;overflow:hidden}.process-steps{padding:20px 5% 100px}.process-steps article{display:grid;grid-template-columns:70px 1fr 180px;gap:20px;align-items:start;padding:30px 0;border-top:1px solid #d9ded3}.process-steps article>span{font:13px var(--sans);color:#829078}.process-steps h2{font:400 34px var(--serif);margin:0 0 10px}.process-steps p{max-width:650px;font:14px/1.8 var(--sans);margin:0}.process-steps em{font:10px var(--sans);text-transform:uppercase;letter-spacing:.12em;color:#829078;font-style:normal;padding-top:9px}
.palette-intro{display:grid;grid-template-columns:1fr .8fr;gap:8%;align-items:center;padding:65px 0}.palette-intro h1{margin:20px 0}.palette-image{height:420px}.palette-board{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;padding:25px 0 85px}.palette-chip{height:270px;display:flex;flex-direction:column;justify-content:end;padding:18px}.palette-chip span{font:11px var(--sans);letter-spacing:.15em}.palette-chip b{font:11px var(--sans);margin-top:8px}.palette-chip small{font:10px var(--sans);margin-top:4px}.palette-chip.sage{background:#c8d7bd;color:#334532}.palette-chip.ivory{background:#f4f0e5;color:#344438}.palette-chip.olive{background:#75866d;color:white}.palette-chip.linen{background:#d9c9ad;color:#463f31}.palette-chip.forest{background:#333d32;color:#f5f3ec}.palette-notes{display:grid;grid-template-columns:1fr 1fr;gap:10%;padding:60px 8%;background:#e7e9df;align-items:center}.palette-notes h2{font:400 38px/1.1 var(--serif);margin:15px 0}.palette-notes p{font:14px/1.9 var(--sans)}
.collection-hero{display:grid;grid-template-columns:.8fr 1.2fr;gap:7%;align-items:center;padding:75px 0}.collection-hero h1{margin:20px 0}.collection-image{height:520px}.collection-list{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;padding:25px 0 100px}.collection-list>a{padding:30px 25px 35px;background:#e7e9df;min-height:300px;text-decoration:none;display:flex;flex-direction:column;align-items:flex-start}.collection-list>a:nth-child(2){background:#e5e0d3}.collection-list>a:nth-child(3){background:#dce3d7}.collection-list span{font:10px var(--sans);letter-spacing:.15em;color:#75836b}.collection-list h2{font:400 34px/1.05 var(--serif);margin:30px 0 10px;color:#344438}.collection-list p{font:13px/1.8 var(--sans);margin:0 0 25px}.collection-list b{font:10px var(--sans);letter-spacing:.1em;text-transform:uppercase;color:#344438;margin-top:auto}
.contact-hero{display:grid;grid-template-columns:1fr .8fr;gap:10%;align-items:center;padding:110px 5% 130px}.contact-hero h1{margin:20px 0}.contact-panel{padding:42px;background:#e7e9df}.contact-panel h2{font:400 38px var(--serif);margin:20px 0}.contact-panel p{font:14px/1.8 var(--sans)}.contact-panel small{display:block;margin-top:28px;color:#7a8175;font:11px/1.7 var(--sans)}.contact-foot,.visual-footer{display:flex;justify-content:space-between;gap:20px;align-items:center;padding:25px 0;border-top:1px solid #deded3;color:#7a8175;font:10px var(--sans);letter-spacing:.08em}.visual-footer a,.contact-foot a{color:#52664e;text-decoration:none}
.topic-room{padding-bottom:70px}.topic-hero{display:grid;grid-template-columns:.8fr 1.2fr;gap:6%;align-items:center;padding:65px 0 75px}.topic-number{font:10px var(--sans);letter-spacing:.17em;color:#9a9e90;margin:26px 0 8px}.topic-copy h1{font:400 clamp(48px,6.3vw,78px)/.99 var(--serif);letter-spacing:-.05em;margin:0 0 22px}.topic-photo{height:530px;position:relative;overflow:hidden}.topic-photo img{width:100%;height:100%;object-fit:cover}.topic-photo span{position:absolute;bottom:18px;left:18px;background:#f5f3eced;padding:10px 14px;color:#53614f;font:10px var(--sans);letter-spacing:.08em}.topic-intro{display:grid;grid-template-columns:.7fr 1.3fr;gap:6%;padding:55px 8%;background:#e7e9df;align-items:start}.topic-intro p{font:clamp(23px,3vw,36px)/1.3 var(--serif);margin:0;color:#344438}.topic-explore{padding:75px 2%}.topic-heading{display:flex;justify-content:space-between;align-items:end;margin-bottom:30px}.topic-heading h2{font:400 46px var(--serif);margin:12px 0}.topic-feature-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.topic-feature-grid .feature{padding:28px;background:#e7e9df;min-height:260px;border:0;border-radius:0}.topic-feature-grid .feature:nth-child(2){background:#e5e0d3}.topic-feature-grid .feature:nth-child(3){background:#dce3d7}.topic-feature-grid .feature .num{font:10px var(--sans);color:#7b896f}.topic-feature-grid .feature h3{font:400 30px/1.1 var(--serif);margin:40px 0 12px}.topic-feature-grid .feature p{font:13px/1.7 var(--sans)}.topic-feature-grid .feature a{font:10px var(--sans);letter-spacing:.1em;text-transform:uppercase;color:#405540;text-decoration:none}.topic-tools{display:flex;justify-content:space-between;align-items:center;gap:35px;padding:55px 7%;background:#354b3a;color:#f6f3e9}.topic-tools h2{font:400 40px var(--serif);margin:10px 0;color:#f6f3e9}.topic-tools p{font:13px/1.8 var(--sans);color:#e1e5d9;max-width:620px}.topic-tools .visual-kicker{color:#c4d0b9}.topic-tools .visual-btn{background:#f6f3e9;color:#354b3a;border-color:#f6f3e9;white-space:nowrap}
@media(max-width:760px){.visual-wrap{padding-top:12px}.page-index{padding:8px 0 16px;font-size:8px}.about-opening,.philosophy-hero,.palette-intro,.collection-hero,.contact-hero,.topic-hero{grid-template-columns:1fr;gap:28px;padding:45px 0 55px}.about-copy h1,.philosophy-hero h1,.palette-intro h1,.collection-hero h1,.contact-hero h1{font-size:51px}.about-image{height:390px}.manifesto{padding:65px 25px}.about-values,.about-bottom,.palette-notes{grid-template-columns:1fr;gap:24px;padding:55px 22px}.about-bottom .underlink{grid-column:1}.philosophy-image,.collection-image{height:360px}.philosophy-columns,.collection-list{grid-template-columns:1fr;gap:12px;padding:45px 0}.philosophy-columns article{padding:20px 4px}.journal-heading{display:block;padding:45px 0 35px}.journal-heading h1{font-size:52px}.journal-heading>p{margin-top:18px}.journal-feature{grid-template-columns:1fr}.journal-feature>img{min-height:280px;height:280px}.journal-index{padding:50px 0}.journal-row{grid-template-columns:35px 1fr;gap:12px}.journal-row>a{grid-column:2}.process-hero{padding:45px 0 30px}.process-hero h1{font-size:52px}.process-image{height:280px}.process-steps{padding:10px 0 60px}.process-steps article{grid-template-columns:35px 1fr;gap:12px}.process-steps em{grid-column:2}.palette-board{grid-template-columns:repeat(2,1fr);padding:10px 0 50px}.palette-chip{height:160px}.palette-image{height:290px}.collection-list>a{min-height:240px}.contact-hero{padding:55px 0 65px}.contact-panel{padding:28px 22px}.contact-foot,.visual-footer{flex-wrap:wrap;font-size:9px}.topic-hero{padding:45px 0 50px}.topic-copy h1{font-size:54px}.topic-photo{height:330px}.topic-intro{grid-template-columns:1fr;gap:15px;padding:40px 23px}.topic-explore{padding:50px 0}.topic-heading{display:block}.topic-heading h2{font-size:38px}.topic-feature-grid{grid-template-columns:1fr;gap:10px}.topic-feature-grid .feature{min-height:210px}.topic-feature-grid .feature h3{margin-top:25px}.topic-tools{display:block;padding:38px 24px}.topic-tools .visual-btn{margin-top:18px}}


/* Keyboard access and graceful transparency fallbacks */
a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible,[tabindex]:focus-visible{outline:3px solid var(--accent);outline-offset:4px;border-radius:5px}
.calc select:focus-visible,.calc input:focus-visible,.search input:focus-visible{border-color:var(--accent);box-shadow:0 0 0 3px color-mix(in srgb,var(--accent) 18%,transparent)}
button,a,.mosaic-card{ -webkit-tap-highlight-color:transparent }
@supports not ((backdrop-filter:blur(2px)) or (-webkit-backdrop-filter:blur(2px))){
 .top{background:var(--surface)}
 .card,.topic-feature-grid .feature,.topic-tools,.contact-panel{background:var(--surface)}
}
@media(hover:none){.card:hover,.topic-feature-grid .feature:hover,.home-discovery .mosaic-card:hover{transform:none;filter:none}}
@media(max-width:680px){.links a{min-height:42px;display:inline-flex;align-items:center}}
/* Active navigation state and readable glass treatment */
.links a[aria-current="page"]{color:var(--accent-deep);background:var(--accent-soft);font-weight:750}
.topic-tools{background:#354b3a!important;color:#f6f3e9!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important}
.topic-tools h2{color:#f6f3e9}
.topic-tools p{color:#e1e5d9}
/* Premium glass surfaces and restrained motion */
.top{background:color-mix(in srgb,var(--surface) 78%,transparent);-webkit-backdrop-filter:blur(20px) saturate(145%);backdrop-filter:blur(20px) saturate(145%)}
.card,.topic-feature-grid .feature,.topic-tools,.contact-panel{background:color-mix(in srgb,var(--surface) 78%,transparent);-webkit-backdrop-filter:blur(14px) saturate(125%);backdrop-filter:blur(14px) saturate(125%);border:1px solid color-mix(in srgb,var(--line) 72%,transparent);box-shadow:0 18px 48px rgba(24,42,31,.075)}
.hero{background:radial-gradient(ellipse at 88% 10%,color-mix(in srgb,var(--sage) 68%,transparent),transparent 42%),linear-gradient(135deg,color-mix(in srgb,var(--surface) 82%,transparent),color-mix(in srgb,var(--paper) 74%,transparent) 58%,color-mix(in srgb,var(--sand) 76%,transparent));-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px)}
.card,.feature,.visual-btn,.topic-photo img,.about-image img,.philosophy-image img,.journal-feature img{transition:transform .45s cubic-bezier(.2,.7,.2,1),box-shadow .35s ease,background-color .3s ease}
.card:hover,.topic-feature-grid .feature:hover{transform:translateY(-5px);box-shadow:0 22px 55px rgba(24,42,31,.13)}
.topic-photo img:hover,.about-image img:hover,.philosophy-image img:hover,.journal-feature img:hover{transform:scale(1.025)}
.visual-btn:hover{transform:translateY(-2px)}
@keyframes pkl-rise-in{from{opacity:0;transform:translate3d(0,16px,0)}to{opacity:1;transform:translate3d(0,0,0)}}
@keyframes pkl-soft-drift{0%,100%{transform:translate3d(0,0,0)}50%{transform:translate3d(0,-9px,0)}}
.hero,.topic-hero,.about-opening,.philosophy-hero,.journal-heading,.process-hero,.palette-intro,.collection-hero{animation:pkl-rise-in .75s cubic-bezier(.2,.7,.2,1) both}
.hero:before{animation:pkl-soft-drift 9s ease-in-out infinite}
.grid .card,.topic-feature-grid .feature{animation:pkl-rise-in .65s ease both}
.grid .card:nth-child(2),.topic-feature-grid .feature:nth-child(2){animation-delay:.07s}
.grid .card:nth-child(3),.topic-feature-grid .feature:nth-child(3){animation-delay:.14s}
.grid .card:nth-child(4),.topic-feature-grid .feature:nth-child(4){animation-delay:.21s}
@media(max-width:700px){.top{-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px)}.card,.topic-feature-grid .feature,.topic-tools,.contact-panel{-webkit-backdrop-filter:none;backdrop-filter:none}}

@media(prefers-reduced-motion:reduce){*,*::before,*::after{scroll-behavior:auto!important;transition:none!important;animation:none!important}}

/* Independent homepage art direction: editorial, image-led, deliberately quiet */
.concept-home{width:min(1320px,100%);padding-bottom:20px}
.concept-home .top{background:#f8f6ef}
.concept-home .concept-hero{display:grid;grid-template-columns:.88fr 1.12fr;gap:5.5%;align-items:center;padding:64px 0 74px;min-height:620px}
.concept-kicker{display:block;color:#7c876f;font:650 10px/1.5 var(--sans);letter-spacing:.19em;text-transform:uppercase}
.concept-kicker i{font-style:normal;color:#a09f8e}
.concept-hero-copy h1{max-width:560px;margin:28px 0 22px;color:#28382e;font:400 clamp(54px,6.5vw,86px)/.99 var(--serif);letter-spacing:-.058em}
.concept-hero-copy h1 em,.concept-section-heading h2 em,.concept-latest h2 em,.concept-tools h2 em{color:#78886d;font-weight:400}
.concept-hero-copy>p{max-width:410px;color:#72796e;font:17px/1.8 var(--sans)}
.concept-hero-links{display:flex;align-items:center;gap:26px;margin-top:30px}
.concept-primary{display:inline-flex;gap:28px;align-items:center;padding:15px 19px;background:#3f5945;color:#fff;text-decoration:none;font:650 11px var(--sans);letter-spacing:.08em;text-transform:uppercase}
.concept-primary:hover{background:#293d30;color:#fff}
.concept-secondary{color:#4c614d;font:650 11px var(--sans);letter-spacing:.08em;text-transform:uppercase;text-decoration:none;border-bottom:1px solid #aab39f;padding:0 0 7px}
.concept-issue{display:flex;align-items:center;gap:13px;margin-top:72px;color:#879080;font:9px var(--sans);letter-spacing:.16em}
.concept-issue span:first-child{font:italic 24px var(--serif);color:#73836b}
.concept-hero-image{display:block;height:555px;position:relative;overflow:hidden;background:#d8d9cc}
.concept-hero-image img{width:100%;height:100%;display:block;object-fit:cover}
.concept-image-label{position:absolute;left:18px;right:18px;bottom:18px;display:flex;justify-content:space-between;gap:12px;padding:14px 16px;background:#f6f4eced;color:#53634e;font:9px var(--sans);letter-spacing:.12em}
.concept-image-label b{font-weight:600}
.concept-intro{display:grid;grid-template-columns:.65fr 1.35fr;gap:7%;align-items:start;padding:52px 8%;border-top:1px solid #dedfd4;border-bottom:1px solid #dedfd4}
.concept-intro>span{padding-top:9px;color:#7b876f;font:650 9px var(--sans);letter-spacing:.17em}
.concept-intro p{max-width:800px;margin:0;color:#36483a;font:clamp(25px,3.5vw,43px)/1.3 var(--serif);letter-spacing:-.025em}
.concept-intro p i{color:#7a896e;font-weight:400}
.concept-categories{padding:92px 0 78px}
.concept-section-heading,.concept-latest-head{display:flex;justify-content:space-between;align-items:end;gap:35px;margin-bottom:35px}
.concept-section-heading h2,.concept-latest h2{margin:15px 0 0;color:#2e4033;font:400 clamp(40px,5vw,62px)/1.02 var(--serif);letter-spacing:-.045em}
.concept-section-heading>p{max-width:280px;margin:0 0 7px;color:#7b8075;font:13px/1.8 var(--sans)}
.concept-category-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:28px 18px}
.concept-category{display:flex;flex-direction:column;align-items:flex-start;color:#2d3c31;text-decoration:none;min-width:0}
.concept-category img{display:block;width:100%;height:280px;object-fit:cover;margin-bottom:20px;transition:transform .55s cubic-bezier(.2,.7,.2,1),filter .4s}
.concept-category:hover img{transform:scale(1.018);filter:saturate(1.07)}
.concept-category>span{color:#879078;font:650 9px var(--sans);letter-spacing:.15em}
.concept-category h3{margin:13px 0 16px;color:#2e4033;font:400 clamp(25px,2.6vw,33px)/1.1 var(--serif);letter-spacing:-.025em}
.concept-category>b{margin-top:auto;color:#52694f;font:650 10px var(--sans);letter-spacing:.1em;text-transform:uppercase;border-bottom:1px solid #c5cbbd;padding-bottom:6px}
.concept-latest{padding:75px 0 50px;border-top:1px solid #dedfd4}
.concept-latest-head{align-items:end}
.concept-search{width:min(360px,100%)}
.concept-search label{display:block;margin-bottom:9px;color:#858b7d;font:650 9px var(--sans);letter-spacing:.15em}
.concept-search input{width:100%;min-height:48px;padding:12px 14px;border:1px solid #d9dbcf;border-radius:0;background:#fbfaf5;color:#354638;font:14px var(--sans)}
.concept-home .editorial-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
.concept-home .editorial-grid .card{padding:0;border:0;border-radius:0;background:transparent;box-shadow:none}
.concept-home .editorial-grid .card-image{height:225px;overflow:hidden}
.concept-home .editorial-grid .card-image img{width:100%;height:100%;object-fit:cover}
.concept-home .editorial-grid .card-copy{padding:17px 0}
.concept-home .editorial-grid .card h3{font:400 25px/1.2 var(--serif)}
.concept-home .editorial-grid .card p{font:13px/1.7 var(--sans)}
.concept-tools{display:grid;grid-template-columns:.8fr 1.2fr;align-items:center;gap:8%;margin:50px 0 80px;padding:55px 6%;background:#e8e9df}
.concept-tools h2{margin:16px 0;color:#304235;font:400 clamp(38px,4.5vw,55px)/1.04 var(--serif)}
.concept-tools p{max-width:410px;color:#70796d;font:13px/1.8 var(--sans)}
.concept-tools a{display:inline-block;margin-top:13px;color:#435c43;font:650 10px var(--sans);letter-spacing:.1em;text-transform:uppercase;text-decoration:none;border-bottom:1px solid #aeb8a5;padding-bottom:7px}
.concept-tools img{width:100%;height:330px;object-fit:cover}
.concept-signoff{padding:48px 0 62px;text-align:center;border-top:1px solid #dedfd4}
.concept-signoff>span{color:#84907b;font:9px var(--sans);letter-spacing:.18em}
.concept-signoff p{margin:16px 0;color:#334536;font:clamp(30px,4vw,48px) var(--serif)}
.concept-signoff p i{color:#7b896f;font-weight:400}
.concept-signoff>a{color:#52694f;font:650 10px var(--sans);letter-spacing:.12em;text-transform:uppercase;text-decoration:none}
@media(max-width:800px){
 .concept-home .concept-hero{grid-template-columns:1fr;gap:30px;padding:38px 0 48px;min-height:0}
 .concept-hero-copy h1{font-size:clamp(52px,11vw,72px);max-width:570px}
 .concept-hero-copy>p{font-size:15px}
 .concept-issue{margin-top:38px}
 .concept-hero-image{height:420px}
 .concept-intro{grid-template-columns:1fr;gap:14px;padding:38px 5%}
 .concept-categories{padding:62px 0 50px}
 .concept-category-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:24px 13px}
 .concept-category img{height:230px}
 .concept-section-heading,.concept-latest-head{display:block}
 .concept-section-heading>p{margin-top:15px}
 .concept-search{margin-top:25px}
 .concept-home .editorial-grid{grid-template-columns:1fr 1fr}
 .concept-tools{grid-template-columns:1fr;gap:25px;margin:35px 0 55px;padding:36px 25px}
 .concept-tools img{height:260px}
}
@media(max-width:480px){
 .concept-home{padding-left:17px;padding-right:17px}
 .concept-home .concept-hero{padding-top:30px}
 .concept-hero-copy h1{font-size:51px}
 .concept-hero-image{height:330px}
 .concept-issue{margin-top:32px}
 .concept-intro{padding:32px 5%}
 .concept-intro p{font-size:28px}
 .concept-category-grid{gap:22px 11px}
 .concept-category img{height:165px;margin-bottom:14px}
 .concept-category>span{font-size:8px;letter-spacing:.09em}
 .concept-category h3{font-size:22px;margin:10px 0 13px}
 .concept-category>b{font-size:8px}
 .concept-latest{padding-top:55px}
 .concept-home .editorial-grid{grid-template-columns:1fr}
 .concept-home .editorial-grid .card-image{height:230px}
 .concept-tools{padding:30px 21px}
 .concept-tools img{height:220px}
 .concept-signoff{padding:38px 10px 48px}
}

"""


def _slug(s):
    return "".join(c if c.isalnum() else "-" for c in s.lower()).strip("-")


class Site:
    def __init__(self, conf, out):
        self.c, self.out = conf, Path(out)
        u = urllib.parse.urlparse(conf["site_url"])
        self.origin = f"{u.scheme}://{u.netloc}"
        self.base = u.path.rstrip("/")

    def u(self, path=""):
        return f"{self.base}/{path}"

    def abs(self, path=""):
        return f"{self.origin}{self.base}/{path}"

    def write(self, path, text):
        p = self.out / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def shell(self, title, body, desc, path, ld=""):
        c, m = self.c, self.c["monetization"]
        ads = ""
        if m.get("adsense_client"):
            ads = ('<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client='
                   + E(m["adsense_client"]) + '" crossorigin="anonymous"></script>')
        ver = (f'<meta name="google-site-verification" content="{E(c["google_site_verification"])}">'
               if c.get("google_site_verification") else "")
        full_title = f"{title} | {c['site_name']}" if title != c["site_name"] else title
        nav_items = [
            ("food-cooking.html", "Food &amp; Cooking"),
            ("cleaning-care.html", "Cleaning"),
            ("home-management.html", "Home Management"),
            ("interiors-decor.html", "Interiors"),
            ("smart-kitchen.html", "Appliances"),
            ("everyday-help.html", "Everyday Help"),
            ("tools/", "Tools"),
        ]
        nav_links = ""
        for target, label in nav_items:
            current = ' aria-current="page"' if path == target else ""
            nav_links += f'<a href="{self.u(target)}"{current}>{label}</a>'
        return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(full_title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{E(self.abs(path))}"><link rel="stylesheet" href="{self.u('style.css')}">
<link rel="alternate" type="application/rss+xml" title="{E(c['site_name'])}" href="{self.u('feed.xml')}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:type" content="website">
{ver}{ld}{ads}</head><body>
<a class="skip" href="#main">Skip to content</a><header class="top"><div class="wrap nav"><a class="brand" href="{self.u()}">{E(c['site_name'])}</a>
<nav class="links" aria-label="Explore the site">{nav_links}</nav></div></header>
{body}
<footer><div class="wrap"><a href="{self.u('about.html')}">About</a><a href="{self.u('editorial-policy.html')}">Editorial policy</a><a href="{self.u('privacy.html')}">Privacy</a>
<a href="{self.u('disclosure.html')}">Disclosure</a><a href="{self.u('contact.html')}">Contact</a><a href="{self.u('feed.xml')}">RSS</a>
<p>&copy; {datetime.now().year} {E(c['site_name'])}. Guides are general information, not professional advice.</p></div></footer>
</body></html>"""

    def card(self, a):
        d = datetime.fromisoformat(a["date"]).strftime("%d %b %Y")
        category = a.get("category", "").lower()
        image_by_category = {
            "food & cooking": ("https://images.unsplash.com/photo-1490645935967-10de6ba17061?auto=format&fit=crop&w=1000&q=82", "Fresh ingredients and a prepared everyday meal"),
            "cleaning & care": ("https://images.unsplash.com/photo-1581578731548-c64695cc6952?auto=format&fit=crop&w=1000&q=82", "A clean and organised home interior"),
            "home management": ("https://images.unsplash.com/photo-1556911220-bff31c812dba?auto=format&fit=crop&w=1000&q=82", "An organised household kitchen and living space"),
            "interiors & decor": ("https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?auto=format&fit=crop&w=1000&q=82", "A thoughtfully decorated living room"),
            "smart kitchen": ("https://images.unsplash.com/photo-1556912172-45b7abe8b7e1?auto=format&fit=crop&w=1000&q=82", "A practical modern kitchen"),
            "everyday help": ("https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=1000&q=82", "A warm and welcoming home interior")
        }
        photo, alt = image_by_category.get(category, ("https://images.unsplash.com/photo-1770989231010-c736f3aeffd2?auto=format&fit=crop&w=1000&q=82", "A calm, naturally lit home interior"))
        return (f'<article class="card" data-search="{E((a["title"] + " " + a["category"] + " " + a["meta"]).lower())}"><a class="card-image" href="{self.u("articles/" + a["slug"] + ".html")}" aria-label="{E(a["title"])}"><img loading="lazy" src="{photo}" alt="{alt}"></a><div class="card-copy"><a class="tag" href="{self.u("category/" + _slug(a["category"]) + ".html")}">{E(a["category"])}</a>'
                f'<h3><a href="{self.u("articles/" + a["slug"] + ".html")}">{E(a["title"])}</a></h3>'
                f'<p>{E(a["meta"])}</p><p class="meta" style="margin-top:10px">{d}</p></div></article>')

    def retailers(self):
        """Active retailers as (name, builder(query)->url). A retailer is active only if it earns you money."""
        m, out = self.c["monetization"], []
        if m.get("amazon_tag"):
            dom, tag = m.get("amazon_domain", "amazon.in"), m["amazon_tag"]
            out.append(("Amazon", lambda q: f"https://www.{dom}/s?k={urllib.parse.quote_plus(q)}&tag={urllib.parse.quote(tag)}"))
        for r in m.get("retailers", []):
            if r.get("name") and r.get("search_url") and r.get("wrap"):
                def mk(r=r):
                    def f(q):
                        dest = r["search_url"].replace("{q}", urllib.parse.quote_plus(q))
                        return r["wrap"].replace("{url}", urllib.parse.quote(dest, safe="")).replace("{raw_url}", dest)
                    return f
                out.append((r["name"], mk()))
        return out

    def affiliate_box(self, a):
        rets = self.retailers()
        if not (rets and a.get("products")):
            return ""
        items = ""
        for pr in a["products"][:5]:
            links = " &middot; ".join(
                f'<a href="{E(fn(pr["query"]))}" rel="sponsored nofollow noopener" target="_blank">{E(n)}</a>' for n, fn in rets)
            items += f'<li>{E(pr["label"])}: {links}</li>'
        amazon_note = (" As an Amazon Associate I earn from qualifying purchases." if self.c["monetization"].get("amazon_tag") else "")
        return ('<div class="box"><strong>Compare current prices and reviews</strong>'
                f'<ul>{items}</ul><span class="small">Affiliate links: we may earn a commission '
                f'from qualifying purchases, at no extra cost to you.{amazon_note} See our '
                f'<a href="{self.u("disclosure.html")}">disclosure</a>.</span></div>')

    def tools_box(self):
        from pipeline import tools
        items = "".join(f'<li><a href="{self.u("tools/" + t["slug"] + ".html")}">{E(t["title"])}</a></li>' for t in tools.TOOLS)
        return f'<div class="box"><strong>Free calculators</strong><ul>{items}</ul></div>'

    def build(self, articles):
        c = self.c
        if self.out.exists():
            shutil.rmtree(self.out)
        self.out.mkdir(parents=True)
        arts = sorted(articles, key=lambda x: x["date"], reverse=True)
        self.write("style.css", CSS)
        self.write(".nojekyll", "")

        # home
        cats = sorted({a["category"] for a in arts})
        chips = " ".join(f'<a class="tag" style="margin-right:14px" href="{self.u("category/" + _slug(k) + ".html")}">{E(k)}</a>' for k in cats)
        grid = "".join(self.card(a) for a in arts) or '<p class="meta">New practical guides are being prepared. Explore the topic rooms below.</p>'
        search_script = """<script>(function(){var q=document.getElementById("guide-search"),cards=Array.from(document.querySelectorAll("#guide-grid .card")),s=document.getElementById("search-status");if(!q)return;q.addEventListener("input",function(){var term=q.value.trim().toLowerCase(),shown=0;cards.forEach(function(card){var match=!term||(card.getAttribute("data-search")||card.textContent.toLowerCase()).indexOf(term)!==-1;card.hidden=!match;if(match)shown++;});s.textContent=term?(shown+" guide"+(shown===1?"":"s")+" found"):"";});})();</script>"""
        hero_photo = "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=2000&q=88"
        body = (f'<main id="main" class="wrap concept-home">'
            '<section class="concept-hero"><div class="concept-hero-copy"><span class="concept-kicker">THE EVERYDAY HOME JOURNAL <i>— INDIA</i></span><h1>Make a little more room for <em>living well.</em></h1><p>Good food. A home that works. Thoughtful choices that make ordinary days easier.</p><div class="concept-hero-links"><a class="concept-primary" href="' + self.u("journal.html") + '">Explore the journal <b>↗</b></a><a class="concept-secondary" href="' + self.u("about.html") + '">Our approach</a></div><div class="concept-issue"><span>01</span><span>IDEAS FOR THE WAY WE LIVE NOW</span></div></div><a class="concept-hero-image" href="' + self.u("food-cooking.html") + '" aria-label="Explore food and home inspiration"><img src="' + hero_photo + '" alt="Sunlit contemporary home with warm natural materials"><span class="concept-image-label">A HOME, THOUGHTFULLY CONSIDERED <b>01 / 06</b></span></a></section>'
            '<section class="concept-intro"><span>NOT JUST A KITCHEN WEBSITE.</span><p>A practical, inspiring guide to the <i>whole rhythm of home</i> — from the first cup of tea to the small details that make a space yours.</p></section>'
            '<section class="concept-categories"><div class="concept-section-heading"><div><span class="concept-kicker">FIND YOUR STARTING POINT</span><h2>What would you like<br><em>to make better?</em></h2></div><p>Explore ideas by the part of everyday life you want to improve.</p></div>'
            '<div class="concept-category-grid">'
            '<a class="concept-category concept-food" href="' + self.u("food-cooking.html") + '"><img loading="lazy" src="https://images.unsplash.com/photo-1490645935967-10de6ba17061?auto=format&fit=crop&w=1000&q=85" alt="Fresh colourful food and ingredients"><span>01 / FOOD &amp; COOKING</span><h3>Bring something<br>good to the table.</h3><b>Explore recipes ↗</b></a>'
            '<a class="concept-category concept-clean" href="' + self.u("cleaning-care.html") + '"><img loading="lazy" src="https://images.unsplash.com/photo-1581578731548-c64695cc6952?auto=format&fit=crop&w=1000&q=85" alt="Bright clean home interior"><span>02 / CLEANING &amp; CARE</span><h3>A calmer way<br>to care for home.</h3><b>Explore care ↗</b></a>'
            '<a class="concept-category concept-manage" href="' + self.u("home-management.html") + '"><img loading="lazy" src="https://images.unsplash.com/photo-1556911220-bff31c812dba?auto=format&fit=crop&w=1000&q=85" alt="Organised kitchen and home"><span>03 / HOME MANAGEMENT</span><h3>Make everyday<br>life flow.</h3><b>Explore routines ↗</b></a>'
            '<a class="concept-category concept-interior" href="' + self.u("interiors-decor.html") + '"><img loading="lazy" src="https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?auto=format&fit=crop&w=1000&q=85" alt="Warm thoughtfully decorated living room"><span>04 / INTERIORS &amp; DECOR</span><h3>Create a space<br>that feels like you.</h3><b>Explore interiors ↗</b></a>'
            '<a class="concept-category concept-smart" href="' + self.u("smart-kitchen.html") + '"><img loading="lazy" src="https://images.unsplash.com/photo-1556912172-45b7abe8b7e1?auto=format&fit=crop&w=1000&q=85" alt="Modern practical kitchen"><span>05 / SMART KITCHEN</span><h3>Choose well.<br>Use with confidence.</h3><b>Explore appliances ↗</b></a>'
            '<a class="concept-category concept-help" href="' + self.u("everyday-help.html") + '"><img loading="lazy" src="https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=1000&q=85" alt="Comfortable welcoming home"><span>06 / EVERYDAY HELP</span><h3>Find answers<br>for the little things.</h3><b>Explore guides ↗</b></a></div></section>'
            '<section class="concept-latest"><div class="concept-latest-head"><div><span class="concept-kicker">THE LATEST FROM THE JOURNAL</span><h2>Useful ideas.<br><em>Clearly explained.</em></h2></div><div class="concept-search"><label for="guide-search">LOOKING FOR SOMETHING?</label><input id="guide-search" type="search" placeholder="Search recipes, cleaning, appliances..." autocomplete="off"><p class="search-status" id="search-status" aria-live="polite"></p></div></div><div class="grid editorial-grid" id="guide-grid">{grid}</div></section>'
            '<section class="concept-tools"><div><span class="concept-kicker">THOUGHTFUL, NOT COMPLICATED</span><h2>Make the numbers<br><em>work for you.</em></h2><p>Simple calculators and planners to help compare costs, plan a room, scale a recipe and organise the everyday.</p><a href="' + self.u("tools/") + '">Explore all practical tools ↗</a></div><img loading="lazy" src="https://images.unsplash.com/photo-1556911220-bff31c812dba?auto=format&fit=crop&w=1100&q=85" alt="A thoughtfully organised kitchen workspace"></section>'
            '<section class="concept-signoff"><span>THE PRACTICAL KITCHEN LAB</span><p>Less noise. <i>More considered living.</i></p><a href="' + self.u("about.html") + '">A little about us ↗</a></section></main>'
            + """ + search_script)
        self.write("index.html", self.shell(c["site_name"], body, c["tagline"], ""))

        # categories
        for k in cats:
            g = "".join(self.card(a) for a in arts if a["category"] == k)
            self.write(f"category/{_slug(k)}.html", self.shell(k,
                f'<main id="main" class="wrap"><section class="hero"><h1>{E(k)}</h1></section><div class="grid">{g}</div></main>',
                f"{k} guides from {c['site_name']}", f"category/{_slug(k)}.html"))

        # articles
        for i, a in enumerate(arts):
            related = [x for x in arts if x["slug"] != a["slug"]]
            related.sort(key=lambda x: (x["category"] != a["category"], x["date"]), reverse=False)
            rel = "".join(self.card(x) for x in related[:3])
            d = datetime.fromisoformat(a["date"])
            ld = ('<script type="application/ld+json">' + __import__("json").dumps({
                "@context": "https://schema.org", "@type": "Article", "headline": a["title"],
                "description": a["meta"], "datePublished": a["date"],
                "mainEntityOfPage": self.abs(f"articles/{a['slug']}.html"),
                "publisher": {"@type": "Organization", "name": c["site_name"]}}) + "</script>")
            body = (f'<main id="main" class="article"><a class="tag" href="{self.u("category/" + _slug(a["category"]) + ".html")}">{E(a["category"])}</a>'
                    f'<h1>{E(a["title"])}</h1><p class="meta">Published {d.strftime("%d %B %Y")} &middot; {a["words"]} words &middot; '
                    f'<a href="{self.u("about.html")}">How we write</a></p>{a["html"]}{self.affiliate_box(a)}{self.tools_box()}'
                    f'<p class="small">This guide is general information compiled with AI assistance and automated editorial checks. '
                    f'Verify specifications, safety guidance and prices with manufacturers before you buy or act.</p></main>'
                    f'<div class="wrap"><h2 style="font-family:system-ui;font-size:20px">More guides</h2><div class="grid">{rel}</div></div>')
            self.write(f"articles/{a['slug']}.html", self.shell(a["title"], body, a["meta"], f"articles/{a['slug']}.html", ld))

        # calculators (original, interactive value)
        from pipeline import tools
        hub = "".join(f'<article class="card"><h3><a href="{self.u("tools/" + t["slug"] + ".html")}">{E(t["title"])}</a></h3><p>{E(t["desc"])}</p></article>' for t in tools.TOOLS)
        self.write("tools/index.html", self.shell("Kitchen calculators",
            f'<main id="main" class="wrap"><section class="hero"><h1>Free kitchen calculators</h1><p>Enter your own prices and usage. Nothing is stored or sent anywhere.</p></section><div class="grid">{hub}</div></div>',
            "Free kitchen cost calculators", "tools/index.html"))
        for t in tools.TOOLS:
            self.write(f"tools/{t['slug']}.html", self.shell(t["title"], '<main class="article"><h1>' + E(t["title"]) + "</h1><p>" + E(t["desc"]) + "</p>" + t["html"] +
                '<p class="small">Results are estimates from the numbers you enter. Example values are placeholders, so replace them with your own bills, prices and appliance ratings.</p></main>',
                t["desc"], f"tools/{t['slug']}.html"))

        # trust pages (required by ad / affiliate programmes)
        mail = c.get("contact_email", "")
        contact = (f'<p>Email: <a href="mailto:{E(mail)}">{E(mail)}</a></p>' if mail
                   else "<p>For corrections or feedback, use the <a href=\"https://github.com/thetushardas/kitchen-lab/issues\">public feedback and issue page</a>.</p>")
        affiliate_active = bool(self.retailers())
        ads_active = bool(self.c["monetization"].get("adsense_client"))
        pages = {
            "about": ("About", f"<h1>About {E(c['site_name'])}</h1><p>{E(c['tagline'])}</p>"
                "<h2>How our guides are made</h2><p>Our guides may be drafted with AI assistance. Automated checks help review structure, length, duplication and common unsupported-claim patterns, but they cannot guarantee that every statement is correct. We do not conduct laboratory tests or claim hands-on testing unless a page explicitly documents it.</p>"
                "<h2>What to expect</h2><p>We aim to explain practical trade-offs and identify what readers should verify before buying or installing an appliance. Product specifications, availability, prices, warranty terms and safety requirements can change; confirm them with the manufacturer, seller or a qualified professional.</p>"
                "<h2>Corrections</h2><p>Report suspected errors through our <a href=\"https://github.com/thetushardas/kitchen-lab/issues\">public feedback and issue page</a>. Include the page URL and the claim you want us to review.</p>"),
            "privacy": ("Privacy Policy", "<h1>Privacy Policy</h1><p>This is a static information website and does not offer visitor accounts. The built-in calculators perform calculations in your browser using the values you enter; their code does not send those values to this site.</p>"
                "<h2>Hosting and technical data</h2><p>The hosting provider may process technical request data to deliver and secure the website. Review the hosting provider's privacy information for details about its handling and retention.</p>"
                "<h2>Advertising and affiliate links</h2><p>Advertising is " + ("enabled through a third-party advertising provider on pages where its code is served. That provider may use cookies or similar technologies under its own policies." if ads_active else "not currently configured by this site.") + " Affiliate links are " + ("configured; when you follow one, the retailer or affiliate network may use tracking technologies under its own privacy policy." if affiliate_active else "not currently active on this build.") + "</p>"
                "<h2>External websites</h2><p>When you follow a link to a retailer or another website, its privacy policy and terms apply. We do not control those sites.</p>"),
            "disclosure": ("Affiliate Disclosure", "<h1>Affiliate &amp; Advertising Disclosure</h1><p>" + ("Some links on this site are affiliate links. If you click and buy, we may earn a commission at no additional cost to you. Affiliate links are marked as sponsored and do not determine our editorial conclusions." if affiliate_active else "Affiliate links are not currently active in this build. If introduced, this page and relevant articles will identify them and explain how the site may earn a commission.") + (" As an Amazon Associate I earn from qualifying purchases." if self.c["monetization"].get("amazon_tag") else "") + (" Pages may also show third-party advertising." if ads_active else "") + "</p>"),
            "contact": ("Contact", f"<h1>Contact</h1>{contact}<p>For a correction, include the page URL and supporting details so it can be reviewed.</p>"),
            "editorial-policy": ("Editorial Policy", "<h1>Editorial Policy</h1><h2>Purpose</h2><p>We publish practical guidance for Indian households across food and cooking, cleaning and care, home management, interiors and decor, smart kitchen choices and everyday problem-solving.</p>"
                "<h2>Evidence and product claims</h2><p>We aim to distinguish manufacturer specifications, general guidance and estimates. We do not invent test results, prices, ratings or product experiences. Where a claim depends on a specific model or current rule, verify it with the responsible manufacturer or authority.</p>"
                "<h2>AI assistance and human responsibility</h2><p>AI tools may assist with drafting and editing. Automated checks are fallible and are not proof of factual accuracy. Drafts held for review are not public articles. Published information remains subject to correction.</p>"
                "<h2>Affiliate independence</h2><p>Affiliate availability does not determine which products or options a guide recommends. We aim to explain decision criteria before presenting retailer links.</p>"
                "<h2>Corrections</h2><p>Report suspected errors through our <a href=\"https://github.com/thetushardas/kitchen-lab/issues\">public issue page</a> with the page URL and supporting details.</p>"),
        }
        for slug, (t, b) in pages.items():
            self.write(f"{slug}.html", self.shell(t, f'<main id="main" class="article">{b}</main>', t, f"{slug}.html"))
        # topic rooms: original editorial hubs inspired by the visual direction, not copied layouts or assets
        hub_pages = {
            "kitchen-planning": ("Kitchen planning", "Plan a kitchen that feels calm, works hard and makes everyday tasks easier.",
                [("Start with the layout", "Map the sink, hob, refrigerator and main preparation surface before choosing cabinet finishes.", "Small-space layout checklist"),
                 ("Storage that earns its space", "Group daily-use items close to where they are used; reserve high shelves for occasional items.", "Storage planning"),
                 ("Surfaces and lighting", "Consider cleaning, heat, splash zones and task lighting alongside appearance.", "Material and lighting decisions")]),
            "appliance-guides": ("Appliance guides", "Compare appliances by the work they need to do, the space they occupy and the cost of owning them.",
                [("Air fryers", "Capacity, basket shape, power use, cleaning and batch planning.", "Air fryer buying decisions"),
                 ("Chimneys and ventilation", "Understand suction claims, filter types, duct routes, noise and maintenance.", "Kitchen chimney choices"),
                 ("Mixer grinders and cooktops", "Compare motor or power ratings with the actual tasks, vessels and electrical setup.", "Everyday appliance comparisons")]),
            "care-guides": ("Care and everyday use", "Practical routines for keeping kitchen equipment clean, safe and ready to use.",
                [("Cleaning routines", "Follow the maker’s instructions for removable parts, surfaces and cleaning products.", "Cleaning and upkeep"),
                 ("Safe everyday use", "Check clearances, electrical ratings, ventilation and the appliance manual before use.", "Safety checks"),
                 ("Longer appliance life", "Keep filters, seals, cords and removable parts in good condition; record service needs.", "Maintenance planning")]),
            "buying-guides": ("Buying guides", "A decision-first approach to buying kitchen equipment without getting lost in specifications.",
                [("Write the job first", "List the foods, batch size, frequency and counter space before comparing models.", "Needs checklist"),
                 ("Compare like with like", "Check exact model codes, included accessories, warranty and service coverage.", "Specification checklist"),
                 ("Calculate ownership cost", "Include electricity, consumables, maintenance and replacement parts.", "Cost calculator")]),
            "air-fryer-guide": ("Air fryer guide room", "A practical starting point for understanding air-fryer capacity, use and ownership.",
                [("Capacity and portions", "Do not treat litres and kilograms as interchangeable; verify the exact model specification.", "Capacity planner"),
                 ("Electricity estimates", "Use rated power and your own tariff for a transparent upper-bound estimate.", "Electricity calculator"),
                 ("Basket and batch planning", "Consider usable cooking area, food depth and how many batches suit your routine.", "Batch planning")]),
            "tools-guide": ("Kitchen tools and calculators", "Small, transparent calculators that use the values you enter in your browser.",
                [("Electricity cost", "Estimate energy use from rated watts, operating time and your tariff.", "Appliance electricity calculator"),
                 ("Ownership cost", "Add purchase, running and servicing costs over the years you expect to use an appliance.", "True cost calculator"),
                 ("Capacity planning", "Estimate batch counts from your own portion size and usable basket capacity.", "Air fryer capacity planner")]),
            "kitchen-glossary": ("Kitchen glossary", "Plain-language explanations of common kitchen and appliance terms.",
                [("Usable capacity", "The space or load the maker identifies for a particular model; it may differ from a headline volume.", "Capacity"),
                 ("Baffle filter", "A filter design used in some kitchen chimneys; cleaning requirements depend on the model.", "Filter types"),
                 ("Rated power", "The electrical input rating shown by the manufacturer; actual energy use depends on operating behaviour.", "Power and energy")]),
            "food-cooking": ("Food & cooking", "Everyday recipes, meal planning, ingredient know-how and practical cooking skills for Indian homes.",
                [("Everyday recipes", "Breakfast, lunch, dinner, snacks and flexible family-meal ideas.", "Browse recipe ideas"),
                 ("Meal planning & prep", "Plan weekly menus, prepare ingredients safely and make leftovers useful.", "Plan your meals"),
                 ("Food storage & kitchen skills", "Understand storage, freshness, substitutions, cooking methods and food-waste reduction.", "Learn food basics")]),
            "cleaning-care": ("Cleaning & care", "Practical routines for keeping kitchens, bathrooms, laundry and the rest of the home fresh.",
                [("Kitchen cleaning", "Care for counters, sinks, hobs, chimneys, appliances and everyday cooking mess.", "Kitchen cleaning routines"),
                 ("Bathroom, floors & surfaces", "Choose suitable methods for tiles, glass, fixtures and household surfaces.", "Room-by-room cleaning"),
                 ("Laundry & stain care", "Sort fabrics, understand care labels and approach common stains carefully.", "Laundry basics")]),
            "home-management": ("Home management", "Make household routines, shopping, budgets, maintenance and shared responsibilities easier to manage.",
                [("Daily & weekly routines", "Create realistic cleaning, cooking, laundry and reset routines.", "Build a home routine"),
                 ("Shopping, pantry & budgets", "Organise grocery lists, pantry inventory and recurring household spending.", "Manage household essentials"),
                 ("Maintenance & organisation", "Track repairs, seasonal tasks, decluttering and practical storage systems.", "Organise your home")]),
            "interiors-decor": ("Interiors & room decoration", "Room-by-room ideas for colour, furniture, lighting, curtains, storage and affordable refreshes.",
                [("Living room & bedroom", "Plan furniture placement, textiles, lighting and comfortable everyday layouts.", "Explore room ideas"),
                 ("Colour, curtains & lighting", "Build coordinated palettes and choose finishes, window treatments and layered lighting.", "Explore colour & decor"),
                 ("Small spaces & budget makeovers", "Use scale, storage and multipurpose furniture to improve compact rooms.", "Plan a room refresh")]),
            "smart-kitchen": ("Smart kitchen & appliances", "Make informed choices about kitchen layouts, appliances, cookware, energy use and ownership.",
                [("Appliance buying guides", "Compare exact specifications, capacity, service, warranty and intended use.", "Compare appliance options"),
                 ("Kitchen planning & equipment", "Bring together layout, ventilation, work zones, storage and cooking tools.", "Plan a practical kitchen"),
                 ("Calculators & ownership", "Estimate electricity, batch capacity and long-term costs using your own figures.", "Open kitchen calculators")]),
            "everyday-help": ("Everyday help", "Helpful answers, checklists and simple how-to guides for the small jobs and occasions of home life.",
                [("Hosting & celebrations", "Plan gatherings, preparation timelines, serving and tidy-up routines.", "Prepare for a gathering"),
                 ("Seasonal home checklists", "Track weather-related home care, festive preparation and recurring tasks.", "Browse practical checklists"),
                 ("Quick fixes & how-to guides", "Find clear steps for common household questions and simple projects.", "Find a practical answer")])
        }
        hub_sitemap = []
        for slug, (heading, intro, cards) in hub_pages.items():
            card_html = "".join(f'<article class="feature"><span class="num">0{i+1:02d}</span><h3>{E(title)}</h3><p>{E(desc)}</p><a href="{self.u("tools/" + ("air-fryer-electricity-cost" if "Electricity" in link else "air-fryer-capacity-planner" if "capacity" in link.lower() else "true-cost-of-ownership") + ".html") if "calculator" in link.lower() or "planner" in link.lower() else self.u("tools/") }">{E(link)} →</a></article>' for i, (title, desc, link) in enumerate(cards))
            hub_images = {
                "kitchen-planning": "https://images.unsplash.com/photo-1770989231010-c736f3aeffd2?auto=format&fit=crop&w=1700&q=88",
                "appliance-guides": "https://images.unsplash.com/photo-1759239572496-4ec13e7643d6?auto=format&fit=crop&w=1700&q=88",
                "care-guides": "https://images.unsplash.com/photo-1770989231010-c736f3aeffd2?auto=format&fit=crop&w=1700&q=88",
                "buying-guides": "https://images.unsplash.com/photo-1759239572496-4ec13e7643d6?auto=format&fit=crop&w=1700&q=88",
                "air-fryer-guide": "https://images.unsplash.com/photo-1759239572496-4ec13e7643d6?auto=format&fit=crop&w=1700&q=88",
                "tools-guide": "https://images.unsplash.com/photo-1770989231010-c736f3aeffd2?auto=format&fit=crop&w=1700&q=88",
                "kitchen-glossary": "https://images.unsplash.com/photo-1770989231010-c736f3aeffd2?auto=format&fit=crop&w=1700&q=88",
                "food-cooking": "https://images.unsplash.com/photo-1490645935967-10de6ba17061?auto=format&fit=crop&w=1700&q=88",
                "cleaning-care": "https://images.unsplash.com/photo-1581578731548-c64695cc6952?auto=format&fit=crop&w=1700&q=88",
                "home-management": "https://images.unsplash.com/photo-1556911220-bff31c812dba?auto=format&fit=crop&w=1700&q=88",
                "interiors-decor": "https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?auto=format&fit=crop&w=1700&q=88",
                "smart-kitchen": "https://images.unsplash.com/photo-1556912172-45b7abe8b7e1?auto=format&fit=crop&w=1700&q=88",
                "everyday-help": "https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=1700&q=88"
            }
            page_body = (f'<main id="main" class="wrap topic-room"><section class="topic-hero"><div class="topic-copy"><span class="visual-kicker">PRACTICAL KITCHEN LAB / TOPIC ROOM</span><p class="topic-number">COLLECTION — {list(hub_pages).index(slug)+1:02d}</p><h1>{E(heading)}</h1><p class="lead">{E(intro)}</p><a class="visual-btn" href="#explore">Explore this room ↓</a></div><div class="topic-photo"><img src="{hub_images[slug]}" alt="Natural materials and a thoughtfully arranged kitchen space"><span>Ideas for everyday living</span></div></section><section class="topic-intro"><span class="visual-kicker">A BETTER PLACE TO BEGIN</span><p>Start with the question you are trying to solve. Work through the details at your own pace, then use the practical tools to make the numbers clearer.</p></section><section class="topic-explore" id="explore"><div class="topic-heading"><span class="visual-kicker">IN THIS ROOM</span><h2>Explore the essentials.</h2></div><div class="topic-feature-grid">{card_html}</div></section>'
                         '<section class="topic-tools"><div><span class="visual-kicker">THE PRACTICAL SIDE</span><h2>Bring your own numbers.</h2><p>Use simple browser-based calculators to estimate costs and compare your own assumptions. Results are estimates, not product test results.</p></div><a class="visual-btn" href="' + self.u("tools/") + '">Explore kitchen tools ↗</a></section></main>')
            self.write(slug + ".html", self.shell(heading, page_body, intro, slug + ".html"))
            hub_sitemap.append(self.abs(slug + ".html"))

        # Distinctive editorial pages: every page gets its own composition, not a repeated template.
        def visual_page(title, inner, path, section="STUDIO NOTE"):
            footer = f'<footer class="visual-footer"><span>Practical Kitchen Lab</span><span>Thoughtful choices for everyday kitchens</span><a href="{self.u("contact.html")}">Contact ↗</a></footer>'
            body = f'<main id="main" class="visual-page"><div class="wrap visual-wrap"><div class="page-index"><span>{E(section)}</span><span>PKL — 2026</span></div>{inner}{footer}</div></main>'
            self.write(path, self.shell(title, body, title + " — Practical Kitchen Lab", path))

        visual_page("About the Lab",
            '<section class="about-opening"><div class="about-copy"><span class="visual-kicker">A practical point of view · India</span><h1>Make room for a more thoughtful home — one that is <i>understood.</i></h1><p class="lead">The way we cook shapes the spaces we make, the tools we choose and the routines we keep.</p><p>Practical Kitchen Lab is an independent guide to food, home care, household organisation and the spaces we live in. We bring together clear explanations, practical routines, transparent estimates and design-led inspiration for real Indian homes.</p><div class="visual-actions"><a class="visual-btn" href="' + self.u("kitchen-planning.html") + '">Explore the spaces ↗</a><a class="text-link" href="' + self.u("editorial-policy.html") + '">How we work</a></div></div><div class="about-image"><img src="https://images.unsplash.com/photo-1770989231010-c736f3aeffd2?auto=format&amp;fit=crop&amp;w=1500&amp;q=88" alt="Sunlit kitchen with natural textures and calm green details"><span>01 / A home shaped around everyday rituals</span></div></section>'
            '<section class="manifesto"><span class="visual-kicker">Our point of view</span><p>We believe useful information should feel as considered as a well-made space: <i>clear, calm, honest and made to last.</i></p></section>'
            '<section class="about-values"><div class="about-values-heading"><span class="visual-kicker">What matters here</span><h2>Less noise.<br><i>More understanding.</i></h2></div><div class="value-list"><article><b>01</b><div><h3>Useful before beautiful</h3><p>Design matters, but it should make daily work easier. We look at flow, reach, cleaning and the way a household actually cooks.</p></div></article><article><b>02</b><div><h3>Evidence before enthusiasm</h3><p>We distinguish manufacturer specifications, estimates and general guidance. We do not invent laboratory tests or personal product experiences.</p></div></article><article><b>03</b><div><h3>Made for Indian homes</h3><p>Our lens is everyday Indian cooking: space, ventilation, electricity, cleaning, budget and long-term ownership.</p></div></article></div></section>'
            '<section class="about-bottom"><div><span class="visual-kicker">A note on trust</span><h2>Honest about what we know — and what we do not.</h2></div><p>Some guides use AI assistance and automated checks. Those tools are fallible. We invite corrections, verify model-specific details and make our editorial limits clear.</p><a class="underlink" href="' + self.u("editorial-policy.html") + '">Read our editorial policy ↗</a></section>', "about.html", "ABOUT THE LAB")

        visual_page("The Philosophy",
            '<section class="philosophy-hero"><div><span class="visual-kicker">The philosophy · 02</span><h1>Less noise. More meaning. Make space for what <i>matters.</i></h1><p class="lead">A kitchen is a working landscape. It should support the rhythm of your day, not ask you to work around it.</p></div><div class="philosophy-image"><img src="https://images.unsplash.com/photo-1759239572496-4ec13e7643d6?auto=format&amp;fit=crop&amp;w=1500&amp;q=88" alt="Warm, quiet kitchen interior with natural materials"><span>Function, warmth and room to breathe</span></div></section>'
            '<section class="philosophy-columns"><article><span>01 / FUNCTION</span><h2>Let the room work.</h2><p>Plan rooms, routines, storage and everyday tasks around the way your household actually lives.</p></article><article><span>02 / MATERIAL</span><h2>Choose with care.</h2><p>Consider heat, moisture, cleaning, repair and ageing before choosing a finish because it looks beautiful.</p></article><article><span>03 / RITUAL</span><h2>Keep the everyday simple.</h2><p>Put the things you use most within easy reach. Give occasional items a quieter place.</p></article></section>'
            '<section class="philosophy-quote"><p>“The best detail is the one that makes an ordinary day feel a little easier.”</p></section>', "philosophy.html", "OUR PHILOSOPHY")

        visual_page("Kitchen Stories",
            '<section class="journal-heading"><div><span class="visual-kicker">The journal · Field notes</span><h1>Notes for a more <i>thoughtful kitchen.</i></h1></div><p>Ideas, practical knowledge and small observations on the spaces and tools that shape everyday cooking.</p></section>'
            '<section class="journal-feature"><img src="https://images.unsplash.com/photo-1770989231010-c736f3aeffd2?auto=format&amp;fit=crop&amp;w=1700&amp;q=88" alt="Natural light and quiet materials in a contemporary kitchen"><div><span class="visual-kicker">FIELD NOTE 01 / THE SPACE</span><h2>Start with the way you move.</h2><p>Before choosing a finish or appliance, notice where preparation, washing and cooking happen in your kitchen.</p><a class="underlink" href="' + self.u("kitchen-planning.html") + '">Explore kitchen planning ↗</a></div></section>'
            '<section class="journal-index"><div class="journal-index-head"><span class="visual-kicker">Explore the journal</span><span>Three ways in</span></div><div class="journal-row"><b>01</b><div><h3>Spaces &amp; planning</h3><p>Layouts, storage, surfaces and the small details that help a room flow.</p></div><a href="' + self.u("kitchen-planning.html") + '">Explore ↗</a></div><div class="journal-row"><b>02</b><div><h3>Tools &amp; appliances</h3><p>Understand specifications and ownership before choosing what comes home.</p></div><a href="' + self.u("appliance-guides.html") + '">Explore ↗</a></div><div class="journal-row"><b>03</b><div><h3>Care &amp; everyday use</h3><p>Thoughtful routines for cleaning, maintenance and safe everyday use.</p></div><a href="' + self.u("care-guides.html") + '">Explore ↗</a></div></section>', "journal.html", "THE JOURNAL")

        visual_page("Our Process",
            '<section class="process-hero"><span class="visual-kicker">A considered process · 04</span><h1>From a small question to a <i>clear decision.</i></h1><p class="lead">We turn confusing specifications and scattered advice into practical checks you can use at home.</p><div class="process-image"><img src="https://images.unsplash.com/photo-1759239572496-4ec13e7643d6?auto=format&amp;fit=crop&amp;w=1700&amp;q=88" alt="Warm, naturally lit kitchen workspace"></div></section>'
            '<section class="process-steps"><article><span>01</span><div><h2>Understand the context</h2><p>Start with your cooking habits, available space, budget, electrical setup and the task you need the product or layout to solve.</p></div><em>Begin with the home</em></article><article><span>02</span><div><h2>Separate facts from claims</h2><p>Check exact model codes, official specifications, installation requirements and what a rating or measurement actually means.</p></div><em>Verify the details</em></article><article><span>03</span><div><h2>Compare the trade-offs</h2><p>Consider cleaning, service, noise, running costs, usable space and maintenance — not just the headline feature.</p></div><em>Look beyond the label</em></article><article><span>04</span><div><h2>Make the decision yours</h2><p>Use calculators as estimates, confirm current information with the responsible source and choose what fits your household.</p></div><em>Choose with context</em></article></section>', "process.html", "HOW WE WORK")

        visual_page("The Kitchen Palette",
            '<section class="palette-intro"><div><span class="visual-kicker">Material study · 06</span><h1>A palette drawn from nature — colours that let the <i>room exhale.</i></h1><p class="lead">A quiet palette inspired by leaves, stone, warm linen and the soft light of an everyday home.</p></div><div class="palette-image"><img src="https://images.unsplash.com/photo-1770989231010-c736f3aeffd2?auto=format&amp;fit=crop&amp;w=1200&amp;q=86" alt="Soft green and warm neutral kitchen palette in natural light"></div></section>'
            '<section class="palette-board"><div class="palette-chip sage"><span>SAGE</span><b>#C8D7BD</b><small>Cabinetry · accents</small></div><div class="palette-chip ivory"><span>IVORY</span><b>#F4F0E5</b><small>Walls · larger surfaces</small></div><div class="palette-chip olive"><span>OLIVE</span><b>#75866D</b><small>Details · contrast</small></div><div class="palette-chip linen"><span>LINEN</span><b>#D9C9AD</b><small>Wood · textiles</small></div><div class="palette-chip forest"><span>FOREST</span><b>#333D32</b><small>Hardware · depth</small></div></section>'
            '<section class="palette-notes"><div><span class="visual-kicker">A note on colour</span><h2>Let the light make the final choice.</h2></div><p>Screen colours are only references. Test physical samples in morning and evening light, beside your floor, countertop and existing finishes. The same shade can read very differently in a north-facing room or a darker kitchen.</p></section>', "palette.html", "COLOUR STUDY")

        visual_page("Kitchen Collection",
            '<section class="collection-hero"><div><span class="visual-kicker">The considered collection · 07</span><h1>Everyday living, with a <i>reason behind every choice.</i></h1><p class="lead">A useful home is built around the things you do every day. Explore the essentials by purpose, not by trend.</p><a class="visual-btn" href="' + self.u("buying-guides.html") + '">Explore buying guides ↗</a></div><div class="collection-image"><img src="https://images.unsplash.com/photo-1759239572496-4ec13e7643d6?auto=format&amp;fit=crop&amp;w=1400&amp;q=88" alt="Thoughtfully arranged kitchen with warm natural textures"></div></section>'
            '<section class="collection-list"><a href="' + self.u("kitchen-planning.html") + '"><span>01 / PREPARATION</span><h2>Make room to work.</h2><p>Work surfaces, storage, lighting and the everyday layout.</p><b>Explore the space ↗</b></a><a href="' + self.u("appliance-guides.html") + '"><span>02 / COOKING</span><h2>Choose tools with purpose.</h2><p>Appliances, cookware, capacity and running costs.</p><b>Explore appliances ↗</b></a><a href="' + self.u("care-guides.html") + '"><span>03 / CARE</span><h2>Keep what works, working.</h2><p>Cleaning, maintenance and safe everyday routines.</p><b>Explore care ↗</b></a></section>', "collection.html", "THE COLLECTION")

        visual_page("Contact the Lab",
            '<section class="contact-hero"><div><span class="visual-kicker">Contact · 08</span><h1>A good question can make a <i>useful guide.</i></h1><p class="lead">Thoughtful choices for everyday kitchens begin with good questions. Send a correction, suggest a topic or tell us which kitchen decision deserves a clearer explanation.</p></div><div class="contact-panel"><span class="visual-kicker">WRITE TO THE LAB</span><h2>Editorial feedback</h2><p>For corrections, include the page URL, the statement you are questioning and a source or supporting detail where possible.</p><a class="visual-btn" href="https://github.com/thetushardas/kitchen-lab/issues">Send feedback ↗</a><small>We review suggestions and corrections. We do not offer product testing, installation or professional design services.</small></div></section>'
            '<section class="contact-foot"><span>Practical Kitchen Lab</span><span>Independent guides for everyday Indian homes</span><a href="' + self.u("editorial-policy.html") + '">Editorial policy ↗</a></section>', "contact.html", "START A CONVERSATION")

        self.write("404.html", self.shell("Page not found", '<main class="article"><h1>Page not found</h1><p><a href="' + self.u() + '">Back to all guides</a></p></main>', "Not found", "404.html"))

        # crawl files
        urls = [self.abs()] + [self.abs(f"articles/{a['slug']}.html") for a in arts] + \
               [self.abs(f"category/{_slug(k)}.html") for k in cats] + \
               [self.abs(f"{p}.html") for p in ("about", "privacy", "disclosure", "contact", "editorial-policy", "philosophy", "journal", "process", "palette", "collection")] + hub_sitemap + \
               [self.abs("tools/")] + [self.abs(f"tools/{t['slug']}.html") for t in tools.TOOLS]
        self.write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                   + "".join(f"<url><loc>{E(x)}</loc></url>" for x in urls) + "</urlset>")
        self.write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {self.abs('sitemap.xml')}\n")
        items = "".join(
            f"<item><title>{E(a['title'])}</title><link>{E(self.abs('articles/' + a['slug'] + '.html'))}</link>"
            f"<guid>{E(self.abs('articles/' + a['slug'] + '.html'))}</guid><description>{E(a['meta'])}</description>"
            f"<pubDate>{datetime.fromisoformat(a['date']).strftime('%a, %d %b %Y %H:%M:%S +0000')}</pubDate></item>" for a in arts[:30])
        self.write("feed.xml", f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{E(c["site_name"])}</title>'
                   f'<link>{E(self.abs())}</link><description>{E(c["tagline"])}</description>{items}</channel></rss>')
        cid = c["monetization"].get("adsense_client", "")
        if cid.startswith("ca-pub-"):
            self.write("ads.txt", f"google.com, {cid.replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n")
        return len(arts)
