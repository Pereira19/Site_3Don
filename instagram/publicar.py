"""Publica no Instagram os posts da fila (instagram/fila.json) cujo horário já chegou.

Roda no GitHub Actions. Usa a API do Instagram com login do Instagram (graph.instagram.com).
Segredos: IG_TOKEN (token de acesso de longa duração da conta @3don_impressoes).
As mídias ficam em instagram/midia/ e são enviadas primeiro ao Cloudinary (link público com tipo certo).
"""
import json, os, sys, time, datetime as dt, urllib.request, urllib.parse

API = "https://graph.instagram.com/v21.0"
TOKEN = os.environ["IG_TOKEN"]
REPO = os.environ.get("GITHUB_REPOSITORY", "Pereira19/site_3don")
BRANCH = os.environ.get("GITHUB_REF_NAME", "main")
CLD_CLOUD, CLD_PRESET = "mwvj5gkg", "instagram_api"
FILA = os.path.join(os.path.dirname(__file__), "fila.json")
TZ = dt.timezone(dt.timedelta(hours=-3))
JANELA_MIN = int(os.environ.get("JANELA_MIN", "20"))   # publica o que vence até 20 min à frente (o cron atrasa)


def req(method, url, data=None):
    body = urllib.parse.urlencode(data).encode() if data else None
    r = urllib.request.Request(url, data=body, method=method)
    try:
        with urllib.request.urlopen(r, timeout=120) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{e.code} {e.read().decode()[:500]}")


def cloudinary(path):
    raw = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/instagram/midia/{urllib.parse.quote(path)}"
    kind = "video" if path.lower().endswith((".mp4", ".mov")) else "image"
    j = req("POST", f"https://api.cloudinary.com/v1_1/{CLD_CLOUD}/{kind}/upload", {"file": raw, "upload_preset": CLD_PRESET})
    url = j["secure_url"]
    if kind == "image" and not url.lower().endswith((".jpg", ".jpeg")):
        url = url.rsplit(".", 1)[0] + ".jpg"          # Instagram só aceita JPEG
    return kind, url


def esperar(container):
    for _ in range(60):
        st = req("GET", f"{API}/{container}?fields=status_code,status&access_token={TOKEN}")
        if st.get("status_code") == "FINISHED":
            return
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"container {container}: {st}")
        time.sleep(10)
    raise RuntimeError(f"container {container} não ficou pronto")


def publicar(post, me):
    midias = [cloudinary(m) for m in post["midias"]]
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
    link = req("GET", f"{API}/{pub['id']}?fields=permalink&access_token={TOKEN}").get("permalink", "")
    return pub["id"], link


def main():
    fila = json.load(open(FILA, encoding="utf-8"))
    agora = dt.datetime.now(TZ)
    limite = agora + dt.timedelta(minutes=JANELA_MIN)
    me = req("GET", f"{API}/me?fields=user_id,username&access_token={TOKEN}")
    uid = me.get("user_id") or me["id"]
    print("conta:", me.get("username"))
    mudou, erros = False, 0
    for p in fila["posts"]:
        if p.get("status") != "agendado":
            continue
        quando = dt.datetime.fromisoformat(p["quando"])
        if quando > limite:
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
    if "--checar-token" in sys.argv:
        r = req("GET", f"https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token={TOKEN}")
        dias = int(r.get("expires_in", 0)) // 86400
        print("token renovado; validade em dias:", dias)
        if r.get("access_token") != TOKEN:
            print("::warning::A Meta devolveu um token novo. Gere um token no app da Meta e atualize o segredo IG_TOKEN.")
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
