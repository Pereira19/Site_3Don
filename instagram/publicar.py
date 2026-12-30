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
FACEBOOK = os.environ.get("FACEBOOK", "1") == "1"      # também publica na Página do Facebook
ATRASO_MAX_H = int(os.environ.get("ATRASO_MAX_H", "7"))  # passou disso, não publica sozinho: marca "atrasado" (7 h: um post das 15h ainda sai na passada das 19h05)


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
        ref = os.environ.get("GITHUB_SHA") or BRANCH   # commit exato: o jsDelivr guarda o "main" por horas
        return "video", f"https://cdn.jsdelivr.net/gh/{REPO}@{ref}/instagram/midia/{q}"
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
            d = {"media_type": "REELS", "video_url": url, "caption": leg, "share_to_feed": "true", "access_token": TOKEN}
            if post.get("capa"):                       # imagem de capa do Reel (JPG em instagram/midia/)
                d["cover_url"] = url_publica(post["capa"])[1]
        else:
            d = {"image_url": url, "caption": leg, "access_token": TOKEN}
        if post.get("ia"):                             # aviso "feito com IA" do Instagram
            d["is_ai_generated"] = "true"
        c = req("POST", f"{API}/{me}/media", d)
        cid = c["id"]
    else:
        filhos = []
        for kind, url in midias:
            d = {"is_carousel_item": "true", "access_token": TOKEN}
            d.update({"media_type": "VIDEO", "video_url": url} if kind == "video" else {"image_url": url})
            f = req("POST", f"{API}/{me}/media", d)["id"]
            esperar(f); filhos.append(f)
        d = {"media_type": "CAROUSEL", "children": ",".join(filhos), "caption": leg, "access_token": TOKEN}
        if post.get("ia"):
            d["is_ai_generated"] = "true"
        cid = req("POST", f"{API}/{me}/media", d)["id"]
    esperar(cid)
    pub = req("POST", f"{API}/{me}/media_publish", {"creation_id": cid, "access_token": TOKEN})
    link = get(pub["id"], fields="permalink").get("permalink", "")
    if post.get("ia"):
        try:
            print("aviso de IA:", get(pub["id"], fields="is_ai_generated").get("is_ai_generated"))
        except Exception as e:
            print("::warning::não consegui conferir o aviso de IA:", str(e)[:200])
    return pub["id"], link


# ---------- Facebook (Página da 3DOn) ----------
def pagina_facebook():
    """Acha a Página e o token dela a partir do token do usuário do sistema."""
    pid = os.environ.get("FB_PAGE_ID", "").strip()
    if not pid:
        try:
            perms = [p["permission"] for p in get("me/permissions").get("data", []) if p.get("status") == "granted"]
            print("permissões do token:", ",".join(perms))
        except Exception as e:
            print("permissões:", str(e)[:200])
        for t in (lambda: get(f"{BUSINESS_ID}/owned_pages", fields="id,name").get("data", []),
                  lambda: get(f"{BUSINESS_ID}/client_pages", fields="id,name").get("data", []),
                  lambda: get("me/accounts", fields="id,name").get("data", []),
                  lambda: get("me/assigned_pages", fields="id,name").get("data", [])):
            try:
                achou = t()
                if achou:
                    pid = achou[0]["id"]
                    break
            except Exception as e:
                print("busca da página:", str(e)[:200])
    if not pid:
        raise RuntimeError("não achei a Página do Facebook (defina FB_PAGE_ID)")
    info = get(pid, fields="name,access_token")
    if not info.get("access_token"):
        raise RuntimeError(f"sem token da página {pid}: falta permissão pages_manage_posts")
    return pid, info.get("name"), info["access_token"]


def publicar_facebook(post, pagina):
    pid, _, ptok = pagina
    midias = [url_publica(m) for m in post["midias"]]
    leg = post["legenda"]
    if len(midias) == 1 and midias[0][0] == "video":
        r = req("POST", f"{API}/{pid}/videos", {"file_url": midias[0][1], "description": leg, "access_token": ptok})
        return r["id"], f"https://www.facebook.com/{r['id']}"
    fotos = [u for k, u in midias if k == "image"]
    if len(fotos) == 1:
        r = req("POST", f"{API}/{pid}/photos", {"url": fotos[0], "caption": leg, "access_token": ptok})
        return r.get("post_id", r["id"]), f"https://www.facebook.com/{r.get('post_id', r['id'])}"
    anexos = {}
    for i, u in enumerate(fotos):
        f = req("POST", f"{API}/{pid}/photos", {"url": u, "published": "false", "access_token": ptok})["id"]
        anexos[f"attached_media[{i}]"] = json.dumps({"media_fbid": f})
    r = req("POST", f"{API}/{pid}/feed", dict(anexos, message=leg, access_token=ptok))
    return r["id"], f"https://www.facebook.com/{r['id']}"


