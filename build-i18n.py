#!/usr/bin/env python3
"""Generate the English (en/) and Japanese (ja/) game pages and all three Night Run guides.

index.html is the single source of truth. After editing it, run:

    python3 build-i18n.py

The script swaps the <!--SEO--> head block and the <!--ABOUT--> intro panel wholesale,
then replaces every UI string listed in STRINGS. Each source string must still exist in
index.html, so a renamed or reworded string fails loudly instead of silently staying Chinese.
"""
import os
import re
import sys
import runpy

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://tesla-roadster.sectools.tw'
night = runpy.run_path(os.path.join(ROOT, 'night-guide.py'))

# (Chinese source, English, Japanese). Longer strings are applied first.
STRINGS = [
    ('https://sectools.tw/support', 'https://sectools.tw/en/support', 'https://sectools.tw/support'),
    ('小額贊助', 'Donate', '少額で応援'),
    # --- Night Run ---
    ('海灣夜景自動駕駛，拖曳畫面環繞看車。', 'Cruise the bay at night. Drag to orbit the car.', '夜の海辺を自動運転。ドラッグで車の周囲を見渡せます。'),
    ('>查看漏環位置與技巧 →<', '>See the first missed ring and tips →<', '>最初に逃したリングの位置とコツ →<'),
    ('>霓虹夜航<', '>Night Run<', '>ナイトラン<'),
    ('>夜航路線圖<', '>Night map<', '>夜のコース図<'),
    ('>2 km 飛行集環<', '>2 km · 8 rings<', '>2 km・8 リング<'),
    ('藍環貼地，金環起飛。集滿 8 環解鎖極光紫。', 'Stay low for blue, fly for gold. Get all 8 for Aurora Violet.', '青は地上、金は空中。8 個集めてオーロラパープルを獲得。'),
    ('霓虹夜航單趟集滿 8 環解鎖極光紫', 'Collect all 8 rings in one Night Run for Aurora Violet', 'ナイトランの 1 回の走行で全 8 個のリングを集めるとオーロラパープルを獲得'),
    ("'極光紫'", "'Aurora Violet'", "'オーロラパープル'"),
    ("'↓ 貼地'", "'↓ ROAD'", "'↓ 地上'"),
    ("'對準亮起的車道'", "'Aim for the lit lane'", "'光った車線に合わせよう'"),
    ("'提早按住 JET'", "'Hold JET earlier'", "'早めに JET を長押し'"),
    ("'放開 JET 降落'", "'Release JET to land'", "'JET を離して着地'"),
    # --- static HTML ---
    ('title="畫質切換"', 'title="Graphics quality"', 'title="画質切替"'),
    ('title="靜音 (M)" aria-label="靜音"', 'title="Mute (M)" aria-label="Mute"', 'title="ミュート (M)" aria-label="ミュート"'),
    ('title="暫停 (P)" aria-label="暫停"', 'title="Pause (P)" aria-label="Pause"', 'title="一時停止 (P)" aria-label="一時停止"'),
    ('aria-label="關閉"', 'aria-label="Close"', 'aria-label="閉じる"'),
    ('>點擊畫面或按任意鍵略過<', '>Tap or press any key to skip<', '>タップまたは任意のキーでスキップ<'),
    ('>成就解鎖<', '>ACHIEVEMENT<', '>実績解除<'),
    ('<span class="zh">極速電能狂飆</span>', '<span class="zh">ELECTRIC HYPERCAR RACING</span>', '<span class="zh">電動スーパーカー・レース</span>'),
    ('西濱快速公路<small>', 'West Coast<small>', '西濱快速公路<small>'),
    ('aria-label="成就"', 'aria-label="Achievements"', 'aria-label="実績"'),
    ('aria-label="分享遊戲"', 'aria-label="Share game"', 'aria-label="ゲームをシェア"'),
    ('aria-label="設定"', 'aria-label="Settings"', 'aria-label="設定"'),
    ('>成就<', '>Achievements<', '>実績<'),
    ('>設定<', '>Settings<', '>設定<'),
    ('>免費 3D 網頁賽車遊戲，擦身超車、噴射飛越車陣。<', '>Fly over traffic in a free 3D highway racing game.<', '>ジェットで車列を飛び越える無料 3D レースゲーム。<'),
    ('aria-label="遊戲模式"', 'aria-label="Game mode"', 'aria-label="ゲームモード"'),
    ('>無盡模式<', '>Endless<', '>エンドレス<'),
    ('>挑戰最遠距離<', '>Go the distance<', '>走行距離に挑戦<'),
    ('>60 秒衝刺<', '>60s Sprint<', '>60秒スプリント<'),
    ('>穿越光門搶分<', '>Score at gates<', '>ゲートで得点<'),
    ('>休閒兜風<', '>Chill Drive<', '>のんびりドライブ<'),
    ('>自動駕駛，放著看風景<', '>Autopilot and scenery<', '>自動運転で景色を楽しむ<'),
    ('title="切換鏡頭 (C)"', 'title="Change camera (C)"', 'title="カメラ切替 (C)"'),
    ('title="切換時段 (T)"', 'title="Change time of day (T)"', 'title="時間帯の切替 (T)"'),
    ('title="全螢幕 (F)" aria-label="全螢幕"', 'title="Full screen (F)" aria-label="Full screen"', 'title="全画面 (F)" aria-label="全画面"'),
    ('title="離開 (Esc)" aria-label="離開"', 'title="Exit (Esc)" aria-label="Exit"', 'title="終了 (Esc)" aria-label="終了"'),
    ('>高分攻略<', '>Scoring guide<', '>攻略ガイド<'),
    ('>玩法介紹 ', '>How to play ', '>遊び方 '),
    ('>↑ 回到遊戲<', '>↑ Back to game<', '>↑ ゲームに戻る<'),
    ('>完整遊戲攻略 →<', '>Full game guide →<', '>攻略ガイドを読む →<'),
    ('>啟動疑難排解<', '>Loading help<', '>起動できないときは<'),
    ('</kbd>轉向<', '</kbd>Steer<', '</kbd>ハンドル<'),
    ('</kbd>噴射飛行<', '</kbd>Fly<', '</kbd>飛行<'),
    ('</kbd>煞車<', '</kbd>Brake<', '</kbd>ブレーキ<'),
    ('>按左右轉向<', '>Hold left or right to steer<', '>左右を長押しで操作<'),
    ('>JET 飛行<', '>JET to fly<', '>JET で飛行<'),
    ('>BOOST 加速<', '>BOOST for speed<', '>BOOST で加速<'),
    ("'對準青色光門，貼地穿過 +500'", "'Drive through cyan gates for +500'", "'水色のゲートをくぐって +500'"),
    ("'完成 60 秒衝刺！'", "'60-second sprint complete!'", "'60 秒スプリント完走！'"),
    ('>載入中…<', '>Loading…<', '>読み込み中…<'),
    ('>更多工具 Sectools.tw<', '>More tools: Sectools.tw<', '>便利ツール Sectools.tw<'),
    ('>分享遊戲<', '>Share<', '>シェア<'),
    ('>回主選單<', '>Main menu<', '>メインメニュー<'),
    ('<b>操控模式</b><span>車道切換：點一下剛好換一條車道</span>', '<b>Controls</b><span>Lane switch: one tap moves exactly one lane</span>', '<b>操作モード</b><span>車線切替：1回押すとちょうど1車線移動</span>'),
    ('>自由轉向<', '>Free steer<', '>フリー操作<'),
    ('>車道切換<', '>Lane switch<', '>車線切替<'),
    ('<b>背景音樂</b><span>synthwave 配樂</span>', '<b>Music</b><span>Synthwave soundtrack</span>', '<b>BGM</b><span>シンセウェイヴ BGM</span>'),
    ('<b>音效</b><span>引擎、風切、特技音效</span>', '<b>Sound effects</b><span>Engine, wind and stunt sounds</span>', '<b>効果音</b><span>エンジン・風・技の音</span>'),
    ('<b>畫面震動與閃光</b><span>容易暈 3D 可以關閉</span>', '<b>Screen shake & flashes</b><span>Turn off if you get motion sick</span>', '<b>画面の揺れ・フラッシュ</b><span>3D 酔いしやすい方はオフに</span>'),
    ('<b>手機震動回饋</b><span>擦身、落地、撞車時震動</span>', '<b>Vibration</b><span>On near misses, landings and crashes</span>', '<b>バイブレーション</b><span>ニアミス・着地・衝突時に振動</span>'),
    ('<p class="reason">暫停中</p><button class="btn" id="resumeBtn">繼續</button>', '<p class="reason">Paused</p><button class="btn" id="resumeBtn">Resume</button>', '<p class="reason">一時停止中</p><button class="btn" id="resumeBtn">再開</button>'),
    ('<p class="reason" id="reason">撞車了！</p>', '<p class="reason" id="reason">You crashed!</p>', '<p class="reason" id="reason">クラッシュ！</p>'),
    ('>SCORE 分數<', '>SCORE<', '>SCORE スコア<'),
    ('<div class="l">距離</div>', '<div class="l">Distance</div>', '<div class="l">距離</div>'),
    ('<div class="l">極速 km/h</div>', '<div class="l">Top km/h</div>', '<div class="l">最高 km/h</div>'),
    ('<div class="l">擦身</div>', '<div class="l">Near misses</div>', '<div class="l">ニアミス</div>'),
    ('>再來一次<', '>Play again<', '>もう一度<'),
    ('>分享成績<', '>Share score<', '>スコアをシェア<'),
    ('>存成績圖<', '>Save score image<', '>画像を保存<'),
    ('<b>喜歡這個遊戲嗎？</b><span>Sectools.tw 還有更多免費實用小工具，免安裝、打開就能用</span>',
     '<b>Enjoyed the game?</b><span>Sectools.tw has more free, no-install tools you can use right in your browser</span>',
     '<b>このゲーム、気に入りましたか？</b><span>Sectools.tw にはインストール不要の無料ツールがたくさんあります</span>'),
    ('>去逛逛 →<', '>Visit →<', '>見てみる →<'),
    ('>本機排行榜 TOP 5<', '>Your top 5 (this device)<', '>この端末の TOP 5<'),
    ('>無法啟動 3D<', '>Unable to start 3D<', '>3D を起動できません<'),
    ('>重新載入<', '>Reload<', '>再読み込み<'),
    ('Roadster Rush 是一款免費 3D 網頁賽車遊戲，需要啟用 JavaScript 才能遊玩。', 'Roadster Rush is a free 3D browser racing game. Please enable JavaScript to play.', 'Roadster Rush は無料の 3D ブラウザレースゲームです。プレイするには JavaScript を有効にしてください。'),
    # --- boot diagnostics ---
    ("'瀏覽器的 3D 加速目前無法使用'", "'3D acceleration is unavailable in this browser'", "'ブラウザの 3D アクセラレーションが使用できません'"),
    ("'你的瀏覽器支援 WebGL，但現在被停用了，通常是「硬體加速」被關掉，或顯示卡被瀏覽器封鎖。<ol>'",
     "'Your browser supports WebGL, but it is currently disabled — usually hardware acceleration is turned off or the GPU is blocklisted.<ol>'",
     "'ブラウザは WebGL に対応していますが、現在無効になっています。多くの場合、ハードウェアアクセラレーションがオフか、GPU がブロックされています。<ol>'"),
    ("'<li>Chrome：開啟 <code>設定 → 系統</code>，打開「<b>可用時使用圖形加速功能</b>」，按「重新啟動」</li>'",
     "'<li>Chrome: open <code>Settings → System</code>, turn on “<b>Use graphics acceleration when available</b>”, then Relaunch</li>'",
     "'<li>Chrome：<code>設定 → システム</code> で「<b>グラフィック アクセラレーションが使用可能な場合は使用する</b>」をオンにして再起動</li>'"),
    ("'<li>在網址列輸入 <code>chrome://gpu</code>，看 WebGL 那一行是否顯示 Hardware accelerated</li>'",
     "'<li>Open <code>chrome://gpu</code> and check that WebGL says Hardware accelerated</li>'",
     "'<li>アドレスバーに <code>chrome://gpu</code> と入力し、WebGL が Hardware accelerated か確認</li>'"),
    ("'<li>更新顯示卡驅動程式，或換 Edge / Safari / Firefox 試試</li></ol>'", "'<li>Update your graphics driver, or try Edge / Safari / Firefox</li></ol>'", "'<li>グラフィックドライバーを更新するか、Edge / Safari / Firefox をお試しください</li></ol>'"),
    ("'遊戲引擎載入失敗'", "'The game engine failed to load'", "'ゲームエンジンの読み込みに失敗しました'"),
    ("'無法從網路下載 3D 引擎（Three.js）。<ol>'", "'Could not download the 3D engine (Three.js).<ol>'", "'3D エンジン（Three.js）をダウンロードできませんでした。<ol>'"),
    ("'<li>確認網路連線正常後重新載入</li>'", "'<li>Check your connection and reload</li>'", "'<li>ネット接続を確認して再読み込み</li>'"),
    ("'<li>若有廣告封鎖或公司防火牆，請允許 <code>cdn.jsdelivr.net</code></li>'", "'<li>If you use an ad blocker or firewall, allow <code>cdn.jsdelivr.net</code></li>'", "'<li>広告ブロッカーやファイアウォールで <code>cdn.jsdelivr.net</code> を許可</li>'"),
    ("'<li>關閉可能干擾的瀏覽器擴充功能後再試</li></ol>'", "'<li>Disable browser extensions that may interfere and try again</li></ol>'", "'<li>干渉する可能性のある拡張機能を無効にして再試行</li></ol>'"),
    ("'詳細錯誤：'", "'Details: '", "'詳細：'"),
    # --- 三寶 tag (canvas) ---
    ("g.font = `900 60px ${ZH}`; g.fillText('三寶', w / 2, h / 2 + 3);",
     "g.font = '44px \"Russo One\",sans-serif'; g.fillText('BAD DRIVER', w / 2, h / 2 + 3, w - 34);",
     "g.font = `900 46px ${ZH}`; g.fillText('危険運転', w / 2, h / 2 + 3, w - 34);"),
    # --- chill mode ---
    ("'自動運鏡'", "'Auto camera'", "'自動カメラ'"),
    ("'車尾跟拍'", "'Chase'", "'後方から'"),
    ("'車頭回望'", "'Front'", "'正面から'"),
    ("'車側海景'", "'Coast side'", "'海沿い'"),
    ("'海上遠眺'", "'From the sea'", "'海上から'"),
    ("'空拍視角'", "'Aerial'", "'空撮'"),
    ("'日夜循環'", "'Day cycle'", "'昼夜サイクル'"),
    ("'白天'", "'Day'", "'昼'"),
    ("'夕陽'", "'Sunset'", "'夕暮れ'"),
    ("'星空'", "'Starlight'", "'星空'"),
    # --- achievements ---
    ("['near', '第一次擦身', '完成一次 NEAR MISS']", "['near', 'First Near Miss', 'Pull off a NEAR MISS']", "['near', '初ニアミス', 'NEAR MISS を1回達成']"),
    ("['combo5', '連擊大師', 'COMBO 達到 ×5']", "['combo5', 'Combo Master', 'Reach a ×5 COMBO']", "['combo5', 'コンボマスター', 'COMBO ×5 を達成']"),
    ("['fly', '起飛！', '用噴射推進器飛起來']", "['fly', 'Liftoff!', 'Fly with the thrusters']", "['fly', 'リフトオフ！', 'ジェットで飛行する']"),
    ("['roll', '空中翻滾', '完成一次 BARREL ROLL']", "['roll', 'Barrel Roller', 'Land a BARREL ROLL']", "['roll', 'バレルロール', 'BARREL ROLL を決める']"),
    ("['over', '飛越車頂', '完成一次 JUMP OVER']", "['over', 'Over the Top', 'JUMP OVER another car']", "['over', '車越え', 'JUMP OVER を達成']"),
    ("['sb10', '三寶剋星', '單局閃過 10 台三寶']", "['sb10', 'Bad Driver Buster', 'Dodge 10 bad drivers in one run']", "['sb10', '危険運転キラー', '1回で危険運転車を10台かわす']"),
    ("['wrong', '死裡逃生', '閃過逆向車']", "['wrong', 'Close Call', 'Dodge a wrong-way driver']", "['wrong', '九死に一生', '逆走車をかわす']"),
    ("['km5', '長途旅行', '單局跑完 5 km']", "['km5', 'Road Trip', 'Drive 5 km in one run']", "['km5', 'ロングドライブ', '1回で 5 km 走る']"),
    ("['speed400', '光速', '時速突破 400 km/h']", "['speed400', 'Light Speed', 'Break 400 km/h']", "['speed400', '光速', '時速 400 km/h 突破']"),
    ("['score20k', '公路之王', '單局拿到 20,000 分']", "['score20k', 'King of the Road', 'Score 20,000 in one run']", "['score20k', '公道の王', '1回で 20,000 点']"),
    ("`成就 ${achv.size}/${ACHV.length}`", "`Achievements ${achv.size}/${ACHV.length}`", "`実績 ${achv.size}/${ACHV.length}`"),
    ("`已解鎖 ${achv.size} / ${ACHV.length}`", "`Unlocked ${achv.size} / ${ACHV.length}`", "`解除済み ${achv.size} / ${ACHV.length}`"),
    # --- first-run hints ---
    ("isTouch ? '按住螢幕左右半邊變換車道' : '用 ← → 變換車道'", "isTouch ? 'Hold the left / right half of the screen to change lanes' : 'Use ← → to change lanes'", "isTouch ? '画面の左右を長押しで車線変更' : '← → で車線変更'"),
    ("'貼著其他車超車 = NEAR MISS 加分'", "'Pass cars closely for NEAR MISS points'", "'他の車スレスレで追い越すと NEAR MISS'"),
    ("isTouch ? '按住左下 JET 飛起來，越過車陣！' : '按住 ↑ 啟動噴射推進器，飛越車陣！'", "isTouch ? 'Hold JET (bottom left) to fly over traffic!' : 'Hold ↑ to fire the thrusters and fly over traffic!'", "isTouch ? '左下の JET 長押しで車列を飛び越えろ！' : '↑ 長押しでジェット噴射、車列を飛び越えろ！'"),
    ("isTouch ? '右下 BOOST 全速衝刺' : '按 SPACE 啟動 BOOST 全速衝刺'", "isTouch ? 'BOOST (bottom right) for full speed' : 'Press SPACE to BOOST'", "isTouch ? '右下の BOOST で全開加速' : 'SPACE で BOOST 全開'"),
    ("'頭頂「三寶」的車特別危險，閃過分數加倍'", "'Cars tagged BAD DRIVER are dangerous — dodging them scores double'", "'「危険運転」の車は要注意、かわすとスコア2倍'"),
    # --- best / unlocks / reasons / popups ---
    ("`最佳紀錄 ${value.toLocaleString()}`", "`Best ${value.toLocaleString()}`", "`ベスト ${value.toLocaleString()}`"),
    ("'解鎖新車色：' + unlocked.map(p => p.name).join('、') + '！'", "'New paint unlocked: ' + unlocked.map(p => p.name).join(', ') + '!'", "'新しいカラー解除：' + unlocked.map(p => p.name).join('、') + '！'"),
    ("popup('NIGHT DRIVE', '夜幕降臨', 'cyan')", "popup('NIGHT DRIVE', 'Night has fallen', 'cyan')", "popup('NIGHT DRIVE', '夜になった', 'cyan')"),
    ("popup('THRUSTERS!', '噴射推進器啟動', 'cyan')", "popup('THRUSTERS!', 'Cold-gas thrusters engaged', 'cyan')", "popup('THRUSTERS!', 'ジェット噴射', 'cyan')"),
    ("crash('落地翻車了！')", "crash('Flipped on landing!')", "crash('着地失敗！')"),
    ("crash('飛出護欄了！')", "crash('Flew off the bridge!')", "crash('ガードレールの外へ！')"),
    ("popup('驚險落地！', '車身歪了，速度降低', 'red')", "popup('SKETCHY LANDING!', 'Crooked touchdown, speed lost', 'red')", "popup('ギリギリ着地！', '車体が傾いて減速', 'red')"),
    ("crash('撞上車了！', c)", "crash('You hit a car!', c)", "crash('車に衝突！', c)"),
    ("label = '閃過逆向車！'", "label = 'DODGED WRONG-WAY!'", "label = '逆走車回避！'"),
    ("label = close ? '極限閃過三寶！' : '閃過三寶'", "label = close ? 'BAD DRIVER — SUPER CLOSE!' : 'DODGED BAD DRIVER'", "label = close ? '危険運転をギリギリ回避！' : '危険運転を回避'"),
    ("popup('逆向車！', '快閃開', 'red')", "popup('WRONG-WAY DRIVER!', 'Get out of the way', 'red')", "popup('逆走車！', 'よけろ！', 'red')"),
    ("popup('三寶出沒！', '小心切入、急煞、蛇行', 'red')", "popup('BAD DRIVERS AHEAD!', 'Watch for cut-ins, brake checks, weaving', 'red')", "popup('危険運転車 出現！', '割り込み・急ブレーキ・蛇行に注意', 'red')"),
    ("popup('三寶切入！', '', 'red')", "popup('CUT-IN!', '', 'red')", "popup('割り込み！', '', 'red')"),
    ("popup('三寶急煞！', '', 'red')", "popup('BRAKE CHECK!', '', 'red')", "popup('急ブレーキ！', '', 'red')"),
    # --- toasts / quality ---
    ("toast('已自動切換為流暢畫質（右上角可切回 HD）')", "toast('Switched to smooth mode (tap HD at the top right to switch back)')", "toast('軽量モードに切り替えました（右上の HD で戻せます）')"),
    ("toast(quality === 'high' ? '高畫質 HD' : '流暢模式 SD')", "toast(quality === 'high' ? 'High quality (HD)' : 'Smooth mode (SD)')", "toast(quality === 'high' ? '高画質 HD' : '軽量モード SD')"),
    ("toast('已複製分享連結！')", "toast('Share link copied!')", "toast('シェア用リンクをコピーしました！')"),
    # --- paints ---
    ("name: '珍珠白'", "name: 'Pearl White'", "name: 'パールホワイト'"),
    ("name: '烈焰紅'", "name: 'Flame Red'", "name: 'フレイムレッド'"),
    ("name: '午夜黑'", "name: 'Midnight Black'", "name: 'ミッドナイトブラック'"),
    ("name: '深海藍'", "name: 'Deep Blue'", "name: 'ディープブルー'"),
    ("name: '香檳金'", "name: 'Champagne Gold'", "name: 'シャンパンゴールド'"),
    ("name: '星際銀'", "name: 'Stellar Silver'", "name: 'ステラシルバー'"),
    ("`${p.name}：最佳紀錄 ${p.need.toLocaleString()} 分解鎖`", "`${p.name}: unlocks at a best score of ${p.need.toLocaleString()}`", "`${p.name}：ベスト ${p.need.toLocaleString()} 点で解除`"),
    ("`${p.name}：最佳紀錄達 ${p.need.toLocaleString()} 分解鎖`", "`${p.name}: reach a best score of ${p.need.toLocaleString()} to unlock`", "`${p.name}：ベスト ${p.need.toLocaleString()} 点で解除`"),
    ("'車色：' + PAINTS[paintIdx].name", "'Paint: ' + PAINTS[paintIdx].name", "'カラー：' + PAINTS[paintIdx].name"),
    # --- score card (canvas) ---
    ("g.fillText('極速電能狂飆', 72, 180)", "g.fillText('Electric Hypercar Racing', 72, 180)", "g.fillText('電動スーパーカー・レース', 72, 180)"),
    ("[r.dist.toFixed(2) + ' km', '距離'], [r.top + ' km/h', '極速'], r.night ? [timeLabel(r.time), 'TIME'] : [String(r.near), '擦身超車']",
     "[r.dist.toFixed(2) + ' km', 'Distance'], [r.top + ' km/h', 'Top speed'], r.night ? [timeLabel(r.time), 'TIME'] : [String(r.near), 'Near misses']",
     "[r.dist.toFixed(2) + ' km', '距離'], [r.top + ' km/h', '最高速度'], r.night ? [timeLabel(r.time), 'TIME'] : [String(r.near), 'ニアミス']"),
    ("g.fillText('你能超越嗎？ tesla-roadster.sectools.tw', W / 2, 1278)", "g.fillText('Can you beat it? tesla-roadster.sectools.tw', W / 2, 1278)", "g.fillText('この記録、超えられる？ tesla-roadster.sectools.tw', W / 2, 1278)"),
    ("g.fillText('更多免費工具 · Sectools.tw', W / 2, 1318)", "g.fillText('More free tools · Sectools.tw', W / 2, 1318)", "g.fillText('便利な無料ツール · Sectools.tw', W / 2, 1318)"),
    # --- share text ---
    ("`我在 Roadster Rush ${lastRun.mode}拿到 ${lastRun.score.toLocaleString()} 分，跑了 ${lastRun.dist.toFixed(2)} km！你能超越嗎？🏎️⚡`",
     "`I scored ${lastRun.score.toLocaleString()} and drove ${lastRun.dist.toFixed(2)} km in Roadster Rush (${lastRun.mode})! Can you beat it? 🏎️⚡`",
     "`Roadster Rush の${lastRun.mode}で ${lastRun.score.toLocaleString()} 点、${lastRun.dist.toFixed(2)} km 走ったよ！超えられる？🏎️⚡`"),
    ("'Roadster Rush 極速電能狂飆：開 Roadster 在夕陽海岸大橋上狂飆！🏎️⚡'", "'Roadster Rush: race an electric hypercar across a sunset ocean bridge! 🏎️⚡'", "'Roadster Rush：電動スーパーカーで夕暮れの海上橋を爆走！🏎️⚡'"),
    ("$('startLabel').textContent = 'START 出發'", "$('startLabel').textContent = 'START'", "$('startLabel').textContent = 'START スタート'"),
]

