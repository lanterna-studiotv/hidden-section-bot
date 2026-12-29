"""Autoriza el canal Hidden Section UNA vez y muestra los tres secretos de YouTube para cargar en GitHub.

Se corre en la computadora del dueño, no en GitHub:
  python -m pip install google-auth-oauthlib requests
  python autorizar_youtube.py            (busca solo el client_secret*.json más nuevo de Descargas; también se le puede pasar la ruta)
Se abre el navegador: elegir la cuenta y el CANAL correcto. Los valores se ven solo en esta ventana: no se guardan ni se mandan a nadie.
"""
import json
import sys
from pathlib import Path

import requests
from google_auth_oauthlib.flow import InstalledAppFlow

CANAL_ID = "UCkyPMFHrBsIpTTbYhnPudyw"
ALCANCES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.force-ssl",
            "https://www.googleapis.com/auth/yt-analytics.readonly"]

if len(sys.argv) > 1:
    f = Path(sys.argv[1])
else:
    hay = sorted([x for d in (Path.home() / "Downloads", Path.home() / "Descargas", Path.cwd()) if d.exists() for x in d.glob("client_secret*.json")],
                 key=lambda x: x.stat().st_mtime)
    if not hay:
        sys.exit("No encontré ningún client_secret….json en Descargas. Bajalo de Google Cloud (paso 3 de la guía) y volvé a probar.")
    f = hay[-1]
print("Uso el archivo:", f.name)
cliente = json.loads(f.read_text())
if "installed" not in cliente:
    sys.exit("Ese cliente no es de tipo «App de escritorio». Creá uno de ese tipo (paso 3 de la guía).")
cred = InstalledAppFlow.from_client_secrets_file(str(f), ALCANCES).run_local_server(port=0, prompt="consent", access_type="offline")
r = requests.get("https://www.googleapis.com/youtube/v3/channels", params={"part": "snippet", "mine": "true"},
                 headers={"Authorization": f"Bearer {cred.token}"}, timeout=30)
if not r.ok:
    sys.exit(f"Google autorizó, pero la API de YouTube respondió {r.status_code}. Fijate que «YouTube Data API v3» esté habilitada en ese proyecto.")
c = (r.json().get("items") or [{}])[0]
if c.get("id") != CANAL_ID:
    sys.exit(f"Elegiste otro canal («{c.get('snippet', {}).get('title', 'ninguno')}»). Volvé a correrlo y elegí el canal nuevo (Instinto o Hidden Section).")
print(f"\nListo, canal correcto: «{c['snippet']['title']}». Cargá estos tres secretos en GitHub:\n")
for k, v in (("YT_CLIENT_ID", cliente["installed"]["client_id"]), ("YT_CLIENT_SECRET", cliente["installed"]["client_secret"]), ("YT_REFRESH_TOKEN", cred.refresh_token)):
    print(f"{k}\n{v}\n")
