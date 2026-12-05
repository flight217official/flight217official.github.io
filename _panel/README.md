# Takip paneli (flight217game.com/panel)

- Şifreli: panel/key.json (özel anahtar, panel şifresiyle), panel/manual.json + panel/auto.json (gün başına şifreli kayıt).
- Otomatik: `.github/workflows/panel.yml` saatlik `collect_auto.py` çalıştırır (YouTube Data API, repo secret `YT_API_KEY`).
- Elle: `python _panel/update_manual.py degerler.json` (Claude topladığı rakamları işler), sonra commit + push.
- Şifre değişimi: `python _panel/setup_keys.py "<yeni şifre>"` (eski kayıtlar silinir).
