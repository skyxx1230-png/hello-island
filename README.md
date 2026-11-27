# Hello Island 英文小島

給 3–6 歲小朋友玩的英文遊戲，打開網頁就能玩，不用安裝。

**遊戲**：單字卡、Find it! 聽音找圖、Where is it? 介係詞、Pop! 戳氣球、ABC 開頭音、Read it! 認讀、Odd one out、Memory 翻翻牌、Count 數數與加法。每個遊戲有三段難度，會依孩子的表現自動升降。

**獎勵**：玩完一輪得到金幣，可以在商店買衣服和配件，替自己的 Q 版小人換裝。每樣東西都用英文標示，點一下會唸出來。

## 使用方式

- 用平板的 Safari（iPad）或 Chrome（Android）打開網址，再「加入主畫面」。
- 第一次請點 ▶ 開始，讓聲音可以播放。英文發音使用裝置內建的語音。
- 家長設定：長按右上角 ⚙️ 兩秒。
- 金幣、衣服和小人外型只存在這台裝置的瀏覽器裡，不會上傳。

## 開發

- `index.html` 是主程式（也發佈在 claude.ai）。
- 改完後執行 `python build.py`，會產生 `docs/index.html`（GitHub Pages 用）和 `英文小島.html`（離線用）。
- 用照片自動產生 Q 版小人的功能只有在 claude.ai 上能用；GitHub Pages 版可以手動調整外型。