def main():
    if not TOKEN:
        print("::warning::Segredo IG_TOKEN ainda não configurado; nada foi publicado.")
        return
    uid, nome = conta_instagram()
    print("conta:", nome, uid)
    if "--eu-quero" in sys.argv:
        import re, random
        feitos_f = os.path.join(os.path.dirname(FILA), "eu_quero.json")
        feitos = set(json.load(open(feitos_f))) if os.path.exists(feitos_f) else set()
        dm = lambda u: (f"Oi{', @' + u if u else ''}! 😍 Que bom que você gostou!\n\nAqui é da 3DOn Impressões. "
                        "Me conta qual peça você quer, a cor e a quantidade que eu já te passo o valor e o prazo.\n\n"
                        "🚚 Frete grátis em Teófilo Otoni\n🛒 Loja: loja3don.com.br\n💬 WhatsApp: (33) 99703-2346")
        n = 0
        for md in get(f"{uid}/media", fields="id,timestamp", limit=15).get("data", []):
            for c in get(f"{md['id']}/comments", fields="id,text,username,replies{username}", limit=50).get("data", []):
                if c["id"] in feitos or not re.search(r"\beu\s*quero\b", c.get("text", ""), re.I): continue
                if c.get("username") == nome: continue
                ja = any(r.get("username") == nome for r in (c.get("replies") or {}).get("data", []))
                if ja:
                    feitos.add(c["id"]); continue
                try:
                    print("DM:", req("POST", f"{API}/{uid}/messages", {"recipient": json.dumps({"comment_id": c["id"]}),
                          "message": json.dumps({"text": dm(c.get("username"))}), "access_token": TOKEN}))
                    req("POST", f"{API}/{c['id']}/replies", {"message": random.choice(["Te chamei no direct! 💛", "Já te mandei mensagem no direct! ✨", "Olha o direct! 😍"]), "access_token": TOKEN})
                    n += 1; feitos.add(c["id"]); print("respondido:", c.get("username"))
                except Exception as e:
                    print("::warning::falhou", c.get("username"), str(e)[:400])
        json.dump(sorted(feitos), open(feitos_f, "w"))
        print("EU QUERO respondidos:", n)
        return
    if "--assinar-webhook" in sys.argv:
        for alvo in (uid, "me"):
            try:
                r = req("POST", f"{API}/{alvo}/subscribed_apps", {"subscribed_fields": "comments", "access_token": TOKEN})
                print("assinatura", alvo, r)
                break
            except Exception as e:
                print("assinatura falhou em", alvo, str(e)[:300])
        try: print("assinaturas atuais:", get(f"{uid}/subscribed_apps"))
        except Exception as e: print("consulta:", str(e)[:300])
        return
    if "--checar-facebook" in sys.argv:
        pid, nome_p, _ = pagina_facebook()
        print("página do Facebook ok:", nome_p, pid)
        return
    if "--so-facebook" in sys.argv:
        ids = sys.argv[sys.argv.index("--so-facebook") + 1].split(",")
        fila = json.load(open(FILA, encoding="utf-8"))
        pag = pagina_facebook()
        for p in fila["posts"]:
            if p["id"] in ids and not p.get("fb_id"):
                fid, flink = publicar_facebook(p, pag)
                p.update(fb_id=fid, fb_link=flink)
                print("facebook:", p["id"], flink)
        json.dump(fila, open(FILA, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        return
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
    mudou, erros, pagina = False, 0, None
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
            if FACEBOOK and p.get("facebook", True):   # "facebook": false = só Instagram
                try:
                    if pagina is None:
                        pagina = pagina_facebook()
                    fid, flink = publicar_facebook(p, pagina)
                    p.update(fb_id=fid, fb_link=flink)
                    print("facebook:", p["id"], flink)
                except Exception as e:
                    p["erro_fb"] = str(e)[:400]
                    print("::warning::Facebook falhou:", p["id"], e)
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
