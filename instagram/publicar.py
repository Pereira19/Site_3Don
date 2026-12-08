"""Publica no Instagram os posts da fila (instagram/fila.json) cujo horário já chegou.

Roda no GitHub Actions. Usa a Graph API do Facebook com token de usuário do sistema
(portfólio "3D On | Impressão 3D", app "3DOn Postagens"). Esse token não expira.
Segredo: IG_TOKEN. Opcional: IG_USER_ID (id da conta do Instagram; se faltar, o robô descobre).
Mídias em instagram/midia/: fotos JPG (link raw do GitHub) e vídeos MP4 (CDN jsDelivr).
"""
import json, os, sys, time, datetime as dt, urllib.request, urllib.parse

API = "https://graph.facebook.com/v21.0"
TOKEN = os.environ.get("IG_TOKEN", "").strip()
BUSINESS_ID = os.environ.get("IG_BUSINESS_ID", "1849739076345484")
REPO = os.environ.get("GITHUB_REPOSITORY", "Pereira19/site_3don")
BRANCH = os.environ.get("GITHUB_REF_NAME", "main")
FILA = os.path.join(os.path.dirname(__file__), "fila.json")
TZ = dt.timezone(dt.timedelta(hours=-3))
JANELA_MIN = int(os.environ.get("JANELA_MIN", "20"))   # publica o que vence até 20 min à frente (o cron atrasa)
ATRASO_MAX_H = int(os.environ.get("ATRASO_MAX_H", "4"))  # passou disso, não publica sozinho: marca "atrasado"


def req(method, url, data=None):
    body = urllib.parse.urlencode(data).encode() if data else None
    r = urllib.request.Request(url, data=body, method=method)
    try:
        with urllib.request.urlopen(r, timeout=120) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{e.code} {e.read().decode()[:500]}")


def get(path, **params):
    params["access_token"] = TOKEN
    return req("GET", f"{API}/{path}?{urllib.parse.urlencode(params)}")


def conta_instagram():
    """Descobre o id da conta @3don_impressoes que o token pode usar."""
    if os.environ.get("IG_USER_ID"):
        uid = os.environ["IG_USER_ID"]
        return uid, get(uid, fields="username").get("username")
    tentativas = [
        lambda: [(a["id"], a.get("username")) for a in get(f"{BUSINESS_ID}/owned_instagram_accounts", fields="id,username").get("data", [])],
        lambda: [(a["id"], a.get("username")) for a in get(f"{BUSINESS_ID}/instagram_business_accounts", fields="id,username").get("data", [])],
        lambda: [(p["instagram_business_account"]["id"], p["instagram_business_account"].get("username"))
                 for p in get("me/accounts", fields="instagram_business_account{id,username}").get("data", []) if p.get("instagram_business_account")],
    ]
    for t in tentativas:
        try:
            achou = t()
            if achou:
                return achou[0]
        except Exception as e:
            print("busca da conta:", str(e)[:200])
    raise RuntimeError("não achei a conta do Instagram; defina o segredo IG_USER_ID")


def url_publica(path):
    """Fotos: link raw do GitHub (image/jpeg). Vídeos: jsDelivr (video/mp4)."""
    q = urllib.parse.quote(path)
    if path.lower().endswith((".mp4", ".mov")):
        return "video", f"https://cdn.jsdelivr.net/gh/{REPO}@{BRANCH}/instagram/midia/{q}"
    return "image", f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/instagram/midia/{q}"


def esperar(container):
    for _ in range(60):
        st = get(container, fields="status_code,status")
        if st.get("status_code") in ("FINISHED", "PUBLISHED"):
            return
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"container {container}: {st}")
        time.sleep(10)
    raise RuntimeError(f"container {container} não ficou pronto")


def publicar(post, me):
    midias = [url_publica(m) for m in post["midias"]]
    leg = post["legenda"]
    if len(midias) == 1:
        kind, url = midias[0]
        if kind == "video":
            c = req("POST", f"{API}/{me}/media", {"media_type": "REELS", "video_url": url, "caption": leg,
                                                    "share_to_feed": "true", "access_token": TOKEN})
        else:
            c = req("POST", f"{API}/{me}/media", {"image_url": url, "caption": leg, "access_token": TOKEN})
        cid = c["id"]
    else:
        filhos = []
        for kind, url in midias:
            d = {"is_carousel_item": "true", "access_token": TOKEN}
            d.update({"media_type": "VIDEO", "video_url": url} if kind == "video" else {"image_url": url})
            f = req("POST", f"{API}/{me}/media", d)["id"]
            esperar(f); filhos.append(f)
        cid = req("POST", f"{API}/{me}/media", {"media_type": "CAROUSEL", "children": ",".join(filhos),
                                                "caption": leg, "access_token": TOKEN})["id"]
    esperar(cid)
    pub = req("POST", f"{API}/{me}/media_publish", {"creation_id": cid, "access_token": TOKEN})
    link = get(pub["id"], fields="permalink").get("permalink", "")
    return pub["id"], link


def main():
    if not TOKEN:
        print("::warning::Segredo IG_TOKEN ainda não configurado; nada foi publicado.")
        return
    uid, nome = conta_instagram()
    print("conta:", nome, uid)
    if "--checar-token" in sys.argv:
        print("token ok (token de usuário do sistema não expira)")
        return
    if "--testar-midia" in sys.argv:
        # prepara as mídias no Instagram SEM publicar (o rascunho expira sozinho em 24 h)
        fila = json.load(open(FILA, encoding="utf-8"))
        for p in [x for x in fila["posts"] if x.get("status") == "agendado"][:2]:
            kind, url = url_publica(p["midias"][0])
            d = {"access_token": TOKEN, "caption": "teste"}
            d.update({"media_type": "REELS", "video_url": url} if kind == "video" else {"image_url": url})
            cid = req("POST", f"{API}/{uid}/media", d)["id"]
            esperar(cid)
            print("mídia aceita pelo Instagram (não publicada):", p["id"], kind)
        return
    fila = json.load(open(FILA, encoding="utf-8"))
    agora = dt.datetime.now(TZ)
    limite = agora + dt.timedelta(minutes=JANELA_MIN)
    mudou, erros = False, 0
    for p in fila["posts"]:
        if p.get("status") != "agendado":
            continue
        quando = dt.datetime.fromisoformat(p["quando"])
        if quando > limite:
            continue
        if agora - quando > dt.timedelta(hours=ATRASO_MAX_H):
            p.update(status="atrasado", erro=f"robô não rodou a tempo; venceu em {p['quando']}")
            print("::warning::ATRASADO (não publicado):", p["id"])
            mudou = True
            continue
        try:
            mid, link = publicar(p, uid)
            p.update(status="publicado", publicado_em=agora.isoformat(timespec="minutes"), media_id=mid, link=link)
            print("publicado:", p["id"], link)
        except Exception as e:
            erros += 1
            p.update(status="erro", erro=str(e)[:400])
            print("ERRO:", p["id"], e)
        mudou = True
    if mudou:
        json.dump(fila, open(FILA, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    pend = [p for p in fila["posts"] if p.get("status") == "agendado"]
    if pend:
        print("próximo:", min(pend, key=lambda p: p["quando"])["id"], min(p["quando"] for p in pend))
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
