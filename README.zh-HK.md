# Stillboard 桌面資訊板

[English](README.md) · [原版線上示範](https://bookingyou.app/stillboard/) · [參與開發](CONTRIBUTING.md)

將閒置手機或平板變成香港桌面資訊板。輕按時間可以切換純時鐘，選「日常」管理待辦及專注時間，或用「自訂」配置資訊卡。AI 用量由用戶手動輸入，毋須提供帳戶密碼或 API 金鑰。原版示範與獨立版本可能有差異。

![電腦版實際畫面](screenshots/desktop.png)

## 本機試用

解壓後，在專案目錄執行以下指令，再開啟 [本機網址](http://127.0.0.1:8080/)。

```sh
python3 -m http.server 8080 --bind 127.0.0.1
```

## 部署及分享

將檔案放到獨立 HTTPS 靜態網站。使用 GitHub Pages 時，在 Settings → Pages 選擇 Deploy from a branch、main 及 / (root)，儲存後用已發佈嘅網址開啟。首次成功快取後可離線重開。分享按鈕會為部署目錄產生二維碼，唔會帶出查詢參數或頁面片段。本機網址只適用於同一部裝置。

## 私隱及資料限制

個人紀錄、相片及設定儲存在瀏覽器，共用同一瀏覽器嘅人可能睇到。清除網站資料可能令紀錄消失。即時天氣、交通、新聞及市場資料依賴供應商連線。部分金融查詢經第三方代理傳送，詳見[來源及授權](NOTICE.md)。內置香港公眾假期涵蓋 2025 至 2027 年。

<img src="screenshots/mobile.png" width="310" alt="手機版畫面">

截圖來自實際 Chromium 測試。測試期間封鎖外部連線，所以天氣卡顯示未能更新。原創程式碼採用 [MIT 授權](LICENSE)，第三方素材保留原有條款。
