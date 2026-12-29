"""Render the three static Night Run guides from the course played in night.js."""
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATE = '2026-12-29'
SCRIPT = (ROOT / 'night.js').read_text(encoding='utf-8')
COURSE = json.loads(re.search(r'export const course = (\[.*?\]);', SCRIPT, re.S)[1])
CUE = float(re.search(r'export const cueSeconds = ([\d.]+);', SCRIPT)[1])
LANGS = {'zh-Hant': ('', 'zh_TW', '繁中'), 'en': ('en/', 'en_US', 'EN'), 'ja': ('ja/', 'ja_JP', '日本語')}

COPY = {
    'zh-Hant': dict(
        title='Roadster Rush 霓虹夜航攻略｜8 個光環路線圖與 JET 起飛時機',
        heading='霓虹夜航路線圖', guide='高分攻略', play='挑戰霓虹夜航',
        desc='整理 Roadster Rush 霓虹夜航 2 公里賽道的 8 個光環位置。依車速試算 JET 起飛距離，練習最後兩次換道，單趟集滿 8 環解鎖極光紫車漆。',
        lead='第一個藍環就在起跑車道。先直走，等到第二個金環再起飛。這條 2 公里的海灣大橋沒有車流，可以專心練換道和降落。',
        alt='Roadster Rush 夜航實機畫面，白色跑車沿海灣大橋接近第一個藍色光環',
        map='8 個光環分別在哪條車道？',
        key='從左到右依序是第 1 到第 4 車道。遊戲上方的白線是你的位置，亮色方塊是目標。藍環貼地通過，金環要飛起來。',
        road='貼地', jet='起飛', lane='第 {} 車道',
        notes=['從第 2 車道出發，先別轉向。', '保持原車道。看到 JET ↑ 就按住，穿過金環後放開。',
               '落地後往右換一條車道，讓 JET 回充。', '靠右到第 4 車道，對準後再飛，避免擦到護欄。',
               '放開 JET，往左回到第 3 車道。', '再向左一條，起飛後保持直線。',
               '往左切到最內側。拿到藍環就準備連換兩道。', '向右換到第 2 車道，車身穩定後再向右到第 3 車道。飛過最後一環，剩下 160 公尺可全力加速。'],
        timing='距離金環多遠要按 JET？',
        explain='當你離金環約 1.2 秒時，儀表會從 AIR 切換成 JET ↑。車速 225 km/h 時大約是 75 公尺，開 BOOST 時提示會提早。拖動滑桿試算起飛距離。',
        speed='車速', lift='起飛提示', controls='如何穩定換道和落地？',
        steer='手機按螢幕左右半邊轉向，按住左下角 JET 起飛。電腦用 ← → 轉向，按住 ↑ 起飛。建議先在設定選「車道切換」，每次輕點換一條車道。夜航有自動扶正，空中也可修正方向。',
        height='車身中心要在目標車道內。金環要求離地至少 3 公尺，藍環要在 2.2 公尺以下。過環會補充 30 點 JET 和 15 點 BOOST，上限各為 100。漏掉一環仍可繼續完賽。',
        reward='如何解鎖極光紫？',
        rank='拿到 4 環是銅牌，6 環是銀牌。單趟 8 環拿金牌，完賽後回主選單就能選極光紫。排行榜先比集環數，再比誰用時短，前五名存在目前的瀏覽器。暫停和重新起跑倒數不計時。'),
    'en': dict(
        title='Roadster Rush Night Run Guide – All 8 Rings and JET Timing',
        heading='Night Run lane map', guide='Scoring guide', play='Play Night Run',
        desc='Find all eight rings on the 2 km Night Run in Roadster Rush. Check the lane map, calculate your JET cue by speed and unlock Aurora Violet paint.',
        lead='Your first blue ring is straight ahead. Save your first flight for the second ring. With no traffic on this 2 km bridge you can focus on lane changes and landings.',
        alt='A white Roadster approaching the first blue ring on a coastal bridge at night in Roadster Rush',
        map='Which lane is each ring in?',
        key='Count lanes from left to right. The white underline on the dashboard marks your lane. The lit block marks the target. Stay low for blue and fly for gold.',
        road='Road', jet='Fly', lane='Lane {}',
        notes=['Start in lane 2 and drive straight.', 'Stay in lane 2. Hold JET when you see JET ↑ and release it after the ring.',
               'Move one lane right after landing. Let JET recharge on the road.', 'Move right to lane 4. Line up before takeoff to avoid the barrier.',
               'Release JET and move one lane left.', 'Move left again. Hold a straight line as you fly.',
               'Move to the far left. Prepare for two quick lane changes after this ring.', 'Move right to lane 2, settle, then move right again to lane 3. Fly through the ring and use BOOST for the last 160 m.'],
        timing='How early should I press JET?',
        explain='AIR changes to JET ↑ about 1.2 seconds before a gold ring. At 225 km/h that gives you about 75 metres. BOOST moves the cue farther back. Try a different speed below.',
        speed='Speed', lift='JET cue', controls='How do I land in the right lane?',
        steer='On mobile, steer on either side of the screen and hold JET at the bottom left to fly. On a keyboard, steer with ← → and hold ↑ for JET. Try Lane switch in Settings to move one lane per tap. Night Run keeps the car upright while you steer in midair.',
        height='Keep the centre of the car in the target lane. Reach at least 3 m for gold and stay at or below 2.2 m for blue. Each hit restores 30 JET and 15 BOOST, up to 100 each. You can still finish after a miss.',
        reward='How do I unlock Aurora Violet?',
        rank='Four rings earn bronze and six earn silver. Collect all eight in one run for gold and select Aurora Violet in the garage after finishing. More rings win, with the faster time breaking ties. This browser keeps your top five. Pauses and restart countdowns do not count toward your time.'),
    'ja': dict(
        title='Roadster Rush ナイトラン攻略｜全8リングの車線とジェットの使い方',
        heading='ナイトランのコース図', guide='ハイスコア攻略', play='ナイトランに挑戦',
        desc='Roadster Rush のナイトランで全8個のリングを集めるための車線と距離を紹介。速度ごとの離陸の目安や、オーロラパープルの解除条件も確認できます。',
        lead='最初の青いリングはスタート位置の正面です。2 個目の金色のリングまで飛ばずに進みましょう。全長 2 km の海上橋には他の車がいないので、車線変更や着地の練習にぴったりです。',
        alt='Roadster Rush の夜の海上橋で白いスポーツカーが最初の青いリングに近づくゲーム画面',
        map='8 個のリングの位置は？',
        key='左から順に第 1 ～ 第 4 車線です。画面上部の白い下線は自分の位置、光る枠は次の目標です。青は地上、金は空中で通過します。',
        road='地上', jet='飛行', lane='第 {} 車線',
        notes=['第 2 車線からまっすぐ進みます。', '車線を保ち、JET ↑ が出たら長押し。リングを抜けたら離します。',
               '着地後に右へ 1 車線移動。地上を走って燃料を回復します。', '右端の第 4 車線へ。ガードレールに触れないように位置を合わせてから飛びます。',
               'JET を離して左の第 3 車線へ戻ります。', 'もう 1 車線左に寄って、まっすぐ飛びます。',
               '左端に寄ります。通過したらすぐに右へ移る準備をしましょう。', '第 2 車線に移り、車体が安定したらもう一度右へ。第 3 車線で飛んで、残り 160 m は BOOST で加速します。'],
        timing='どのくらい手前で飛べばいい？',
        explain='金色のリングまで約 1.2 秒になると AIR が JET ↑ に変わります。時速 225 km なら約 75 m 手前です。BOOST で速くなるほど早めに表示されます。スライダーで試してみましょう。',
        speed='速度', lift='離陸の目安', controls='車線変更と着地のコツは？',
        steer='スマホは画面の左右でハンドルを切り、左下の JET を長押しして飛びます。PC は ← → で移動、↑ で飛行します。設定で「車線切替」を選ぶと 1 回のタップで 1 車線移動します。ナイトランでは空中で左右に動いても車体が自動で水平に戻ります。',
        height='車体の中心を目標の車線に合わせます。金は高さ 3 m 以上、青は 2.2 m 以下で通過しましょう。成功すると JET が 30、BOOST が 15 回復します。上限は各 100 です。取り逃しても完走できます。',
        reward='オーロラパープルの解除条件は？',
        rank='4 個で銅、6 個で銀、1 回の走行で全 8 個を集めると金メダルです。金を獲得したらガレージでオーロラパープルを選べます。リング数が同じならタイムが短い方が上位です。上位 5 件はこのブラウザに保存されます。一時停止中と再開前のカウントダウンはタイムに含まれません。'),
}