SEO = {
    'en': {
        'title': 'Roadster Rush – Free 3D Highway Racing Game Online',
        'desc': 'Play a free 3D highway game on mobile or PC. Dodge traffic, try a 60s Sprint, fly through rings in Night Run or watch the coast roll by on autopilot.',
        'og_alt': 'Roadster Rush gameplay with an electric sports car on a coastal bridge at sunset',
        'locale': 'en_US', 'in_lang': 'en', 'currency': 'USD', 'name': 'Roadster Rush',
    },
    'ja': {
        'title': 'Roadster Rush｜無料3Dレースゲーム・スマホとPCのブラウザで遊べる',
        'desc': '台湾の西海岸を電動スポーツカーで駆け抜ける無料3Dブラウザレースゲーム。ジェットで車列を飛び越え、ニアミスでコンボをつなごう。エンドレス、60秒スプリント、夜の2 kmでリングを集めるナイトラン、自動運転で景色を楽しむのんびりドライブの4モード。スマホ・PC対応、ダウンロード不要。',
        'og_alt': '夕暮れの海上橋を走る電動スポーツカーと Roadster Rush のゲーム画面',
        'locale': 'ja_JP', 'in_lang': 'ja', 'currency': 'JPY', 'name': 'Roadster Rush',
    },
}

