# Stillboard

[繁體中文](README.zh-HK.md) · [Live demo](https://bookingyou.app/stillboard/) · [Contributing](CONTRIBUTING.md) · [Release notes](CHANGELOG.md)

Turn a spare phone or tablet into a Hong Kong desk display. Keep the harbour clock and weather visible while switching between your day, focus sessions, news and custom cards. The interface uses Traditional Chinese. The demo is the original BookingYou deployment and may differ from this standalone build.

![Stillboard desktop in a network-isolated test](screenshots/desktop.png)

## Try it

Run the following from the extracted project directory with Python 3 installed.

```sh
python3 -m http.server 8080 --bind 127.0.0.1
```

Open [localhost](http://127.0.0.1:8080/). Tap the clock for a full-screen view, choose 日常 for daily tasks or 自訂 to arrange cards. Use the share button on a **public HTTPS deployment** to send its address to another device. A localhost address works only on the device running the server.

## Full-page weather clock

Tap **天氣鐘** on the clock card or append `#weather-clock` to the display URL. While visible, this view checks the Hong Kong Observatory every five minutes for temperature, humidity and current conditions. Tap the observation time to refresh. Offline readings are marked as cached. Tap **資訊板** to return.

The default **維港一日** background cycles through nine Hong Kong photographs from dawn to night. Timing follows sunrise and sunset in the primary clock's region, independently of the interface's night mode. The photos are available offline after the first successful cache. Pick a single photo in the palette to keep it on screen, or choose **維港一日** to resume automatic changes.

The clock shows hours and minutes in the original **簡約** (Manrope) typeface by default. Tap **Aa** to preview six numeral styles directly on the clock. **套用** saves the selection on this device for the weather clock, dashboard and clock-only view. Close the picker or press Escape to cancel. All styles are also in **主題與字體** and work offline once cached.

## Automatic night mode

On first use, Stillboard switches to night mode at sunset and back to day mode at sunrise in the device's time zone. Open **設定 → 日夜模式** to see today's times, follow the main clock's city instead, use fixed hours, or keep day or night mode on. In either solar mode, tap the sun or moon to override it temporarily. Tap again or wait for the next sunrise or sunset to resume automatic switching.

Hong Kong uses today's Observatory times when available. Elsewhere, or without current data, SunCalc estimates the times offline using a representative city for the time zone. No GPS access is needed. Times can differ across a large time zone. If only a UTC offset is available, the estimate uses the equator at the corresponding longitude.

## What runs where

- The clock, calendar, focus timer and manual AI usage log run in the browser. No account credentials or API keys are required. Usage figures are entered by hand.
- Personal entries, preferences and photos use browser storage. They can be seen by others using the same browser profile. Clearing site data can erase them. Sharing sends only the installation URL.
- Weather, traffic, finance and news need network access. Sources can block requests or change availability. The Yahoo Finance chart request uses proxy.cors.dev, which can see the symbol and client IP. Review [provider notes](NOTICE.md) before enabling external cards.
- The holiday snapshot covers 2025–2027. The app shell can reopen offline after a successful first load on HTTPS or localhost. Live cards may show cached values or be unavailable.

## Deploy

Serve the repository contents on a dedicated static HTTPS origin. For GitHub Pages, select **Settings → Pages → Deploy from a branch → main → / (root)** and save. No build step is needed. Open the published URL with its trailing slash. Verify the share code points there and reload offline after the service worker activates. Browser storage is shared by origin, so avoid hosting untrusted apps alongside this one.

## Mobile

<img src="screenshots/mobile.png" width="310" alt="Stillboard mobile layout with external feeds blocked">

Both screenshots are actual Chromium captures with third-party requests blocked to demonstrate the unavailable-weather state. They contain no sample usage figures.

## Provenance and licence

Maintained by [Qosmio77](https://github.com/Qosmio77). See [original commits](HISTORY.md), [MIT licence for original code](LICENSE) and [third-party conditions](NOTICE.md). Photos, feeds, logos, fonts and vendored libraries retain their respective terms.
