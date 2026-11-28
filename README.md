# Hello Island 英文小島

給 3–12 歲小朋友玩的英文遊戲，從幼兒園玩到小學，打開網頁就能玩，不用安裝。

**遊戲**：單字卡、Find it! 聽音找圖、Where is it? 介係詞、Pop! 戳氣球、ABC 開頭音、Read it! 認讀、Odd one out、Memory 翻翻牌、Count 數數與加減，開口說的 Say it!、Talk、Story time 故事繪本，以及 Coloring 著色畫畫。除了單字卡、故事繪本和著色，每個遊戲都有五段難度（⭐～⭐⭐⭐⭐⭐），會依孩子的表現自動升降；升到 ⭐⭐⭐⭐ 以上要一輪全對。

| 遊戲 | ⭐⭐⭐⭐ 小學低年級 | ⭐⭐⭐⭐⭐ 小學中高年級 |
|---|---|---|
| Find it! | 聽英文謎語猜東西；11–20 | 同主題四選一的謎語；21–99；「Find the red fruit」 |
| Where is it? | 自己讀句子找圖 | 看圖選正確句子，加上 between |
| Pop! | 聽字戳短單字（cat / hat / bat） | 常見字（was / saw、where / were） |
| ABC | 補中間的母音（c_t） | 聽單字，按順序拼出整個字 |
| Read it! | 自己讀謎語猜東西 | 英文問答：How old are you? / What time is it? / Who is she? |
| Odd one out | 讀字找不同 | 動腦找不同：會飛、有輪子、住在海裡、顏色 |
| Memory | 圖和字配對，6 組 | 相反詞配對（big ↔ small） |
| Count | 減法（take away） | 11–20，十個一框 |

**獎勵**：玩完一輪得到金幣，可以在商店買衣服和配件，替自己的 Q 版小人換裝。每樣東西都用英文標示，點一下會唸出來。

**開口說**：單字卡的 🎤 會錄下孩子的聲音再放給她聽；「Say it!」用語音辨識聽她說單字、片語、句子和回答問題；「Talk」是 8 個情境對話（交朋友、商店、點心、餐廳、公園、看醫生、生日、上學），⭐1–2 點選回答，⭐3 以上用說的。語音辨識需要網路，在 iPad Safari、Android Chrome 和電腦 Chrome 可用；claude.ai 版通常不能用麥克風。

**Story time 故事繪本**：5 本英文故事（三隻小豬、金髮女孩和三隻熊、小紅母雞、薑餅人、龜兔賽跑），一共 58 頁。
- 畫面上面是圖，下面是英文和中文翻譯。翻到新的一頁會自動唸，唸到哪個字，那個字就會亮起來。
- 點任何一個字可以單獨聽發音，點圖片會再唸一次這一頁。
- 按 🎤 可以錄下自己唸的聲音再放出來聽，自己唸過的頁會得到 ⭐。
- 「▶ 自動唸」會一頁一頁唸下去，自動翻頁，適合睡前聽。
- 左右滑動圖片也可以翻頁。讀完一本可以拿金幣：只聽得 5 個，每頁都自己唸最多得 10 個。

故事文字在 `assets/stories/*.json`，插圖在 `assets/stories/<id>/`（照 `故事繪本交辦手冊.md` 交給 AI 代理畫），`tools/finalize_stories.py` 負責轉檔，預覽頁是 `tools/preview.html?view=stories`。新增一本故事的步驟：寫好 JSON、加進 `index.json`、畫好圖，執行 `python tools/make_lineart.py <故事 id>` 做出著色線稿，再執行 `python build.py`。

**Coloring 著色畫畫**：5 本故事書的 63 張插圖都做成了線稿，可以著色；也可以拿一張白紙自由畫。
- 顏料桶：點一塊空白，就會塗滿那一塊。畫筆有細、中、粗三種。
- 27 種顏色（包含彩虹），點顏色會唸出英文名稱，例如 light blue、dark green。
- 顏料不會蓋掉用畫筆畫的線，所以在白紙上可以先畫一個圈圈，再把顏色倒進去。用顏料桶點畫筆的線，可以替線換顏色。
- ↩ 回上一步；🗑 全部清掉（清掉後也可以按 ↩ 拿回來）。
- 每一筆都會自動存檔，「我的畫」裡可以接著畫，最多保留 40 張。
- 一張圖第一次按 ✓ 畫好了，可以拿 5–10 個金幣。

線稿由 `tools/make_lineart.py` 從 `assets-src/stories/` 的原圖產生，放在 `assets/coloring/`。這個工具需要 numpy、scipy 和 Pillow。

## 使用方式

- 用平板的 Safari（iPad）或 Chrome（Android）打開網址，再「加入主畫面」。
- 第一次請點 ▶ 開始，讓聲音可以播放。英文發音使用裝置內建的語音。
- 家長設定：長按右上角 ⚙️ 兩秒。
- 金幣、衣服和小人外型只存在這台裝置的瀏覽器裡，不會上傳。

## 開發

- `index.html` 是主程式（也發佈在 claude.ai）。
- 改完後執行 `python build.py`，會產生 `docs/index.html`（GitHub Pages 用）和 `英文小島.html`（離線用）。
- 用照片自動產生 Q 版小人的功能只有在 claude.ai 上能用；GitHub Pages 版可以手動調整外型。

## 素材（圖片、衣服）

- 交給 Antigravity 等 AI 代理做素材：照 `素材交辦手冊.md`。
- `assets/_template/` 是參考資料，由 `node tools/make_templates.mjs` 從 `index.html` 產生（改了單字或衣服後重跑一次）。
- `python tools/check_assets.py` 檢查交件；`python -m http.server 8000` 後開 `http://localhost:8000/tools/preview.html` 預覽。
- `python tools/finalize_words.py` 把 `assets-src/words/` 的原圖去背、置中、轉成 `assets/words/*.webp`（需要 Pillow）。
- 接進遊戲：`python build.py` 會把 `assets/clothes`（衣服 SVG）、`assets/packs`（新主題）和 `assets/stories`（故事文字）寫進 `index.html` 的 `@assets:` 區塊，並把 `assets/words`、`assets/ui`、`assets/stories`、`assets/coloring` 的圖複製到 `docs/assets/`。新增或修改素材後重跑一次就好；`@assets:` 區塊不要手改。
- 遊戲裡用相對路徑 `assets/words/<slug>.webp` 載入圖片；某張圖不存在或載入失敗時會自動顯示原本的 emoji。
