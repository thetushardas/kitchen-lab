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
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.72 var(--sans);letter-spacing:-.012em}
a{color:var(--accent-deep);text-underline-offset:3px}
a:hover{color:var(--accent)}
.wrap{width:min(1120px,100%);margin:0 auto;padding:0 24px}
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


.topic-feature-grid .feature{position:relative;display:flex;flex-direction:column;align-items:flex-start;transition:transform .22s ease,background .22s ease}
.topic-feature-grid .feature:hover{transform:translateY(-3px)}
.topic-feature-grid .feature a{display:inline-flex;align-items:center;gap:8px;margin-top:auto;padding:10px 0 5px;border-bottom:1px solid #8c9a83}
.topic-feature-grid .feature a:focus-visible{outline:3px solid #6e8065;outline-offset:4px}
.topic-photo img,.feature-story-image img{display:block}
.search-status:empty{display:none}
@media(max-width:900px){
 .topic-feature-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media(max-width:600px){
 .topic-feature-grid{grid-template-columns:1fr;gap:10px}
 .topic-feature-grid .feature{min-height:210px}
}

/* Premium editorial redesign — photographic, restrained and responsive */
:root{--bg:#f5f3ec;--surface:#faf9f4;--paper:#fffdf8;--ink:#26372e;--muted:#747b70;--line:#e5e2d8;--accent:#6e8065;--accent-deep:#354b3a;--accent-soft:#e8ebdf;--sage:#dce2d2;--sand:#e9e0d1;--shadow:0 18px 50px rgba(38,55,46,.08);--serif:"Iowan Old Style",Baskerville,"Palatino Linotype",Georgia,serif}
body{background:#f5f3ec;color:#26372e;letter-spacing:0}
.underlink{color:#354b3a;font:650 11px var(--sans);letter-spacing:.07em;text-transform:uppercase;text-decoration:none;border-bottom:1px solid #a8b09f;padding-bottom:7px;white-space:nowrap}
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
.visual-page{background:#f5f3ec;color:#26372e}
.visual-page .wrap{max-width:1320px}
.visual-art{min-height:500px;border-radius:0;box-shadow:0 22px 55px rgba(32,43,33,.12)}
.visual-art img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.visual-art:before,.visual-art:after{display:none}
.visual-caption{left:25px;bottom:24px;color:#fff;background:#26372e99;padding:10px 13px;font-size:12px}
.visual-photo{border-radius:0;background-size:cover;background-position:center;min-height:360px}
.visual-card{border:0;border-top:1px solid #d9ded2;border-radius:0;background:transparent;padding:24px 4px;min-height:210px}
.visual-card h3{font-size:29px}
.visual-section{padding:75px 0;border-color:#e2ded2}
.visual-grid{gap:30px}
.palette{gap:5px}
.swatch{height:220px;border-radius:0}
.visual-footer{margin-top:50px}
@media(max-width:760px){
 .visual-hero{grid-template-columns:1fr;gap:28px;min-height:0;padding:52px 0}
 .visual-hero h1{font-size:50px}
 .visual-art{min-height:360px}
 .visual-grid{grid-template-columns:1fr;gap:5px}
 .palette{grid-template-columns:repeat(2,1fr)}
 .swatch{height:140px}
 .minimal-contact{grid-template-columns:1fr;padding:48px 0}
}

/* Page-specific editorial art direction */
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
.topic-tools{background:#354b3a!important;color:#f6f3e9!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important}
.topic-tools h2{color:#f6f3e9}
.topic-tools p{color:#e1e5d9}
/* Premium glass surfaces and restrained motion */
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
"""


def _slug(s):
    return "".join(c if c.isalnum() else "-" for c in s.lower()).strip("-")


ASSETS = Path(__file__).with_name("assets")
TOPICS = [
    ("food-cooking.html", "Food &amp; Cooking"),
    ("cleaning-care.html", "Cleaning &amp; Care"),
    ("home-management.html", "Home Management"),
    ("interiors-decor.html", "Interiors &amp; Decor"),
    ("smart-kitchen.html", "Appliances"),
    ("everyday-help.html", "Everyday Help"),
]
GUIDE_ART = {
    "food & cooking": ("food", "Dal, rice and roti on a wooden table"),
    "cleaning & care": ("cleaning", "Brush and cloth beside a kitchen sink"),
    "home management": ("pantry", "Glass jars of grains and lentils"),
    "interiors & decor": ("interiors", "Sunlit living room with a sofa and indoor plants"),
    "smart kitchen": ("appliances", "Air fryer on a kitchen counter"),
    "everyday help": ("hosting", "A table set for two"),
    "kitchen maintenance": ("cabinets", "Sage kitchen cabinets with neatly stacked crockery"),
    "kitchen planning": ("layout", "Compact galley kitchen with two parallel counters"),
    "appliance buying": ("chimney", "Black chimney hood above a kitchen hob"),
}
MARK = """<svg class="mark" viewBox="0 0 46 46" fill="none" stroke="currentColor"
 stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
 <path d="M4 23h38c-1 8-6 13-13 15l1 3H16l1-3C10 36 5 31 4 23ZM6 28h34"/>
 <path d="M23 23C23 13 19 8 8 7c0 9 5 14 15 16ZM23 23C22 11 29 4 40 3c-1 10-6 15-13 16M23 23l11-13M15 14l8 9"/>
</svg>"""
SEARCH = """<svg width="21" height="21" fill="none" stroke="currentColor" stroke-width="1.7"
 viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="7.6"/><path d="m16 16 6 6"/></svg>"""
ARROW = """<svg width="21" height="20" viewBox="0 0 24 20" fill="none" stroke="currentColor"
 stroke-width="1.5" aria-hidden="true"><path d="M1 10h21m-7-7 7 7-7 7"/></svg>"""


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
        def nav_link(target, label):
            current = ' aria-current="page"' if path == target else ""
            return f'<a href="{self.u(target)}"{current}>{label}</a>'

        topics = "".join(nav_link(*item) for item in TOPICS)
        search_url = self.u("#guide-search") if path else "#guide-search"
        return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(full_title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{E(self.abs(path))}"><link rel="stylesheet" href="{self.u('style.css')}">
<link rel="preload" href="{self.u('assets/newsreader-latin-wght-normal.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="alternate" type="application/rss+xml" title="{E(c['site_name'])}" href="{self.u('feed.xml')}">
<script defer src="{self.u('assets/site.js')}"></script>
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:type" content="website">
{ver}{ld}{ads}</head><body>
<a class="skip" href="#main">Skip to content</a>
<header class="mast"><div class="frame mast-inner">
<a class="wordmark" href="{self.u()}">{MARK}<span>{E(c['site_name'])}</span></a>
<nav id="navigation" aria-label="Main">
{nav_link("", "Home")}
<details class="topics"><summary>Topics</summary><div>{topics}</div></details>
<a href="{self.u('#guides')}">Guides</a>
{nav_link("tools/", "Tools")}{nav_link("journal.html", "Journal")}{nav_link("about.html", "About")}
</nav>
<a class="find" href="{search_url}" aria-label="Search guides">{SEARCH}</a>
<button class="menu" aria-controls="navigation" aria-expanded="false" aria-label="Menu">
<svg width="23" height="23" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M1 6h22M1 12h22M1 18h22"/></svg></button>
</div></header>
{body}
<footer class="site-end"><div class="frame"><div class="signature">{MARK}{E(c["site_name"])}</div>
<a href="{self.u('collection.html')}">Collection</a><a href="{self.u('philosophy.html')}">Philosophy</a>
<a href="{self.u('process.html')}">Process</a><a href="{self.u('editorial-policy.html')}">Editorial policy</a><a href="{self.u('privacy.html')}">Privacy</a>
<a href="{self.u('disclosure.html')}">Disclosure</a><a href="{self.u('contact.html')}">Contact</a><a href="{self.u('feed.xml')}">RSS</a>
<p>&copy; {datetime.now().year} {E(c['site_name'])}. Guides are general information, not professional advice.</p></div></footer>
</body></html>"""

    def article_image(self, article):
        art = GUIDE_ART.get(article["category"].lower())
        if not art:
            return ""
        name, alt = art
        return f'<img class="article-photo" src="{self.u("assets/" + name + ".webp")}" alt="{E(alt)}">'

    def card(self, a):
        d = datetime.fromisoformat(a["date"]).strftime("%d %b %Y")
        category = a.get("category", "").lower()
        image, alt = GUIDE_ART.get(category, ("kitchen", "Sunlit kitchen with sage cabinets"))
        photo = self.u(f"assets/{image}.webp")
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
        shutil.copytree(ASSETS, self.out / "assets")
        self.write("style.css", CSS + (ASSETS / "editorial.css").read_text(encoding="utf-8"))
        self.write(".nojekyll", "")

        # home
        cats = sorted({a["category"] for a in arts})
        grid = "".join(self.card(a) for a in arts) or '<p class="meta">New practical guides are being prepared. Explore the topic rooms below.</p>'
        directory = "".join(
            f'<a href="{self.u(url)}">{label}{ARROW}</a>' for url, label in TOPICS
        )
        body = f"""<main id="main">
<section class="cover">
<img src="{self.u('assets/kitchen.webp')}" alt="" fetchpriority="high" width="1942" height="809">
<div class="frame">
<p class="rubric">The Indian Home Journal</p>
<h1>Everyday living,<br><em>made simpler.</em></h1>
<p class="standfirst">Practical guides and tools for cooking, cleaning and making the most of your home.</p>
<div class="actions"><a class="primary" href="#guides">Explore guides {ARROW}</a>
<a class="secondary" href="{self.u('tools/')}">Browse tools {ARROW}</a></div>
</div></section>
<section class="frame latest" id="guides">
<div class="section-top"><h2>Latest guides</h2>
<label class="filter">{SEARCH}<input id="guide-search" type="search" aria-label="Search guides"
 placeholder="Search guides" autocomplete="off" aria-controls="guide-grid"></label></div>
<p class="search-status" id="search-status" role="status"></p>
<div class="grid" id="guide-grid">{grid}</div>
</section>
<section class="directory"><div class="frame"><h2>Explore by topic</h2>
<div class="index-list">{directory}</div></div></section>
<section class="frame tool-promo"><div><h2>Tools for the everyday</h2>
<p>Scale a recipe, plan your monthly budget or compare cooking costs.</p></div>
<a class="primary" href="{self.u('tools/')}">See all tools {ARROW}</a></section>
</main>"""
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
                    f'<a href="{self.u("about.html")}">How we write</a></p>{self.article_image(a)}{a["html"]}{self.affiliate_box(a)}{self.tools_box()}'
                    f'<p class="small">This guide is general information compiled with AI assistance and automated editorial checks. '
                    f'Verify specifications, safety guidance and prices with manufacturers before you buy or act.</p></main>'
                    f'<div class="wrap"><h2 style="font-family:system-ui;font-size:20px">More guides</h2><div class="grid">{rel}</div></div>')
            self.write(f"articles/{a['slug']}.html", self.shell(a["title"], body, a["meta"], f"articles/{a['slug']}.html", ld))

        # calculators (original, interactive value)
        from pipeline import tools
        hub = "".join(f'<article class="card"><h3><a href="{self.u("tools/" + t["slug"] + ".html")}">{E(t["title"])}</a></h3><p>{E(t["desc"])}</p></article>' for t in tools.TOOLS)
        self.write("tools/index.html", self.shell("Home and kitchen tools",
            f'<main id="main" class="wrap"><section class="hero"><h1>Home &amp; kitchen tools</h1><p>Plan a room, scale a recipe or compare costs. The pantry tracker and cleaning checklist save your entries in this browser.</p></section><div class="grid tool-list">{hub}</div></main>',
            "Free household planners and calculators", "tools/"))
        for t in tools.TOOLS:
            self.write(f"tools/{t['slug']}.html", self.shell(t["title"], '<main id="main" class="article"><h1>' + E(t["title"]) + "</h1><p>" + E(t["desc"]) + "</p>" + t["html"] +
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
        def guide_or_index(slug):
            return f"articles/{slug}.html" if any(a["slug"] == slug for a in arts) else "#guides"

        layout = guide_or_index("small-indian-modular-kitchen-layout-guide")
        cabinets = guide_or_index("how-to-keep-kitchen-cabinets-clean-and-cockroach-free")
        chimney = guide_or_index("kitchen-chimney-buying-guide-india")
        hub_pages = {
            "kitchen-planning": ("Kitchen planning", "Plan a kitchen that feels calm, works hard and makes everyday tasks easier.",
                [("Start with the layout", "Map the sink, hob, refrigerator and main preparation surface before choosing cabinet finishes.", "Read the layout guide", layout),
                 ("Storage that earns its space", "Group daily-use items close to where they are used; reserve high shelves for occasional items.", "Plan cupboard storage", cabinets),
                 ("Surfaces and lighting", "Consider cleaning, heat, splash zones and task lighting alongside appearance.", "Explore kitchen colours", "palette.html")]),
            "appliance-guides": ("Appliance guides", "Compare appliances by the work they need to do, the space they occupy and the cost of owning them.",
                [("Air fryers", "Capacity, basket shape, power use, cleaning and batch planning.", "Explore air fryers", "air-fryer-guide.html"),
                 ("Chimneys and ventilation", "Understand suction claims, filter types, duct routes, noise and maintenance.", "Read the chimney guide", chimney),
                 ("Mixer grinders and cooktops", "Compare motor or power ratings with the actual tasks, vessels and electrical setup.", "Compare cooking costs", "tools/lpg-vs-induction-cost.html")]),
            "care-guides": ("Care and everyday use", "Practical routines for keeping kitchen equipment clean, safe and ready to use.",
                [("Cleaning routines", "Follow the maker’s instructions for removable parts, surfaces and cleaning products.", "Read the cabinet care guide", cabinets),
                 ("Safe everyday use", "Check clearances, electrical ratings, ventilation and the appliance manual before use.", "Check appliance terms", "kitchen-glossary.html"),
                 ("Longer appliance life", "Keep filters, seals, cords and removable parts in good condition; record service needs.", "Plan weekly upkeep", "tools/weekly-cleaning-checklist.html")]),
            "buying-guides": ("Buying guides", "A decision-first approach to buying kitchen equipment without getting lost in specifications.",
                [("Write the job first", "List the foods, batch size, frequency and counter space before comparing models.", "Review the decision process", "process.html"),
                 ("Compare like with like", "Check exact model codes, included accessories, warranty and service coverage.", "Understand specifications", "kitchen-glossary.html"),
                 ("Calculate ownership cost", "Include electricity, consumables, maintenance and replacement parts.", "Estimate ownership costs", "tools/true-cost-of-ownership.html")]),
            "air-fryer-guide": ("Air fryer guide room", "A practical starting point for understanding air-fryer capacity, use and ownership.",
                [("Capacity and portions", "Do not treat litres and kilograms as interchangeable; verify the exact model specification.", "Plan batch sizes", "tools/air-fryer-capacity-planner.html"),
                 ("Electricity estimates", "Use rated power and your own tariff for a transparent upper-bound estimate.", "Estimate electricity costs", "tools/air-fryer-electricity-cost.html"),
                 ("Basket and batch planning", "Consider usable cooking area, food depth and how many batches suit your routine.", "Compare ownership costs", "tools/true-cost-of-ownership.html")]),
            "tools-guide": ("Kitchen tools and calculators", "Small, transparent calculators that use the values you enter in your browser.",
                [("Electricity cost", "Estimate energy use from rated watts, operating time and your tariff.", "Calculate electricity costs", "tools/appliance-electricity-cost.html"),
                 ("Ownership cost", "Add purchase, running and servicing costs over the years you expect to use an appliance.", "Calculate ownership costs", "tools/true-cost-of-ownership.html"),
                 ("Capacity planning", "Estimate batch counts from your own portion size and usable basket capacity.", "Plan air fryer capacity", "tools/air-fryer-capacity-planner.html")]),
            "kitchen-glossary": ("Kitchen glossary", "Plain-language explanations of common kitchen and appliance terms.",
                [("Usable capacity", "The space or load the maker identifies for a particular model; it may differ from a headline volume.", "Check batch sizes", "tools/air-fryer-capacity-planner.html"),
                 ("Baffle filter", "A filter design used in some kitchen chimneys; cleaning requirements depend on the model.", "Read about chimney filters", chimney),
                 ("Rated power", "The electrical input rating shown by the manufacturer; actual energy use depends on operating behaviour.", "Estimate energy use", "tools/appliance-electricity-cost.html")]),
            "food-cooking": ("Food & cooking", "Everyday recipes, meal planning, ingredient know-how and practical cooking skills for Indian homes.",
                [("Everyday recipes", "Breakfast, lunch, dinner, snacks and flexible family-meal ideas.", "Scale your recipe", "tools/recipe-serving-scaler.html"),
                 ("Meal planning & prep", "Plan weekly menus, prepare ingredients safely and make leftovers useful.", "Plan a grocery budget", "tools/monthly-household-budget.html"),
                 ("Food storage & kitchen skills", "Understand storage, freshness, substitutions, cooking methods and food-waste reduction.", "Track pantry items", "tools/pantry-inventory-tracker.html")]),
            "cleaning-care": ("Cleaning & care", "Practical routines for keeping kitchens, bathrooms, laundry and the rest of the home fresh.",
                [("Kitchen cleaning", "Care for counters, sinks, hobs, chimneys, appliances and everyday cooking mess.", "Read the cabinet care guide", cabinets),
                 ("Bathroom, floors & surfaces", "Choose suitable methods for tiles, glass, fixtures and household surfaces.", "Open the cleaning checklist", "tools/weekly-cleaning-checklist.html"),
                 ("Appliance care", "Plan regular upkeep for the equipment you use most.", "Explore care routines", "care-guides.html")]),
            "home-management": ("Home management", "Make household routines, shopping, budgets, maintenance and shared responsibilities easier to manage.",
                [("Daily & weekly routines", "Create realistic cleaning, cooking, laundry and reset routines.", "Plan weekly chores", "tools/weekly-cleaning-checklist.html"),
                 ("Shopping, pantry & budgets", "Organise grocery lists, pantry inventory and recurring household spending.", "Plan your monthly budget", "tools/monthly-household-budget.html"),
                 ("Maintenance & organisation", "Track repairs, seasonal tasks, decluttering and practical storage systems.", "Organise your pantry", "tools/pantry-inventory-tracker.html")]),
            "interiors-decor": ("Interiors & room decoration", "Room-by-room ideas for colour, furniture, lighting, curtains, storage and affordable refreshes.",
                [("Living room & bedroom", "Plan furniture placement, textiles, lighting and comfortable everyday layouts.", "Check furniture fit", "tools/room-furniture-footprint.html"),
                 ("Colour, curtains & lighting", "Build coordinated palettes and choose finishes, window treatments and layered lighting.", "Explore colour palettes", "palette.html"),
                 ("Small spaces & budget makeovers", "Use scale, storage and multipurpose furniture to improve compact rooms.", "Estimate paint quantities", "tools/wall-paint-estimator.html")]),
            "smart-kitchen": ("Smart kitchen & appliances", "Make informed choices about kitchen layouts, appliances, cookware, energy use and ownership.",
                [("Appliance buying guides", "Compare exact specifications, capacity, service, warranty and intended use.", "Compare appliances", "appliance-guides.html"),
                 ("Kitchen planning & equipment", "Bring together layout, ventilation, work zones, storage and cooking tools.", "Plan a kitchen", "kitchen-planning.html"),
                 ("Calculators & ownership", "Estimate electricity, batch capacity and long-term costs using your own figures.", "Compare kitchen calculators", "tools-guide.html")]),
            "everyday-help": ("Everyday help", "Helpful answers, checklists and simple how-to guides for the small jobs and occasions of home life.",
                [("Hosting & celebrations", "Plan gatherings, preparation timelines, serving and tidy-up routines.", "Scale a recipe for guests", "tools/recipe-serving-scaler.html"),
                 ("Seasonal home checklists", "Track weather-related home care, festive preparation and recurring tasks.", "Use the cleaning checklist", "tools/weekly-cleaning-checklist.html"),
                 ("Quick fixes & how-to guides", "Find clear steps for common household questions and simple projects.", "Explore home tools", "tools/")])
        }
        hub_sitemap = []
        hub_images = {
            "kitchen-planning": "layout", "appliance-guides": "chimney", "care-guides": "cleaning",
            "buying-guides": "appliances", "air-fryer-guide": "appliances", "tools-guide": "kitchen",
            "kitchen-glossary": "cabinets", "food-cooking": "food", "cleaning-care": "cleaning",
            "home-management": "pantry", "interiors-decor": "interiors", "smart-kitchen": "appliances",
            "everyday-help": "hosting",
        }
        for slug, (heading, intro, cards) in hub_pages.items():
            photo = self.u(f"assets/{hub_images[slug]}.webp")
            card_html = "".join(
                f'<a class="feature" href="{self.u(target)}"><span class="num">{i:02d}</span>'
                f'<h3>{E(title)}</h3><p>{E(desc)}</p><span class="destination">{E(link)} →</span></a>'
                for i, (title, desc, link, target) in enumerate(cards, 1)
            )
            page_body = (f'<main id="main" class="wrap topic-room"><section class="topic-hero"><div class="topic-copy"><span class="visual-kicker">PRACTICAL KITCHEN LAB / TOPIC ROOM</span><p class="topic-number">COLLECTION — {list(hub_pages).index(slug)+1:02d}</p><h1>{E(heading)}</h1><p class="lead">{E(intro)}</p><a class="visual-btn" href="#explore">See guides and tools ↓</a></div><a class="topic-photo" href="#explore" aria-label="Explore {E(heading)}"><img src="{photo}" alt=""></a></section><section class="topic-explore" id="explore"><div class="topic-heading"><span class="visual-kicker">IN THIS ROOM</span><h2>Explore the essentials.</h2></div><div class="topic-feature-grid">{card_html}</div></section>'
                         '<section class="topic-tools"><div><span class="visual-kicker">THE PRACTICAL SIDE</span><h2>Bring your own numbers.</h2><p>Use simple browser-based calculators to estimate costs and compare your own assumptions. Results are estimates, not product test results.</p></div><a class="visual-btn" href="' + self.u("tools/") + '">Explore kitchen tools ↗</a></section></main>')
            self.write(slug + ".html", self.shell(heading, page_body, intro, slug + ".html"))
            hub_sitemap.append(self.abs(slug + ".html"))

        # Distinctive editorial pages: every page gets its own composition, not a repeated template.
        def visual_page(title, inner, path, section="STUDIO NOTE"):
            footer = f'<footer class="visual-footer"><span>Practical Kitchen Lab</span><span>Thoughtful choices for everyday kitchens</span><a href="{self.u("contact.html")}">Contact ↗</a></footer>'
            body = f'<main id="main" class="visual-page"><div class="wrap visual-wrap"><div class="page-index"><span>{E(section)}</span><span>PKL — 2026</span></div>{inner}{footer}</div></main>'
            self.write(path, self.shell(title, body, title + " — Practical Kitchen Lab", path))

        visual_page("About the Lab",
            '<section class="about-opening"><div class="about-copy"><span class="visual-kicker">A practical point of view · India</span><h1>Make room for a more thoughtful home — one that is <i>understood.</i></h1><p class="lead">The way we cook shapes the spaces we make, the tools we choose and the routines we keep.</p><p>Practical Kitchen Lab is an independent guide to food, home care, household organisation and the spaces we live in. We bring together clear explanations, practical routines, transparent estimates and design-led inspiration for real Indian homes.</p><div class="visual-actions"><a class="visual-btn" href="' + self.u("kitchen-planning.html") + '">Explore the spaces ↗</a><a class="text-link" href="' + self.u("editorial-policy.html") + '">How we work</a></div></div><div class="about-image"><img src="' + self.u("assets/kitchen.webp") + '" alt="Sunlit kitchen with natural textures and calm green details"><span>01 / A home shaped around everyday rituals</span></div></section>'
            '<section class="manifesto"><span class="visual-kicker">Our point of view</span><p>We believe useful information should feel as considered as a well-made space: <i>clear, calm, honest and made to last.</i></p></section>'
            '<section class="about-values"><div class="about-values-heading"><span class="visual-kicker">What matters here</span><h2>Less noise.<br><i>More understanding.</i></h2></div><div class="value-list"><article><b>01</b><div><h3>Useful before beautiful</h3><p>Design matters, but it should make daily work easier. We look at flow, reach, cleaning and the way a household actually cooks.</p></div></article><article><b>02</b><div><h3>Evidence before enthusiasm</h3><p>We distinguish manufacturer specifications, estimates and general guidance. We do not invent laboratory tests or personal product experiences.</p></div></article><article><b>03</b><div><h3>Made for Indian homes</h3><p>Our lens is everyday Indian cooking: space, ventilation, electricity, cleaning, budget and long-term ownership.</p></div></article></div></section>'
            '<section class="about-bottom"><div><span class="visual-kicker">A note on trust</span><h2>Honest about what we know — and what we do not.</h2></div><p>Some guides use AI assistance and automated checks. Those tools are fallible. We invite corrections, verify model-specific details and make our editorial limits clear.</p><a class="underlink" href="' + self.u("editorial-policy.html") + '">Read our editorial policy ↗</a></section>', "about.html", "ABOUT THE LAB")

        visual_page("The Philosophy",
            '<section class="philosophy-hero"><div><span class="visual-kicker">The philosophy · 02</span><h1>Less noise. More meaning. Make space for what <i>matters.</i></h1><p class="lead">A kitchen is a working landscape. It should support the rhythm of your day, not ask you to work around it.</p></div><div class="philosophy-image"><img src="' + self.u("assets/layout.webp") + '" alt="Warm, quiet kitchen interior with natural materials"><span>Function, warmth and room to breathe</span></div></section>'
            '<section class="philosophy-columns"><article><span>01 / FUNCTION</span><h2>Let the room work.</h2><p>Plan rooms, routines, storage and everyday tasks around the way your household actually lives.</p></article><article><span>02 / MATERIAL</span><h2>Choose with care.</h2><p>Consider heat, moisture, cleaning, repair and ageing before choosing a finish because it looks beautiful.</p></article><article><span>03 / RITUAL</span><h2>Keep the everyday simple.</h2><p>Put the things you use most within easy reach. Give occasional items a quieter place.</p></article></section>'
            '<section class="philosophy-quote"><p>“The best detail is the one that makes an ordinary day feel a little easier.”</p></section>', "philosophy.html", "OUR PHILOSOPHY")

        visual_page("Kitchen Stories",
            '<section class="journal-heading"><div><span class="visual-kicker">The journal · Field notes</span><h1>Notes for a more <i>thoughtful kitchen.</i></h1></div><p>Ideas, practical knowledge and small observations on the spaces and tools that shape everyday cooking.</p></section>'
            '<section class="journal-feature"><img src="' + self.u("assets/kitchen.webp") + '" alt="Natural light and quiet materials in a contemporary kitchen"><div><span class="visual-kicker">FIELD NOTE 01 / THE SPACE</span><h2>Start with the way you move.</h2><p>Before choosing a finish or appliance, notice where preparation, washing and cooking happen in your kitchen.</p><a class="underlink" href="' + self.u("kitchen-planning.html") + '">Explore kitchen planning ↗</a></div></section>'
            '<section class="journal-index"><div class="journal-index-head"><span class="visual-kicker">Explore the journal</span><span>Three ways in</span></div><div class="journal-row"><b>01</b><div><h3>Spaces &amp; planning</h3><p>Layouts, storage, surfaces and the small details that help a room flow.</p></div><a href="' + self.u("kitchen-planning.html") + '">Explore ↗</a></div><div class="journal-row"><b>02</b><div><h3>Tools &amp; appliances</h3><p>Understand specifications and ownership before choosing what comes home.</p></div><a href="' + self.u("appliance-guides.html") + '">Explore ↗</a></div><div class="journal-row"><b>03</b><div><h3>Care &amp; everyday use</h3><p>Thoughtful routines for cleaning, maintenance and safe everyday use.</p></div><a href="' + self.u("care-guides.html") + '">Explore ↗</a></div></section>', "journal.html", "THE JOURNAL")

        visual_page("Our Process",
            '<section class="process-hero"><span class="visual-kicker">A considered process · 04</span><h1>From a small question to a <i>clear decision.</i></h1><p class="lead">We turn confusing specifications and scattered advice into practical checks you can use at home.</p><div class="process-image"><img src="' + self.u("assets/layout.webp") + '" alt="Warm, naturally lit kitchen workspace"></div></section>'
            '<section class="process-steps"><article><span>01</span><div><h2>Understand the context</h2><p>Start with your cooking habits, available space, budget, electrical setup and the task you need the product or layout to solve.</p></div><em>Begin with the home</em></article><article><span>02</span><div><h2>Separate facts from claims</h2><p>Check exact model codes, official specifications, installation requirements and what a rating or measurement actually means.</p></div><em>Verify the details</em></article><article><span>03</span><div><h2>Compare the trade-offs</h2><p>Consider cleaning, service, noise, running costs, usable space and maintenance — not just the headline feature.</p></div><em>Look beyond the label</em></article><article><span>04</span><div><h2>Make the decision yours</h2><p>Use calculators as estimates, confirm current information with the responsible source and choose what fits your household.</p></div><em>Choose with context</em></article></section>', "process.html", "HOW WE WORK")

        visual_page("The Kitchen Palette",
            '<section class="palette-intro"><div><span class="visual-kicker">Material study · 06</span><h1>A palette drawn from nature — colours that let the <i>room exhale.</i></h1><p class="lead">A quiet palette inspired by leaves, stone, warm linen and the soft light of an everyday home.</p></div><div class="palette-image"><img src="' + self.u("assets/kitchen.webp") + '" alt="Soft green and warm neutral kitchen palette in natural light"></div></section>'
            '<section class="palette-board"><div class="palette-chip sage"><span>SAGE</span><b>#C8D7BD</b><small>Cabinetry · accents</small></div><div class="palette-chip ivory"><span>IVORY</span><b>#F4F0E5</b><small>Walls · larger surfaces</small></div><div class="palette-chip olive"><span>OLIVE</span><b>#75866D</b><small>Details · contrast</small></div><div class="palette-chip linen"><span>LINEN</span><b>#D9C9AD</b><small>Wood · textiles</small></div><div class="palette-chip forest"><span>FOREST</span><b>#333D32</b><small>Hardware · depth</small></div></section>'
            '<section class="palette-notes"><div><span class="visual-kicker">A note on colour</span><h2>Let the light make the final choice.</h2></div><p>Screen colours are only references. Test physical samples in morning and evening light, beside your floor, countertop and existing finishes. The same shade can read very differently in a north-facing room or a darker kitchen.</p></section>', "palette.html", "COLOUR STUDY")

        visual_page("Kitchen Collection",
            '<section class="collection-hero"><div><span class="visual-kicker">The considered collection · 07</span><h1>Everyday living, with a <i>reason behind every choice.</i></h1><p class="lead">A useful home is built around the things you do every day. Explore the essentials by purpose, not by trend.</p><a class="visual-btn" href="' + self.u("buying-guides.html") + '">Explore buying guides ↗</a></div><div class="collection-image"><img src="' + self.u("assets/layout.webp") + '" alt="Thoughtfully arranged kitchen with warm natural textures"></div></section>'
            '<section class="collection-list"><a href="' + self.u("kitchen-planning.html") + '"><span>01 / PREPARATION</span><h2>Make room to work.</h2><p>Work surfaces, storage, lighting and the everyday layout.</p><b>Explore the space ↗</b></a><a href="' + self.u("appliance-guides.html") + '"><span>02 / COOKING</span><h2>Choose tools with purpose.</h2><p>Appliances, cookware, capacity and running costs.</p><b>Explore appliances ↗</b></a><a href="' + self.u("care-guides.html") + '"><span>03 / CARE</span><h2>Keep what works, working.</h2><p>Cleaning, maintenance and safe everyday routines.</p><b>Explore care ↗</b></a></section>', "collection.html", "THE COLLECTION")

        visual_page("Contact the Lab",
            '<section class="contact-hero"><div><span class="visual-kicker">Contact · 08</span><h1>A good question can make a <i>useful guide.</i></h1><p class="lead">Thoughtful choices for everyday kitchens begin with good questions. Send a correction, suggest a topic or tell us which kitchen decision deserves a clearer explanation.</p></div><div class="contact-panel"><span class="visual-kicker">WRITE TO THE LAB</span><h2>Editorial feedback</h2><p>For corrections, include the page URL, the statement you are questioning and a source or supporting detail where possible.</p><a class="visual-btn" href="https://github.com/thetushardas/kitchen-lab/issues/new">Send feedback ↗</a><small>We review suggestions and corrections. We do not offer product testing, installation or professional design services.</small></div></section>'
            '<section class="contact-foot"><span>Practical Kitchen Lab</span><span>Independent guides for everyday Indian homes</span><a href="' + self.u("editorial-policy.html") + '">Editorial policy ↗</a></section>', "contact.html", "START A CONVERSATION")

        self.write("404.html", self.shell("Page not found", '<main id="main" class="article"><h1>Page not found</h1><p><a href="' + self.u() + '">Back to all guides</a></p></main>', "Not found", "404.html"))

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
