# Roadster Rush 極速電能狂飆 🏎️⚡

免費 3D 網頁賽車遊戲。在台 61 線西濱快速公路風格的海岸大橋上，駕駛電動超跑擦身超車、噴射飛行，挑戰無盡模式、60 秒衝刺或 2 公里霓虹夜航，也能切到休閒兜風，掛著看風景。

**▶ 立即遊玩：<https://tesla-roadster.sectools.tw/>**　｜　📖 [完整攻略](https://tesla-roadster.sectools.tw/guide.html)

🌏 [English](https://tesla-roadster.sectools.tw/en/) ・ [日本語](https://tesla-roadster.sectools.tw/ja/)

![Roadster Rush](og.jpg)

## 遊戲模式

- **無盡模式**沒有時間限制。跑過 1 公里開始遇到三寶，3 公里後留意逆向車。
- **[60 秒衝刺](https://tesla-roadster.sectools.tw/#sprint)** 從 GO 計時，暫停與恢復倒數不扣秒。第一道光門在 160 公尺，之後每 300 公尺換一條車道。穿門拿 500 基礎分並延續連擊。撞車會提早結算。
- **[霓虹夜航](https://tesla-roadster.sectools.tw/#night)** 在無車流的海灣大橋上飛行集環。藍環貼地，金環起飛，單趟 8 環解鎖極光紫。排行榜先比環數，同環數比完賽時間。[查看車道與起飛距離試算](https://tesla-roadster.sectools.tw/night.html)
- **[休閒兜風](https://tesla-roadster.sectools.tw/#chill)** 由車子自動駕駛，沒有分數和撞車。六種鏡頭（C）、日夜循環（T）、全螢幕（F），拖曳可環繞車子。可以直接選擇[白天](https://tesla-roadster.sectools.tw/#chill-day)、[夕陽](https://tesla-roadster.sectools.tw/#chill-sunset)或[夜景](https://tesla-roadster.sectools.tw/#chill-night)。詳見[介紹頁](https://tesla-roadster.sectools.tw/chill.html)。
- 三種競速模式各自保留本機前五名，原有紀錄保留在無盡模式。車色和成就共用。

## 玩法

| | 電腦 | 手機 |
|---|---|---|
| 轉向 / 變換車道 | ← → 或 A / D | 按住螢幕左 / 右半邊 |
| 🚀 噴射推進器（飛起來！） | ↑、W 或 J | 左下角 JET 按鈕 |
| BOOST 加速 | Space 或 Shift | 右下角 BOOST 按鈕 |
| 煞車 | ↓ 或 S | — |
| 空中翻滾（無盡與衝刺） | 飛起來時按 ← → | 飛起來時按住左 / 右 |
| 暫停 / 靜音 | P / M | 右上角按鈕 |

## 無盡與衝刺得分

- **NEAR MISS / SUPER CLOSE**：高速貼近其他車輛超車
- **COMBO**：金色計時條顯示剩餘時間。4 秒內接下一招可提高倍數，擦撞護欄會中斷
- **跳台**：滯空時間、JUMP OVER 飛越車輛、BARREL ROLL 空中翻滾
- **BOOST PAD**：藍色加速墊補充電量
- **閃過三寶**：後段出現頭頂「三寶」標誌的車（龜速占內線、突然切入、急煞、蛇行、3 km 後還有逆向車），閃過分數加倍
- **FLIGHT**：按住噴射推進器懸浮飛行（致敬 Roadster 的 SpaceX 套件），飛越車流；燃料在地面自動回充，擦身超車也會補充

首次進入無盡模式會播放開場特技，可點擊略過。衝刺和夜航模式直接進入倒數。夜航可在空中轉向，放開 JET 會自動扶正。

10 個成就可在開始畫面查看；最佳紀錄達標可解鎖車色（烈焰紅、午夜黑、深海藍、香檳金、星際銀），遊戲結束可分享或下載成績圖。

## 技術

- 遊戲主程式 `index.html`、夜航路線 `night.js` 和海灣光影 `harbor.js` 使用 [Three.js](https://threejs.org/) r160（CDN 載入）
- 道路、橋梁、車輛與音效（Web Audio）由程式生成。`roadster.js` 建立車身曲面、玻璃、輪組與燈具，`pavement.js` 負責路面材質、輪跡與接縫。
- 海灣三個時段的全景（`harbor-day.jpg`、`harbor-sunset.jpg`、`harbor.jpg`）及柏油紋理（`asphalt.jpg`）由 AI 生成。遊戲按需載入虛構海景，水波與環境反射由 WebGL 計算。
- Sky 大氣散射、PMREM 環境反射、陰影、Bloom 光暈
- PWA：可「加入主畫面」全螢幕遊玩
- 低效能裝置自動切換流暢模式，右上角可手動切換 HD / SD。SD 會停用擴散光環和第二層光軌，設定也可關閉震動與閃光。

在專案根目錄執行 `python3 -m http.server 8000 --bind 127.0.0.1`，瀏覽 [本機首頁](http://127.0.0.1:8000/)。瀏覽器需能連上 Three.js 與字型服務。

### 多語系

`index.html`（繁中）是首頁翻譯來源，`en/index.html` 與 `ja/index.html` 由腳本產生，**不要直接改**。修改遊戲後執行：

```bash
python3 build-i18n.py
python3 check-site.py
```

夜航攻略的三語文字在 `night-guide.py`，建置時從 `night.js` 讀取路線和起飛提示秒數並產生三頁 `night.html`。修改賽道時請一併核對每環的操作提示。可用 `/#night`、`/#chill-night` 測試夜航與夜間兜風，並用 `/night.html#ring8` 確認漏環連結。

新增或改寫介面文字時，要同步更新 `build-i18n.py` 裡的 `STRINGS` 翻譯表；找不到原文時腳本會直接報錯，避免漏翻。攻略頁 `guide.html` 與休閒兜風介紹頁 `chill.html`（以及 `en/`、`ja/` 下的同名檔案）為各自獨立的內容頁，共用 `guide.css`。修改內容後記得同步更新該頁的 `dateModified` 與 `sitemap.xml` 的 `lastmod`。

### 競品參考與追蹤

| 參考網站 | 觀察與採用方式 |
|---|---|
| [Highway Racer 2](https://www.crazygames.com/game/highway-racer-2) | 多種模式搭配車輛自訂。本站讓玩家在同一畫面選模式與車色。 |
| [Highway Hesi](https://www.highwayhesi.com/) | 首頁可直接閱讀計分、裝置操作與各模式規則。本站把玩法放在遊戲下方，連到同語言的攻略段落。 |
| [Drive Mad](https://poki.com/en/g/drive-mad) | 限時目標有可見的倒數條，失敗後能快速重試。本站用金色時間條顯示連擊窗口，重試保留所選模式。 |

部署後可在 Search Console 比較前後各 28 天，依語言與裝置分開看首頁和攻略的曝光、點擊與點閱率。首頁關注「免費 3D 網頁賽車」「highway racing game」「ブラウザ レースゲーム」，攻略關注光門、噴射和連擊相關查詢，夜航頁關注光環路線、JET 起飛時機和車色解鎖，休閒兜風頁關注「看風景 開車遊戲」「relaxing driving game」「癒し ドライブゲーム」。

---

非官方粉絲作品，與 Tesla, Inc. 無關。更多免費工具：[Sectools.tw](https://sectools.tw)
