#!/usr/bin/env python3
"""Build a clean, light, A4 print version of the portfolio (portfolio-print.html)."""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
src = (ROOT / "index.html").read_text(encoding="utf-8")


def strip(t):
    t = re.sub(r"<[^>]+>", "", t)
    return html.unescape(re.sub(r"\s+", " ", t)).strip()


# ---------- hero ----------
lede = strip(re.search(r'<p class="hero-lede[^"]*">(.*?)</p>', src, re.S).group(1))

# ---------- stats ----------
stats = []
for block in re.findall(r'<div class="stat">(.*?)</div>\s*</div>', src, re.S):
    num = re.search(r'<div class="num">(.*?)</div>', block, re.S)
    lbl = re.search(r'<div class="lbl"><b>(.*?)</b>(.*)', block, re.S)
    if not num or not lbl:
        continue
    n = re.search(r'data-count="([\d.]+)"', num.group(1))
    suffix = re.search(r"<i>(.*?)</i>", num.group(1))
    val = n.group(1) if n else strip(num.group(1))
    if n and "." not in val and len(val) > 3 and n.group(1) == "1000":
        val = "1,000"
    stats.append((val + (strip(suffix.group(1)) if suffix else ""), strip(lbl.group(1)), strip(lbl.group(2))))

# ---------- prose ----------
prose_block = re.search(r'<div class="prose reveal">(.*?)</div>\s*</div>', src, re.S).group(1)
paras = [p for p in re.findall(r"<p>(.*?)</p>", prose_block, re.S)]
prose = [strip(p) for p in paras]
sig = re.search(r'<div class="sig">(.*?)</div>', prose_block, re.S)
sig_txt = strip(sig.group(1)) if sig else ""

# ---------- facts ----------
facts = []
for dt, dd in re.findall(r'<div class="fact"><dt>(.*?)</dt><dd>(.*?)</dd></div>', src, re.S):
    facts.append((strip(dt), strip(dd)))

# ---------- bands ----------
bands = []
for era, name, en, role in re.findall(
    r'<div class="band">\s*<div class="era">(.*?)</div>\s*<div class="name">(.*?)<small>(.*?)</small></div>\s*<div class="role">(.*?)</div>',
    src,
    re.S,
):
    bands.append((strip(era), strip(name), strip(en), strip(role)))

# ---------- career ----------
career = []
for cat, year, body in re.findall(
    r'<article class="card" data-cat="([a-z]+)" data-year="(\d+)">(.*?)</article>', src, re.S
):
    yr = strip(re.search(r'<span class="yr">(.*?)</span>', body, re.S).group(1))
    catname = strip(re.search(r'<span class="cat[^"]*">(.*?)</span>', body, re.S).group(1))
    h3 = re.search(r"<h3>(.*?)</h3>", body, re.S).group(1)
    small = re.search(r"<small>(.*?)</small>", h3, re.S)
    title = strip(re.sub(r"<small>.*?</small>", "", h3, flags=re.S))
    sub = strip(small.group(1)) if small else ""
    p = strip(re.search(r"<p>(.*?)</p>", body, re.S).group(1))
    chips = [strip(c) for c in re.findall(r"<i>(.*?)</i>", body, re.S)]
    career.append(dict(cat=cat, year=int(year), yr=yr, catname=catname, title=title, sub=sub, p=p, chips=chips))

# ---------- music ----------
tracks = []
for m in re.finditer(
    r'<article class="track-card[^"]*">\s*<img class="track-art" src="([^"]+)".*?<span class="track-tag">(.*?)</span>\s*<h3>(.*?)</h3>\s*<p>(.*?)</p>',
    src,
    re.S,
):
    tracks.append(dict(img=m.group(1), tag=strip(m.group(2)), title=strip(m.group(3)), meta=strip(re.sub(r"<br\s*/?>", " · ", m.group(4)))))

