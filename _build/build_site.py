# -*- coding: utf-8 -*-
"""BHRKC Game site generator.

Generates the studio hub (/), the mobile game sections (/egg-balance/, /wingsuit/,
/iron-sails/), redirect stubs for the old Flight 217 root URLs, 404, sitemap and
app-ads.txt. Flight 217 (/flight217/) and Melon Wars (/melonwars/) keep their own
hand-maintained pages; this script only patches their shared header/footer links.

Run from anywhere:  python _build/build_site.py
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://flight217game.com"
UPDATED_EN = "4 December 2026"

BRAND = "BHRKC Game"
STUDIO_MAIL = "bhrkcgame@gmail.com"
PC_OWNER = "Bahar Akca Ucar"
PC_MAIL = "flight217official@gmail.com"
MOBILE_OWNER = "Alperen Ucar"
MOBILE_MAIL = STUDIO_MAIL
ADDRESS = "Cumhuriyet Mahallesi, Özbirlik Sokak No: 17/10, Üsküdar / İstanbul, Türkiye"

GAMES = [
    dict(slug="flight217", name="Flight 217", tags=["Windows PC", "Survival", "Solo & co-op"],
         img="flight217/card.jpg", blurb="A frozen survival experience. Face the cold, search for supplies and survive the dangers waiting beyond the wreckage — alone or with friends.",
         links=[("Epic Games Store", "https://store.epicgames.com/p/flight-217-489aff")],
         legal=[("Privacy", "flight217/privacy.html"), ("KVKK", "flight217/kvkk.html"), ("Terms", "flight217/terms.html"), ("Support", "flight217/support.html")]),
    dict(slug="melonwars", name="Melon Wars", tags=["Windows PC", "Online arena", "In development"],
         img="melonwars/card.jpg", blurb="22 fighters, two teams, one victory. Hide among the bots, aim your catapult and launch watermelons in a colourful online arena.",
         links=[],
         legal=[("Privacy & KVKK", "melonwars/privacy.html"), ("Support", "mailto:" + PC_MAIL)]),
    dict(slug="wingsuit", name="Wingsuit Ride The Wind", tags=["Android", "iOS", "Flying"],
         img="wingsuit/shot.jpg", blurb="Dive from dramatic real-world inspired jump spots, pass the gates, collect gold and chase your best flight score.",
         links=[("Google Play", "https://play.google.com/store/apps/details?id=com.AlAsGame.WingsuitRideTheWind"),
                ("App Store", "https://apps.apple.com/app/id6787942920")],
         legal=[("Privacy", "wingsuit/privacy.html"), ("Support", "wingsuit/#support")]),
    dict(slug="iron-sails", name="Iron Sails: Rise of Barbaros", tags=["Android", "Naval strategy"],
         img="iron-sails/shot.jpg", blurb="Command your ship, upgrade cannons and mortars, gather gold, fish and gunpowder, and fight for control of the seas.",
         links=[("Google Play", "https://play.google.com/store/apps/details?id=com.abkstudio.ironsailsnavalbattle")],
         legal=[("Privacy", "iron-sails/privacy.html"), ("Support", "iron-sails/#support")]),
    dict(slug="egg-balance", name="Egg Balance", tags=["Android", "iOS", "Arcade"],
         img="egg-balance/shot.jpg", blurb="A physics-based arcade challenge: keep the egg balanced, avoid obstacles and climb the global leaderboard.",
         links=[("Google Play", "https://play.google.com/store/apps/details?id=com.abkgame.eggbalance"),
                ("App Store", "https://apps.apple.com/app/id6790302726")],
         legal=[("Privacy", "egg-balance/privacy.html"), ("Support", "egg-balance/#support")]),
]

CSS = """*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#0b1117;color:#e6edf1;font:17px/1.7 Arial,Helvetica,sans-serif}
a{color:inherit;text-underline-offset:4px}a:hover{color:#ffcf6b}a:focus-visible{outline:3px solid #ffcf6b;outline-offset:4px}
header{display:flex;justify-content:space-between;align-items:center;gap:20px;padding:20px 6%;border-bottom:1px solid #ffffff1f;position:sticky;top:0;background:#0b1117f2;z-index:5}
header a{text-decoration:none}nav{display:flex;flex-wrap:wrap;gap:22px;font-size:14px}
.brand{font-weight:900;letter-spacing:4px;font-size:18px}.brand span{color:#ffb020}
.hero{padding:110px 6% 70px;max-width:1180px;margin:auto}.eyebrow{color:#9fb4c0;text-transform:uppercase;font-size:12px;letter-spacing:4px}
.hero h1{font-size:clamp(46px,8vw,104px);line-height:.95;letter-spacing:-3px;margin:18px 0}.hero h1 span{color:#ffb020}.hero p{max-width:620px;color:#c4d2da}
.wrap{max-width:1180px;margin:auto;padding:30px 6% 80px}.wrap h2{font-size:clamp(28px,4vw,42px);margin:10px 0 30px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:28px}
.card{background:#121c24;border:1px solid #24333f;display:flex;flex-direction:column}.card img{width:100%;aspect-ratio:16/9;object-fit:cover;display:block;background:#1b2731}
.card .body{padding:22px 24px 24px;display:flex;flex-direction:column;gap:10px;flex:1}.card h3{margin:0;font-size:24px;line-height:1.2}.card p{margin:0;color:#b5c4cd;font-size:15px}
.tags{display:flex;flex-wrap:wrap;gap:8px}.tags span{font-size:11px;letter-spacing:2px;text-transform:uppercase;border:1px solid #36495a;padding:3px 9px;color:#9fb4c0}
.actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:auto;padding-top:8px}.button{display:inline-block;background:#ffb020;color:#111;padding:10px 18px;text-decoration:none;font-weight:bold;font-size:14px}.button:hover{background:#ffd36e;color:#111}
.ghost{display:inline-block;border:1px solid #4a6070;padding:9px 16px;text-decoration:none;font-size:14px}.ghost:hover{border-color:#ffcf6b}
.legal-links{font-size:13px;color:#9fb4c0;display:flex;flex-wrap:wrap;gap:6px 16px;border-top:1px solid #24333f;padding-top:12px}
.game-hero{display:grid;grid-template-columns:160px 1fr;gap:36px;align-items:center;max-width:1180px;margin:auto;padding:80px 6% 30px}.game-hero img.icon{width:160px;height:160px;border-radius:32px;display:block}
.game-hero h1{font-size:clamp(36px,6vw,66px);line-height:1.05;margin:8px 0 14px}.shot{max-width:1180px;margin:auto;padding:10px 6% 40px}.shot img{width:100%;max-height:640px;object-fit:contain;display:block;background:#121c24}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:24px}.box{border:1px solid #24333f;padding:22px 24px;background:#121c24}.box h3{margin-top:0}
.legal{max-width:860px;margin:auto;padding:60px 6%}.legal h1{font-size:clamp(34px,6vw,52px);line-height:1.12}.legal h2{font-size:23px;margin-top:40px}.legal p,.legal li{color:#c4d2da}
.legal table{width:100%;border-collapse:collapse;font-size:15px}.legal td,.legal th{text-align:left;vertical-align:top;border-bottom:1px solid #2c3d4a;padding:13px 10px}.legal th{color:#ffcf6b}
.note{border-left:3px solid #ffb020;padding:10px 20px;background:#16222b}
footer{border-top:1px solid #ffffff1f;margin-top:40px}footer .in{max-width:1180px;margin:auto;padding:30px 6%;font-size:13px;color:#9fb4c0}footer .links{display:flex;flex-wrap:wrap;gap:18px;margin-bottom:14px}
@media(max-width:700px){header{flex-direction:column;align-items:flex-start;gap:10px}nav{gap:14px;font-size:13px}.hero{padding-top:60px}.game-hero{grid-template-columns:1fr;gap:18px;padding-top:40px}.game-hero img.icon{width:110px;height:110px;border-radius:24px}.grid{grid-template-columns:1fr}.legal table{font-size:13px}.legal td,.legal th{padding:9px 5px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
"""


def page(title, body, prefix="", lang="en", desc="BHRKC Game — independent games, official game pages, privacy policies and support.", canonical=""):
    nav = (f'<a href="{prefix}./#games">Games</a><a href="{prefix}flight217/">Flight 217</a><a href="{prefix}melonwars/">Melon Wars</a>'
           f'<a href="{prefix}wingsuit/">Wingsuit</a><a href="{prefix}iron-sails/">Iron Sails</a><a href="{prefix}egg-balance/">Egg Balance</a>')
    legal = "".join(f'<a href="{prefix}{g["legal"][0][1]}">{g["name"]} privacy</a>' for g in GAMES)
    canon = f'<link rel="canonical" href="{SITE}/{canonical}">' if canonical is not None else ""
    return f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><meta name="theme-color" content="#0b1117">{canon}
<link rel="stylesheet" href="{prefix}site.css"></head><body>
<header><a class="brand" href="{prefix}./" aria-label="BHRKC Game home">BHRKC <span>GAME</span></a><nav aria-label="Main navigation">{nav}</nav></header>
<main>{body}</main>
<footer><div class="in"><div class="links">{legal}</div>
<p>© 2026 {BRAND} · Contact: <a href="mailto:{STUDIO_MAIL}">{STUDIO_MAIL}</a><br>PC games (Flight 217, Melon Wars) are published by {PC_OWNER}; mobile games (Wingsuit Ride The Wind, Iron Sails, Egg Balance) by {MOBILE_OWNER}.<br>Business address: {ADDRESS}</p></div></footer>
</body></html>'''


def hub():
    cards = []
    for g in GAMES:
        tags = "".join(f"<span>{t}</span>" for t in g["tags"])
        stores = "".join(f'<a class="ghost" href="{u}" rel="noopener">{n} ↗</a>' for n, u in g["links"])
        legal = "".join(f'<a href="{u}">{n}</a>' for n, u in g["legal"])
        cards.append(f'''<article class="card" id="{g["slug"]}"><img src="{g["img"]}" alt="{g["name"]} screenshot" loading="lazy">
<div class="body"><div class="tags">{tags}</div><h3>{g["name"]}</h3><p>{g["blurb"]}</p>
<div class="actions"><a class="button" href="{g["slug"]}/">Game page →</a>{stores}</div><div class="legal-links">{legal}</div></div></article>''')
    body = f'''<section class="hero"><span class="eyebrow">Independent game studio · İstanbul</span><h1>BHRKC <span>GAME</span></h1>
<p>We make games for PC and mobile — from frozen survival and watermelon arena battles to wingsuit flights, naval warfare and arcade challenges. Every game has its own page with store links, privacy policy and support.</p>
<a class="button" href="#games">See our games ↓</a></section>
<section class="wrap" id="games"><span class="eyebrow">Our games</span><h2>Five games, one home.</h2><div class="grid">{"".join(cards)}</div></section>
<section class="wrap" id="contact"><span class="eyebrow">Contact / İletişim</span><h2>Get in touch.</h2><div class="cols">
<div class="box"><h3>Studio & mobile games</h3><p>General enquiries, plus support and privacy requests for Wingsuit Ride The Wind, Iron Sails and Egg Balance:<br><a href="mailto:{STUDIO_MAIL}">{STUDIO_MAIL}</a></p></div>
<div class="box"><h3>PC games</h3><p>Flight 217 and Melon Wars — support, business and privacy requests:<br><a href="mailto:{PC_MAIL}">{PC_MAIL}</a></p></div>
<div class="box"><h3>Türkçe</h3><p>BHRKC Game, PC ve mobil platformlar için oyun geliştiren bağımsız bir stüdyodur. Her oyunun gizlilik politikası ve destek bilgisi kendi sayfasında yer alır.</p></div></div></section>'''
    return page("BHRKC Game — Official website", body, canonical="")


# ---------------------------------------------------------------- mobile games

MOBILE = {
    "egg-balance": dict(
        name="Egg Balance", icon="icon.png", shot="shot.jpg", shot_alt="Egg Balance gameplay: an egg jumping between forest platforms",
        tagline="Can you keep the egg balanced?",
        about="Egg Balance is a physics-based arcade game where every second matters. Carefully balance your egg, avoid obstacles and survive as long as possible to reach the highest score. Simple one-touch controls are easy to learn, but mastering perfect balance takes skill and quick reflexes.",
        features=["Physics-based one-touch gameplay", "Endless challenge with a global leaderboard", "Optional purchase: Unlimited Life", "Colourful cartoon graphics"],
        tr="Egg Balance, yumurtayı dengede tutup engellerden kaçtığın, fizik tabanlı bir arcade oyunudur. Tek dokunuşla oynanır; küresel skor tablosunda dünyayla yarışabilirsin.",
        stores=[("Google Play", "https://play.google.com/store/apps/details?id=com.abkgame.eggbalance"), ("App Store", "https://apps.apple.com/app/id6790302726")],
        ios_seller="Ahmet İlhan",
        rows=[
            ("Google Play Games / Apple Game Center", "Your player ID, display name, scores and achievements are used for sign-in, leaderboards and achievements. Authentication is handled by Google or Apple; we never see your password."),
            ("BHRKC Game leaderboard server", "When you use the global leaderboard, the game sends the player name you choose, your best score and run duration to our leaderboard server (scores.flight217game.com). The server issues a player identifier and an access token so your entries stay linked to you. Your name, rank, score and duration are visible to other players. The server also records your IP address and request times for security and troubleshooting."),
            ("Advertising (Google AdMob)", "Ads are served by Google AdMob, with mediation partners such as Unity Ads. They may process advertising identifiers, device and app information, approximate location derived from IP address and ad interactions to show, limit and measure ads and prevent fraud. In the EEA/UK and other regions where required we ask for consent with Google's consent tool; on iOS we ask for App Tracking Transparency permission before tracking."),
            ("In-app purchases", "Optional purchases (such as Unlimited Life) are processed by Google Play or the Apple App Store. We receive confirmation of the purchase but never your payment card details."),
            ("Notifications", "The game may schedule reminder notifications on your device. You can turn them off at any time in your device settings."),
            ("Data stored on your device", "Progress, best scores, settings and your chosen name are stored locally on your device."),
            ("Technical operation", "The game checks internet connectivity using a Google endpoint, and our hosting provider (Contabo) and platform providers may process IP addresses and technical logs to deliver the service."),
        ],
        providers=[("Google Play Games, Play Billing, AdMob", "https://policies.google.com/privacy"), ("Apple Game Center & App Store", "https://www.apple.com/legal/privacy/"), ("Unity Ads (mediation)", "https://unity.com/legal/privacy-policy"), ("Contabo (server hosting)", "https://contabo.com/en/legal/privacy/")],
        retention="Leaderboard entries and the related player identifier are kept while the leaderboard is active or until you ask us to delete them. Server request logs are kept only for a limited period for security and troubleshooting. Local data stays on your device until you uninstall the game or clear its data.",
        tr_data="oyuncu kimliği ve görünen ad (Google Play Games / Game Center), skor tablosu için seçtiğin ad, en iyi skor ve süre (sunucumuz scores.flight217game.com), IP adresi ve teknik kayıtlar, reklam kimlikleri ve cihaz bilgileri (Google AdMob ve aracılık ortakları), satın alma onayı (Google Play / App Store)",
    ),
    "wingsuit": dict(
        name="Wingsuit Ride The Wind", icon="icon.png", shot="shot.jpg", shot_alt="Wingsuit pilot flying through the Grand Canyon checkpoints",
        tagline="Dive low. Master the wind.",
        about="Wingsuit Ride The Wind is a fast-paced wingsuit flying game. Dive from dramatic mountain locations, glide through the air, pass gates, collect gold, unlock suits and chase your best flight score across real-world inspired jump spots — mountains, cliffs, snowy peaks, islands and valleys.",
        features=["High-speed wingsuit flying", "21 real-world inspired jump locations", "Gate challenges, gold and score chasing", "Unlockable wingsuit outfits", "Global leaderboards and flight records"],
        tr="Wingsuit Ride The Wind, gerçek dünyadan ilham alan dağ, kanyon ve adalarda wingsuit ile uçtuğun, kapılardan geçip altın topladığın ve en iyi skorunu kovaladığın hızlı bir uçuş oyunudur.",
        stores=[("Google Play", "https://play.google.com/store/apps/details?id=com.AlAsGame.WingsuitRideTheWind"), ("App Store", "https://apps.apple.com/app/id6787942920")],
        ios_seller="Ahmet İlhan",
        rows=[
            ("Google Play Games / Apple Game Center", "Your player ID, display name, scores and achievements are used for sign-in, leaderboards and achievements. Authentication is handled by Google or Apple."),
            ("Player account (Unity Authentication)", "The game creates an anonymous player account with Unity Gaming Services. A Unity player ID and access token are used to identify your game profile and to run server-side game logic (Unity Cloud Code)."),
            ("Global flights and leaderboards", "When you submit a flight, the game sends your player ID, pilot name, the flight result (score, rank, coins, checkpoints, duration and flight record data), the scene, your language and, if you enabled notifications, your push token to our server (scores.flight217game.com). Your pilot name, flights and ranks are visible to other players. The server records IP addresses and request times for security and troubleshooting."),
            ("Push and local notifications", "If you allow notifications, Firebase Cloud Messaging (Google) issues a push token so we can tell you, for example, when your record is beaten. The game also schedules local reminders. You can disable notifications in your device settings at any time."),
            ("Advertising (Google AdMob)", "Ads, including optional rewarded ads, are served by Google AdMob. Google may process advertising identifiers, device and app information, approximate location derived from IP address and ad interactions to show and measure ads and prevent fraud. Where required we ask for consent with Google's consent tool; on iOS we ask for App Tracking Transparency permission before tracking."),
            ("In-app purchases", "Optional purchases are processed by Google Play or the Apple App Store. We never receive your payment card details."),
            ("Data stored on your device", "Progress, unlocked suits, settings, energy and best flights are stored locally on your device."),
            ("Technical operation", "The game checks internet connectivity and whether a newer version is available on Google Play / the App Store. These requests reveal your IP address to the contacted service."),
        ],
        providers=[("Google Play Games, Play Billing, AdMob, Firebase", "https://policies.google.com/privacy"), ("Apple Game Center & App Store", "https://www.apple.com/legal/privacy/"), ("Unity Gaming Services", "https://unity.com/legal/privacy-policy"), ("Contabo (server hosting)", "https://contabo.com/en/legal/privacy/")],
        retention="Flight records, leaderboard entries and push tokens are kept while the leaderboard is active, until the token expires or until you ask us to delete them. Server request logs are kept only for a limited period. Local data stays on your device until you uninstall the game or clear its data.",
        tr_data="oyuncu kimliği ve görünen ad (Google Play Games / Game Center, Unity Authentication), pilot adı, uçuş sonuçları ve uçuş kayıt verileri, dil ve bildirim token'ı (sunucumuz scores.flight217game.com, Firebase), IP adresi ve teknik kayıtlar, reklam kimlikleri ve cihaz bilgileri (Google AdMob), satın alma onayı (Google Play / App Store)",
    ),
    "iron-sails": dict(
        name="Iron Sails: Rise of Barbaros", icon="icon.png", shot="shot.jpg", shot_alt="A galleon sailing between tropical islands with naval battle controls",
        tagline="Rise with iron sails.",
        about="Iron Sails: Rise of Barbaros is a naval strategy and action game. Command your ship, upgrade your fleet and fight for control of the seas. Strengthen your main ship, improve cannons and mortars, gather gold, fish and gunpowder in your harbour, hire support ships and conquer guarded islands.",
        features=["Naval battles with cannons, mortars and island defences", "Upgradeable main ship and weapons", "Resource management: gold, fish and gunpowder", "Support ships and island conquest"],
        tr="Iron Sails: Rise of Barbaros, gemini yönettiğin, top ve havanlarını geliştirip kaynak topladığın ve düşman adalarını fethettiğin bir deniz strateji ve aksiyon oyunudur.",
        stores=[("Google Play", "https://play.google.com/store/apps/details?id=com.abkstudio.ironsailsnavalbattle")],
        ios_seller=None,
        rows=[
            ("No account required", "The game does not ask you to create a personal account. Progress, resources, upgrades and settings are stored locally on your device."),
            ("Google Play Games / Apple Game Center", "If you sign in, your player ID and display name are used for sign-in and achievements. Authentication is handled by Google or Apple."),
            ("Advertising (Google AdMob)", "Ads are served by Google AdMob, with mediation partners such as Unity Ads. They may process advertising identifiers, device and app information, approximate location derived from IP address, crash/diagnostic data and ad interactions to show and measure ads and prevent fraud. Ads may be personalised or non-personalised depending on your region, device settings and consent choices; where required we ask for consent with Google's consent tool."),
            ("In-app purchases", "Optional purchases such as diamond packages are processed by Google Play Billing (or the Apple App Store where available). We never receive your payment card details."),
            ("Notifications", "The game may schedule local reminder notifications. You can turn them off in your device settings."),
        ],
        providers=[("Google Play Games, Play Billing, AdMob", "https://policies.google.com/privacy"), ("Apple Game Center & App Store", "https://www.apple.com/legal/privacy/"), ("Unity Ads (mediation)", "https://unity.com/legal/privacy-policy")],
        retention="Game data is stored locally on your device for as long as the game remains installed. Data processed by Google, Apple and ad partners is retained under their own policies. We do not operate a server that stores your Iron Sails gameplay data.",
        tr_data="oyuncu kimliği ve görünen ad (Google Play Games / Game Center), reklam kimlikleri, cihaz ve uygulama bilgileri, hata/teşhis verileri (Google AdMob ve aracılık ortakları), satın alma onayı (Google Play)",
    ),
}


def mobile_index(slug, m):
    stores = "".join(f'<a class="button" href="{u}" rel="noopener">{n} ↗</a> ' for n, u in m["stores"])
    feats = "".join(f"<li>{f}</li>" for f in m["features"])
    subj = m["name"].replace(" ", "%20").replace(":", "")
    body = f'''<section class="game-hero"><img class="icon" src="{m["icon"]}" alt="{m["name"]} icon" width="160" height="160">
<div><span class="eyebrow">{BRAND} · Mobile</span><h1>{m["name"]}</h1><p>{m["tagline"]}</p><div class="actions">{stores}</div></div></section>
<section class="shot"><img src="{m["shot"]}" alt="{m["shot_alt"]}"></section>
<section class="wrap"><div class="cols"><div class="box"><h3>About the game</h3><p>{m["about"]}</p></div>
<div class="box"><h3>Features</h3><ul>{feats}</ul></div><div class="box"><h3>Türkçe</h3><p>{m["tr"]}</p></div></div></section>
<section class="wrap" id="support"><span class="eyebrow">Support & legal</span><h2>Help and privacy</h2><div class="cols">
<div class="box"><h3>Support</h3><p>Questions, bug reports or purchase issues? Email <a href="mailto:{MOBILE_MAIL}?subject={subj}%20support">{MOBILE_MAIL}</a> with your device, game version and what happened. Never send passwords or payment card details.</p></div>
<div class="box"><h3>Privacy policy</h3><p>How {m["name"]} handles data, which providers are used and how to exercise your rights.</p><a class="ghost" href="privacy.html">Read the privacy policy →</a></div>
<div class="box"><h3>Data deletion</h3><p>To delete leaderboard or server data linked to you, email <a href="mailto:{MOBILE_MAIL}?subject=Data%20deletion%20-%20{subj}">{MOBILE_MAIL}</a> with the subject “Data deletion – {m["name"]}” and your in-game name.</p></div></div></section>'''
    return page(f'{m["name"]} | {BRAND}', body, prefix="../", desc=f'{m["name"]} — official page, store links, privacy policy and support by {BRAND}.', canonical=f"{slug}/")


def mobile_privacy(slug, m):
    rows = "".join(f"<tr><td><strong>{a}</strong></td><td>{b}</td></tr>" for a, b in m["rows"])
    prov = ", ".join(f'<a href="{u}" rel="noopener">{n}</a>' for n, u in m["providers"])
    ios = (f'<p>On the Apple App Store, {m["name"]} is distributed under the seller account of <strong>{m["ios_seller"]}</strong>. '
           f'The same practices described here apply on iOS, and privacy requests for either platform can be sent to the address above.</p>') if m["ios_seller"] else ""
    body = f'''<span class="eyebrow">Legal · Last updated {UPDATED_EN}</span><h1>{m["name"]} — Privacy policy</h1>
<p>This policy explains what information the mobile game <strong>{m["name"]}</strong> (“the Game”) uses, why, and your choices. The Game is developed by <strong>{MOBILE_OWNER}</strong> under the <strong>{BRAND}</strong> brand, who is responsible for the processing described here. Contact: <a href="mailto:{MOBILE_MAIL}">{MOBILE_MAIL}</a>.</p>{ios}
<h2>Information used and why</h2><table><tr><th>Feature</th><th>Information and purpose</th></tr>{rows}</table>
<p>The Game does not ask for or collect your email address, phone number, contacts, photos, microphone audio or precise location.</p>
<h2>Third-party providers</h2><p>Depending on the features you use, data is processed by these providers under their own policies: {prov}. We do not sell personal information.</p>
<h2>Legal bases and international transfers</h2><p>We process data to provide the game features you request (contract), to keep the service secure and fix problems (legitimate interests), and — where the law requires it, for example for personalised ads — based on your consent, which you can withdraw at any time in the Game's privacy settings or your device settings. Our providers may process data outside your country, including outside Türkiye and the EEA, under the safeguards they offer.</p>
<h2>Retention</h2><p>{m["retention"]}</p>
<h2>Your choices and rights</h2><ul><li>Reset or limit ad personalisation in your device settings (Android: Settings › Google › Ads; iOS: Settings › Privacy &amp; Security › Tracking).</li><li>Turn off notifications in your device settings.</li><li>Uninstall the Game to remove locally stored data.</li><li>Depending on applicable law you may request access, correction, deletion, restriction or portability of your data, object to processing, and complain to a supervisory authority. Email <a href="mailto:{MOBILE_MAIL}">{MOBILE_MAIL}</a> with your in-game name; we may ask for proportionate verification.</li></ul>
<h2>Children</h2><p>The Game is not specifically directed to children under 13. If you are a parent or guardian and believe your child has provided personal information, contact us and we will take appropriate action.</p>
<h2>Security and changes</h2><p>Data sent to our server and our providers is encrypted in transit (HTTPS). No method of transmission or storage is completely secure. We will publish changes to this policy on this page with a new “last updated” date.</p>
<h2 id="tr">Türkçe özet ve KVKK aydınlatma bilgisi</h2>
<p>Veri sorumlusu: <strong>{MOBILE_OWNER}</strong> ({BRAND}). İletişim: <a href="mailto:{MOBILE_MAIL}">{MOBILE_MAIL}</a>.</p>
<p><strong>İşlenen veriler:</strong> {m["tr_data"]}. Oyun; e-posta, telefon, rehber, fotoğraf, mikrofon veya hassas konum verisi istemez.</p>
<p><strong>Amaç ve hukuki sebep:</strong> istediğin oyun özelliklerinin sunulması (KVKK m.5/2-c), hizmet güvenliği ve hataların giderilmesi (m.5/2-f) ve gerektiğinde kişiselleştirilmiş reklam gibi işlemler için açık rızan (m.5/1). Rızanı oyun içi gizlilik ayarlarından veya cihaz ayarlarından geri alabilirsin.</p>
<p><strong>Aktarım:</strong> Veriler yukarıda sayılan sağlayıcılar tarafından Türkiye dışında da işlenebilir; yurt dışı aktarım KVKK m.9'daki şartlara tabidir.</p>
<p><strong>Haklar:</strong> KVKK m.11 kapsamında verilerinin işlenip işlenmediğini öğrenme, bilgi isteme, düzeltme, silme, itiraz ve zararın giderilmesini isteme haklarına sahipsin. Başvurularını {MOBILE_MAIL} adresine oyun içi adınla birlikte iletebilirsin; en geç 30 gün içinde yanıtlanır.</p>
<p class="note">Back to <a href="./">{m["name"]}</a> · <a href="../">all {BRAND} games</a></p>'''
    return page(f'Privacy policy | {m["name"]}', f'<article class="legal">{body}</article>', prefix="../",
                desc=f'Privacy policy for {m["name"]} by {BRAND}.', canonical=f"{slug}/privacy.html")


def redirect(target, title):
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{title}</title>
<meta http-equiv="refresh" content="0; url={target}"><link rel="canonical" href="{SITE}/{target}"><meta name="robots" content="noindex">
<script>location.replace("{target}"+location.hash)</script></head><body><p>This page has moved to <a href="{target}">{SITE}/{target}</a>.</p></body></html>'''


def patch_existing():
    """Point Flight 217 and Melon Wars headers/footers at the studio site and rename the brand."""
    for f in list((ROOT / "flight217").glob("*.html")) + list((ROOT / "melonwars").glob("*.html")):
        t = f.read_text(encoding="utf-8")
        t = re.sub(r"\bbhrkcgame\b", BRAND, t)
        if f.parent.name == "flight217" and "studio-link" not in t:
            t = t.replace('<nav aria-label="Main navigation">', '<nav aria-label="Main navigation"><a class="studio-link" href="../">← All BHRKC Game games</a>', 1)
            t = t.replace('<div class="links">', '<div class="links"><a href="../">BHRKC Game – all games</a>', 1)
        if f.parent.name == "melonwars" and "studio-link" not in t:
            t = t.replace('<nav>', '<nav><a class="studio-link" href="../">← BHRKC Game</a>', 1)
            t = t.replace('<a href="../">Flight 217</a>', '<a href="../">BHRKC Game – all games</a> · <a href="../flight217/">Flight 217</a>')
        f.write_text(t, encoding="utf-8")


def main():
    (ROOT / "site.css").write_text(CSS, encoding="utf-8")
    (ROOT / "index.html").write_text(hub(), encoding="utf-8")
    for slug, m in MOBILE.items():
        d = ROOT / slug
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(mobile_index(slug, m), encoding="utf-8")
        (d / "privacy.html").write_text(mobile_privacy(slug, m), encoding="utf-8")
    # Old Flight 217 root URLs (used by Epic and the game's main menu) keep working.
    for name in ["privacy", "kvkk", "terms", "support"]:
        (ROOT / f"{name}.html").write_text(redirect(f"flight217/{name}.html", f"Flight 217 {name}"), encoding="utf-8")
    (ROOT / "404.html").write_text(page(f"Page not found | {BRAND}", '<section class="hero"><h1>Page not <span>found</span></h1><p>This page could not be found.</p><a class="button" href="/">Go to BHRKC Game</a></section>', prefix="/", canonical=None), encoding="utf-8")
    (ROOT / "app-ads.txt").write_text("google.com, pub-8537080406902254, DIRECT, f08c47fec0942fa0\n", encoding="utf-8")
    urls = ["", "flight217/", "flight217/privacy.html", "flight217/kvkk.html", "flight217/terms.html", "flight217/support.html", "melonwars/", "melonwars/privacy.html"]
    for s in MOBILE:
        urls += [f"{s}/", f"{s}/privacy.html"]
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{SITE}/{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    patch_existing()
    print("ok")


if __name__ == "__main__":
    main()