def build(lang, site):
    d = COPY[lang]
    prefix, locale, _ = LANGS[lang]
    home = f'{site}/{prefix}'
    url, image = home + 'night.html', site + '/night.jpg'
    paths = {k: f'{site}/{v[0]}night.html' for k, v in LANGS.items()}
    paths['x-default'] = paths['en']
    alternates = '\n'.join(f'<link rel="alternate" hreflang="{k}" href="{path}">' for k, path in paths.items())
    languages = ' · '.join(f'<a hreflang="{k}" href="/{v[0]}night.html">{v[2]}</a>' for k, v in LANGS.items() if k != lang)
    publisher = {'@type': 'Organization', 'name': 'Sectools.tw', 'url': 'https://sectools.tw'}
    article = {
        '@type': 'Article', 'headline': d['title'], 'description': d['desc'], 'image': image,
        'inLanguage': locale.replace('_', '-'), 'mainEntityOfPage': url, 'author': publisher, 'publisher': publisher,
        'datePublished': DATE, 'dateModified': DATE,
        'about': {'@type': 'VideoGame', '@id': home + '#game', 'name': 'Roadster Rush', 'url': home},
    }
    trail = {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Roadster Rush', 'item': home},
        {'@type': 'ListItem', 'position': 2, 'name': d['heading'], 'item': url}
    ]}
    graph = json.dumps({'@context': 'https://schema.org', '@graph': [article, trail]}, ensure_ascii=False, indent=2)
    assert len(d['notes']) == len(COURSE)
    rows = []
    for i, (metres, lane, kind) in enumerate(COURSE, 1):
        bars = ''.join('<i class="on"></i>' if n == lane else '<i></i>' for n in range(1, 5))
        rows.append(f'''    <li class="{kind}" id="ring{i}">
      <a href="#ring{i}"><b>0{i}</b> {metres:,} m</a>
      <div><div class="lanes" aria-hidden="true">{bars}</div>{d['lane'].format(lane)} · {d[kind]}</div>
      <p>{escape(d['notes'][i-1])}</p>
    </li>''')
    route = '\n'.join(rows)
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{d['title']}</title>
<meta name="description" content="{d['desc']}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{url}">
{alternates}
<link rel="icon" href="/icon.svg" type="image/svg+xml">
<meta name="theme-color" content="#081426">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Roadster Rush">
<meta property="og:locale" content="{locale}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{d['title']}">
<meta property="og:description" content="{d['desc']}">
<meta property="og:image" content="{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{d['alt']}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{image}">
<script type="application/ld+json">
{graph}
</script>
<link rel="stylesheet" href="/guide.css">
</head>
<body class="night">
<header class="wrap">
  <nav class="crumb"><a href="/{prefix}">Roadster Rush</a> › {d['heading']} · {languages}</nav>
  <h1>{d['heading']}</h1>
  <p class="lead">{d['lead']}</p>
  <a class="cta" href="/{prefix}#night">{d['play']} ›</a>
  <img src="/night.jpg" width="1200" height="630" fetchpriority="high" alt="{d['alt']}">
</header>
<main class="wrap">
  <h2>{d['map']}</h2>
  <p>{d['key']}</p>
  <ol class="route">
{route}
  </ol>
  <h2>{d['timing']}</h2>
  <p>{d['explain']}</p>
  <div class="calc">
    <label for="speed">{d['speed']} <output id="km" for="speed">225 km/h</output></label>
    <span>{d['lift']} <output id="cue" for="speed">75 m</output></span>
    <input id="speed" type="range" min="60" max="340" step="5" value="225">
  </div>
  <h2>{d['controls']}</h2>
  <p>{d['steer']}</p>
  <p>{d['height']}</p>
  <h2>{d['reward']}</h2>
  <p>{d['rank']}</p>
  <div class="end"><a class="cta" href="/{prefix}#night">{d['play']} ›</a><br><a href="guide.html">{d['guide']}</a></div>
</main>
<script>
const speed = document.getElementById('speed');
function update() {{
  document.getElementById('km').value = speed.value + ' km/h';
  document.getElementById('cue').value = Math.round(speed.value / 3.6 * {CUE}) + ' m';
}}
speed.addEventListener('input', update);
update();
</script>
</body>
</html>
'''