ABOUT = {
    'en': '''
    <h2 id="aboutTitle">How to play Roadster Rush</h2>
    <p>Drive a Tesla Roadster–inspired electric sports car from sunset into the night on a bridge inspired by Taiwan’s West Coast Expressway. This free 3D racing game runs in your phone or desktop browser with no download or sign-up.</p>
    <h3>Which race should I try?</h3>
    <p><b>Endless</b> has no time limit. After the first kilometre, look for cars marked BAD DRIVER. They can cut in or brake without warning. Watch for oncoming traffic after 3 km.</p>
    <p>In <b>60s Sprint</b>, the clock starts at GO. Drive through a cyan gate near ground level for 500 base points and a fresh combo timer. A crash ends your run early. Each mode saves its own top five scores. Paints carry over to every mode. <a href="guide.html#sprint">Plan your first sprint</a>.</p>
    <p>Practice flying without traffic in <b>Night Run</b>. Stay low for blue rings and hold JET to reach gold ones. Collect all eight on the 2 km course for Aurora Violet paint. A faster time breaks a tie on rings. <a href="night.html">See the lane map and takeoff cues</a>.</p>
    <h3>Chill Drive: sit back and watch</h3>
    <p>Pick <b>Chill Drive</b> when you would rather not race. The car drives itself while the camera moves between the roadside, the sea and the air. Sunset turns to starlight and then to daylight, with lo-fi music playing. There is no score and no crashing, so you can leave it running while you work or study. <a href="chill.html">See the cameras and controls</a>.</p>
    <h3>Phone and keyboard controls</h3>
    <p>The car accelerates automatically. On a phone, hold the left or right half to steer, JET at bottom left to fly and BOOST at bottom right to speed up. On a keyboard, steer with ← → or A and D, fly with ↑, boost with Space, brake with ↓ and pause with P. Choose Lane switch in Settings to move one lane per tap.</p>
    <h3>How do combos work?</h3>
    <p>Pass close to a car, fly directly over it or land a barrel roll. Chain another stunt before the gold bar runs out. Four seconds without a stunt or a scrape against the barrier ends your combo.</p>
    <p><a href="guide.html#scoring">Stunt points</a> · <a href="guide.html#jet">Flight tips</a> · <a href="guide.html#unlocks">Paint unlocks</a></p>
    <h3>Common questions</h3>
    <dl>
      <dt>How can I reduce lag?</dt><dd>The game adjusts quality automatically. Tap HD at the top right to switch to SD, or turn off screen shake and flashes in Settings.</dd>
      <dt>Where are my scores saved?</dt><dd>Only in this browser. Clearing site data also clears your records.</dd>
      <dt>Is this an official Tesla game?</dt><dd>No. Roadster Rush is an unofficial fan game with no affiliation to Tesla, Inc.</dd>
    </dl>
''',
    'ja': '''
    <h2 id="aboutTitle">Roadster Rush の遊び方</h2>
    <p>台湾の西濱快速公路をモチーフにした海上橋が舞台の無料 3D レースゲームです。テスラ・ロードスター風の電動スポーツカーで、夕暮れから星空の下へ。登録もダウンロードも不要で、スマホや PC のブラウザですぐ遊べます。</p>
    <h3>3 つのモードの違いは？</h3>
    <p><b>エンドレス</b>には制限時間がありません。1 km を過ぎたら「危険運転」マークの車に注意。急な割り込みや急ブレーキに加え、3 km からは逆走車も現れます。</p>
    <p><b>60 秒スプリント</b>では GO と同時に計測開始。地面に沿って水色のゲートをくぐると基本点 500 点が入り、コンボもつながります。クラッシュした時点で終了です。上位 5 件の記録はモード別で、ボディカラーと実績は共通です。<a href="guide.html#sprint">ゲートで稼ぐコツ</a></p>
    <p><b>ナイトラン</b>は他の車がいない 2 km のコース。地上で青いリングを拾い、JET を長押しして金色のリングに飛び込みます。リングの数が同じならタイムで勝負。1 回で全 8 個集めるとオーロラパープルが手に入ります。<a href="night.html">車線と離陸のタイミングを確認</a></p>
    <h3>のんびりドライブで景色を眺める</h3>
    <p>競争に疲れたら<b>のんびりドライブ</b>へ。車は自動運転で走り、カメラは道路脇、海上、上空へと切り替わります。夕暮れから星空、そして昼へと空が移り変わり、BGM はローファイ。得点もクラッシュもないので、作業中や勉強中に流しておけます。<a href="chill.html">カメラと操作方法を見る</a></p>
    <h3>スマホとキーボードの操作方法</h3>
    <p>車は自動で加速します。スマホは画面の左右を長押しして操作し、左下の JET で飛行、右下の BOOST で加速。PC では ← → または A・D で操作し、↑ で飛行、スペースで加速、↓ でブレーキ、P で一時停止します。設定で「車線切替」を選ぶと 1 回押すごとに 1 車線ずつ移動できます。</p>
    <h3>コンボをつなぐには？</h3>
    <p>ニアミスや車の真上を飛び越えるジャンプ、空中回転を決めたら、金色のバーが消える前に次の技を決めましょう。4 秒経つか、ガードレールに擦るとコンボが切れます。</p>
    <p><a href="guide.html#scoring">得点表</a> · <a href="guide.html#jet">飛行のコツ</a> · <a href="guide.html#unlocks">カラー解除条件</a></p>
    <h3>よくある質問</h3>
    <dl>
      <dt>スマホで動作が重いときは？</dt><dd>画質は自動調整されます。右上の HD を押して SD に切り替えたり、設定で画面の揺れやフラッシュをオフにしたりできます。</dd>
      <dt>記録はどこに保存されますか？</dt><dd>このブラウザ内に保存されます。サイトデータを消すと記録も消えます。</dd>
      <dt>テスラの公式ゲームですか？</dt><dd>いいえ。Tesla, Inc. とは関係のない非公式ファンゲームです。</dd>
    </dl>
''',
}