# ---------- media cards ----------
media = []
for m in re.finditer(
    r'<a class="media-card[^"]*" href="([^"]+)".*?<h3>(.*?)</h3>\s*<p>(.*?)</p>\s*<span class="host">(.*?)</span>', src, re.S
):
    media.append(dict(url=m.group(1), title=strip(m.group(2)), desc=strip(m.group(3)), host=strip(m.group(4))))

# ---------- press ----------
press = []
for m in re.finditer(
    r'<a class="archive-row" href="([^"]+)".*?<span class="a-date">(.*?)</span>\s*<span class="a-body"><strong>(.*?)</strong><em>(.*?)</em></span>',
    src,
    re.S,
):
    press.append(dict(url=html.unescape(m.group(1)), date=strip(m.group(2)), title=strip(m.group(3)), where=strip(m.group(4))))

order = {"stage": 0, "teach": 1, "direct": 2}
groups = {}
for c in career:
    groups.setdefault(c["cat"], []).append(c)
for k in groups:
    groups[k].sort(key=lambda c: -c["year"])

print("stats", len(stats), "career", len(career), "tracks", len(tracks), "media", len(media), "press", len(press))

E = html.escape


def esc_keep(t):
    return E(t, quote=False)


stat_html = "".join(
    f'<div class="stat"><div class="n">{E(v)}</div><div class="t"><b>{E(t)}</b>{("<span>" + E(s) + "</span>") if s else ""}</div></div>'
    for v, t, s in stats
)

facts_html = "".join(f"<div class='fact'><dt>{E(k)}</dt><dd>{E(v)}</dd></div>" for k, v in facts)

prose_html = "".join(f"<p>{E(p)}</p>" for p in prose)

bands_html = "".join(
    f'<tr><td class="era">{E(era)}</td><td><b>{E(name)}</b> <span class="en">{E(en)}</span></td><td>{E(role)}</td></tr>'
    for era, name, en, role in bands
)

career_html = ""
for cat in ["stage", "teach", "direct"]:
    rows = groups.get(cat, [])
    if not rows:
        continue
    career_html += f'<h3 class="cat">{E(rows[0]["catname"])} <span>{len(rows)}</span></h3>'
    for c in rows:
        chips = "".join(f"<i>{E(x)}</i>" for x in c["chips"])
        career_html += (
            f'<div class="job"><div class="y">{E(c["yr"])}</div><div class="b">'
            f'<div class="jt">{E(c["title"])}{(" · " + E(c["sub"])) if c["sub"] else ""}</div>'
            f'<div class="jp">{E(c["p"])}</div>{("<div class=\"chips\">" + chips + "</div>") if chips else ""}'
            f"</div></div>"
        )

TRACK_LINKS = {
    "Components": "https://lostparts1.bandcamp.com/track/components",
    "Shape": "https://lostparts1.bandcamp.com/track/shape",
    "Moon": "https://open.spotify.com/track/5HNWkFCUE9Zgm05iEnZeU1",
}
tracks_html = "".join(
    f'<a class="track" href="{E(TRACK_LINKS.get(t["title"], "https://linktr.ee/Lostparts"))}"><img src="{E(t["img"])}" alt="">'
    f'<div><div class="tag">{E(t["tag"])}</div><div class="tt">{E(t["title"])}</div><div class="tm">{E(t["meta"])}</div>'
    f'<div class="tl">듣기 →</div></div></a>'
    for t in tracks
)

media_html = "".join(
    f'<a class="link" href="{E(m["url"])}"><b>{E(m["title"])}</b><span>{E(m["desc"])}</span><em>{E(m["host"])} ↗</em></a>' for m in media
)

press_html = "".join(
    f'<tr><td class="pd">{E(p["date"])}</td><td><a href="{E(p["url"])}"><b>{E(p["title"])}</b></a><br><span>{E(p["where"])}</span></td></tr>' for p in press
)

page = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<title>남요한_포트폴리오_2026</title>
<style>
  @page {{ size: A4; margin: 16mm 15mm 14mm; }}
  * {{ box-sizing: border-box; }}
  html, body {{ margin: 0; padding: 0; }}
  body {{ font-family: 'Pretendard','Noto Sans KR','Malgun Gothic','Apple SD Gothic Neo',system-ui,sans-serif; word-break: keep-all; overflow-wrap: break-word;
         color: #15171c; background: #fff; font-size: 10.2pt; line-height: 1.62; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  h1,h2,h3,p,ul {{ margin: 0; }}
  .accent {{ color: #b3122e; }}
  .sec {{ page-break-inside: auto; }}
  .sec + .sec {{ page-break-before: always; }}
  .sec.music {{ page-break-before: auto; break-inside: avoid; }}
  .sec.end {{ page-break-before: auto; }}
  .sechead {{ display: flex; align-items: baseline; gap: 10px; border-bottom: 2px solid #15171c; padding-bottom: 6px; margin: 0 0 14px; }}
  .sechead .num {{ font-size: 9pt; letter-spacing: .18em; font-weight: 700; color: #b3122e; }}
  .sechead h2 {{ font-size: 17pt; letter-spacing: -.02em; font-weight: 800; }}
  /* cover */
  .cover {{ height: 262mm; display: flex; flex-direction: column; justify-content: space-between; page-break-after: always; }}
  .cover .top {{ display: flex; justify-content: space-between; font-size: 8.6pt; letter-spacing: .22em; text-transform: uppercase; color: #7a7f8a; }}
  .cover .mid {{ display: flex; gap: 12mm; align-items: flex-end; }}
  .cover .txt {{ flex: 1; }}
  .cover .role {{ font-size: 9pt; letter-spacing: .2em; color: #b3122e; font-weight: 700; }}
  .cover h1 {{ font-size: 46pt; line-height: 1.02; letter-spacing: -.03em; font-weight: 900; margin: 8px 0 0; }}
  .cover .en {{ font-family: Georgia,'Times New Roman',serif; font-style: italic; font-size: 25pt; color: #4a4f59; margin-top: 2px; }}
  .cover .lede {{ margin-top: 16px; font-size: 11pt; line-height: 1.7; color: #2b2f37; max-width: 96mm; }}
  .cover .pic {{ width: 72mm; height: 90mm; object-fit: cover; border-radius: 4px; }}
  .cover .foot {{ border-top: 1px solid #d7dae0; padding-top: 9px; display: flex; justify-content: space-between; font-size: 9pt; color: #4a4f59; }}
  /* profile */
  .prose p + p {{ margin-top: 7px; }}
  .prose {{ max-width: none; }}
  .sig {{ margin-top: 10px; font-size: 9.2pt; color: #6b707b; }}
  .stats {{ display: flex; gap: 6px; margin: 14px 0 4px; }}
  .stat {{ flex: 1; border: 1px solid #e2e5ea; border-radius: 4px; padding: 8px 10px; }}
  .stat .n {{ font-size: 17pt; font-weight: 900; letter-spacing: -.02em; color: #b3122e; line-height: 1.1; }}
  .stat .t b {{ display: block; font-size: 9.2pt; }}
  .stat .t span {{ display: block; font-size: 8.2pt; color: #7a7f8a; }}
  .cols {{ display: flex; gap: 9mm; margin-top: 16px; }}
  .cols > div {{ flex: 1; }}
  .facts {{ margin: 0; }}
  .fact {{ display: flex; gap: 10px; border-bottom: 1px solid #eceef2; padding: 5px 0; }}
  .fact dt {{ width: 20mm; flex: none; color: #7a7f8a; font-size: 8.8pt; }}
  .fact dd {{ margin: 0; font-size: 9.2pt; }}
  h3.bh {{ font-size: 10.5pt; margin: 0 0 6px; }}
  table.bands {{ width: 100%; border-collapse: collapse; font-size: 9pt; }}
  table.bands td {{ border-bottom: 1px solid #eceef2; padding: 5px 4px; vertical-align: top; }}
  table.bands {{ table-layout: fixed; }}
table.bands td.era {{ width: 24mm; color: #7a7f8a; white-space: nowrap; }}
table.bands td:nth-child(2) {{ width: 30mm; }}
  table.bands .en {{ color: #7a7f8a; font-size: 8.4pt; }}
  /* career */
  h3.cat {{ font-size: 11pt; margin: 14px 0 6px; padding-left: 8px; border-left: 3px solid #b3122e; }}
  h3.cat span {{ color: #b3122e; font-size: 9pt; }}
  .job {{ display: flex; gap: 6mm; padding: 5px 0; border-bottom: 1px solid #eef0f3; page-break-inside: avoid; }}
  .job .y {{ width: 26mm; flex: none; color: #7a7f8a; font-size: 8.6pt; padding-top: 1px; }}
  .job .jt {{ font-weight: 700; font-size: 9.6pt; }}
  .job .jp {{ font-size: 9pt; color: #3b4048; }}
  .chips i {{ display: inline-block; font-style: normal; font-size: 7.8pt; color: #5b606b; border: 1px solid #dfe2e7; border-radius: 999px; padding: 0 6px; margin: 3px 4px 0 0; }}
  /* music */
  .tracks {{ display: flex; gap: 6mm; }}
  .track {{ flex: 1; page-break-inside: avoid; }}
  .track img {{ width: 100%; aspect-ratio: 1/1; object-fit: cover; border-radius: 3px; }}
  .track .tag {{ font-size: 7.8pt; letter-spacing: .1em; text-transform: uppercase; color: #7a7f8a; margin-top: 7px; }}
  .track .tt {{ font-size: 12pt; font-weight: 800; }}
  .track .tm {{ font-size: 8.6pt; color: #4a4f59; }}
  .note {{ margin-top: 10px; font-size: 8.8pt; color: #7a7f8a; }}
  .note a {{ color: #b3122e; }}
  a.link {{ display: block; color: inherit; }}
  a.link em {{ color: #b3122e !important; }}
  .link {{ text-decoration: none; }}
  .tl {{ font-size: 8.4pt; color: #b3122e; margin-top: 3px; }}
  table.press a b {{ color: #15171c; }}
  .crow a {{ color: #15171c; }}
  .foot a {{ color: #4a4f59; }}
  /* media */
  .links {{ display: flex; flex-wrap: wrap; gap: 4mm; }}
  .link {{ width: calc(50% - 2mm); border: 1px solid #e2e5ea; border-radius: 4px; padding: 7px 9px; page-break-inside: avoid; }}
  .link b {{ display: block; font-size: 9.4pt; }}
  .link span {{ display: block; font-size: 8.4pt; color: #4a4f59; }}
  .link em {{ font-style: normal; font-size: 7.8pt; color: #9aa0aa; }}
  table.press {{ width: 100%; border-collapse: collapse; font-size: 8.8pt; margin-top: 12px; }}
  table.press td {{ border-bottom: 1px solid #eef0f3; padding: 4px 4px; vertical-align: top; }}
  table.press td.pd {{ width: 26mm; color: #7a7f8a; white-space: nowrap; }}
  table.press span {{ color: #7a7f8a; font-size: 8pt; }}
  /* contact */
  .contact {{ margin-top: 10px; columns: 1; }}
  .crow {{ display: flex; gap: 6mm; border-bottom: 1px solid #eef0f3; padding: 8px 0; }}
  .crow dt {{ width: 26mm; flex: none; color: #7a7f8a; font-size: 9pt; }}
  .crow dd {{ margin: 0; font-size: 10pt; }}
  ul.ask {{ margin: 10px 0 0; padding-left: 16px; font-size: 9.4pt; }}
  .pagefoot {{ position: fixed; bottom: 3mm; left: 0; right: 0; font-size: 7.6pt; color: #b3b8c0; display: flex; justify-content: space-between; }}
</style>
</head>
<body>

<section class="cover">
  <div class="top"><span>Portfolio 2026</span><span>Vocalist · Vocal Director · Label Founder</span></div>
  <div class="mid">
    <div class="txt">
      <div class="role">ROCK / METAL VOCALIST</div>
      <h1>남요한</h1>
      <div class="en">John Nam</div>
      <p class="lede">{E(lede)}</p>
    </div>
    <img class="pic" src="assets/hero.jpg" alt="">
  </div>
  <div class="foot"><span><a href="mailto:dygks2458@naver.com">dygks2458@naver.com</a> · <a href="http://qr.kakao.com/talk/VdOYDuCI7XMpGbgchHMVMVo14fs-">카카오톡 metalvocalist</a></span><a href="https://koreametalvocal.github.io">koreametalvocal.github.io</a></div>
</section>

<section class="sec">
  <div class="sechead"><span class="num">01</span><h2>프로필</h2></div>
  <div class="prose">{prose_html}<div class="sig">{E(sig_txt)}</div></div>
  <div class="stats">{stat_html}</div>
  <div class="cols">
    <div><dl class="facts">{facts_html}</dl></div>
    <div>
      <h3 class="bh">Band History</h3>
      <table class="bands">{bands_html}</table>
    </div>
  </div>
</section>

<section class="sec">
  <div class="sechead"><span class="num">02</span><h2>경력 <span style="font-size:10pt;color:#7a7f8a;font-weight:600">공연 · 레슨 · 디렉팅 16년</span></h2></div>
  {career_html}
</section>

<section class="sec">
  <div class="sechead"><span class="num">03</span><h2>미디어 · 보도</h2></div>
  <div class="links">{media_html}</div>
  <table class="press">{press_html}</table>
</section>

<section class="sec music">
  <div class="sechead"><span class="num">04</span><h2>음악</h2></div>
  <p style="font-size:9.4pt;color:#4a4f59;margin-bottom:10px">밴드 Lost Parts의 곡과 참여한 곡입니다. 음원은 아래 링크에서 들으실 수 있습니다.</p>
  <div class="tracks">{tracks_html}</div>
  <p class="note">Lost Parts — <a href="https://lostparts1.bandcamp.com/track/components">Components</a> · <a href="https://lostparts1.bandcamp.com/track/shape">Shape</a> (Bandcamp · <a href="https://linktr.ee/Lostparts">linktr.ee/Lostparts</a>) · Kootriever — <a href="https://open.spotify.com/track/5HNWkFCUE9Zgm05iEnZeU1">Moon</a> (feat. 타루, 남요한, 2026.10.15)</p>
</section>

<section class="sec end">
  <div class="sechead"><span class="num">05</span><h2>섭외 · 문의</h2></div>
  <dl class="contact">
    <div class="crow"><dt>이메일</dt><dd><a href="mailto:dygks2458@naver.com">dygks2458@naver.com</a></dd></div>
    <div class="crow"><dt>카카오톡</dt><dd><a href="http://qr.kakao.com/talk/VdOYDuCI7XMpGbgchHMVMVo14fs-">metalvocalist (1:1 오픈채팅)</a></dd></div>
    <div class="crow"><dt>인스타그램</dt><dd><a href="https://www.instagram.com/music_nam/">@music_nam</a> · 4만 팔로워</dd></div>
    <div class="crow"><dt>스레드</dt><dd><a href="https://www.threads.com/@music_nam">@music_nam</a> · ‘메탈좌’ 8.1K+</dd></div>
    <div class="crow"><dt>유튜브</dt><dd><a href="https://www.youtube.com/XENONBAND">youtube.com/XENONBAND</a></dd></div>
    <div class="crow"><dt>사이트</dt><dd><a href="https://koreametalvocal.github.io">koreametalvocal.github.io</a></dd></div>
  </dl>
  <ul class="ask">
    <li>밴드·세션·코러스 공연 및 페스티벌 섭외</li>
    <li>방송·기업·오디오북 녹음 디렉팅 및 믹싱</li>
    <li>보컬 레슨 · 진로 강의 · 심사위원</li>
    <li>레이블 · 페스티벌 기획 협업</li>
  </ul>
</section>

</body>
</html>
"""

(ROOT / "portfolio-print.html").write_text(page, encoding="utf-8")
print("wrote", ROOT / "portfolio-print.html", len(page), "bytes")