def seo_block(lang):
    d = SEO[lang]
    url = f'{SITE}/{lang}/'
    return f'''<title>{d['title']}</title>
<meta name="description" content="{d['desc']}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="author" content="Sectools.tw">
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@graph": [
    {{
      "@type": ["VideoGame", "WebApplication"],
      "@id": "{url}#game",
      "subjectOf": [
        {{ "@type": "Article", "url": "{url}guide.html" }},
        {{ "@type": "Article", "url": "{url}chill.html" }},
        {{ "@type": "Article", "url": "{url}night.html" }}
      ],
      "name": "{d['name']}",
      "url": "{url}",
      "image": "{SITE}/og.jpg",
      "description": "{d['desc']}",
      "genre": ["Racing", "Arcade", "Endless runner", "Relaxing driving"],
      "gamePlatform": ["Web browser", "Mobile", "Desktop"],
      "applicationCategory": "GameApplication",
      "operatingSystem": "Any",
      "inLanguage": "{d['in_lang']}",
      "isAccessibleForFree": true,
      "datePublished": "2026-10-29",
      "dateModified": "2026-12-29",
      "screenshot": ["{SITE}/sprint.jpg", "{SITE}/night.jpg", "{SITE}/chill.jpg"],
      "playMode": "https://schema.org/SinglePlayer",
      "offers": {{ "@type": "Offer", "price": "0", "priceCurrency": "{d['currency']}" }},
      "publisher": {{ "@type": "Organization", "name": "Sectools.tw", "url": "https://sectools.tw" }}
    }},
    {{
      "@type": "WebSite",
      "@id": "{SITE}/#website",
      "name": "Roadster Rush",
      "alternateName": "Roadster Rush 極速電能狂飆",
      "url": "{SITE}/",
      "inLanguage": ["zh-TW", "en", "ja"],
      "publisher": {{ "@type": "Organization", "name": "Sectools.tw", "url": "https://sectools.tw" }}
    }}
  ]
}}
</script>
<meta name="theme-color" content="#2a1640">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Sectools.tw">
<meta property="og:locale" content="{d['locale']}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{d['title']}">
<meta property="og:description" content="{d['desc']}">
<meta property="og:image" content="{SITE}/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{d['og_alt']}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{d['title']}">
<meta name="twitter:description" content="{d['desc']}">
<meta name="twitter:image" content="{SITE}/og.jpg">'''


def build(src, lang):
    col = {'en': 1, 'ja': 2}[lang]
    out = src.replace('<html lang="zh-Hant">', f'<html lang="{lang}">', 1)
    for script in ('night.js', 'harbor.js', 'pavement.js', 'roadster.js'):
        out = out.replace(f"from './{script}'", f"from '../{script}'")
    # Keep fragment links and guide links local to the current language.
    out = out.replace('href="./"', 'href="../"')
    for path in ('icon.svg', 'apple-touch-icon.png', 'manifest.webmanifest', 'en/', 'ja/'):
        out = out.replace(f'href="{path}"', f'href="../{path}"')
    out = re.sub(r'<!--SEO:START-->.*?<!--SEO:END-->', lambda m: seo_block(lang), out, count=1, flags=re.S)
    out = re.sub(r'<!--ABOUT:START-->.*?<!--ABOUT:END-->', lambda m: ABOUT[lang], out, count=1, flags=re.S)
    for row in sorted(STRINGS, key=lambda r: -len(r[0])):
        zh = row[0]
        assert zh in out, f'[{lang}] source string not found (was it reworded in index.html?): {zh[:70]}'
        out = out.replace(zh, row[col])
    if lang == 'ja':
        out = out.replace('family=Russo+One&family=Noto+Sans+TC', 'family=Russo+One&family=Noto+Sans+JP:wght@500;700;900&family=Noto+Sans+TC')
        out = out.replace('"Noto Sans TC","PingFang TC"', '"Noto Sans JP","Hiragino Sans","Noto Sans TC","PingFang TC"')
    return out


def main():
    src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    for marker in ('<!--SEO:START-->', '<!--SEO:END-->', '<!--ABOUT:START-->', '<!--ABOUT:END-->'):
        assert marker in src, f'missing marker {marker} in index.html'
    for lang in ('en', 'ja'):
        os.makedirs(os.path.join(ROOT, lang), exist_ok=True)
        path = os.path.join(ROOT, lang, 'index.html')
        output = build(src, lang)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(output)
        print('wrote', os.path.relpath(path, ROOT))
    for lang, (prefix, _, _) in night['LANGS'].items():
        path = os.path.join(ROOT, prefix, 'night.html')
        output = night['build'](lang, SITE)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(output)
        print('wrote', os.path.relpath(path, ROOT))


if __name__ == '__main__':
    sys.exit(main())
