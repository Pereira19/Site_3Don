"""Avisa Bing (e os outros buscadores do IndexNow) sobre as páginas do site. Roda no GitHub depois de cada atualização."""
import json, re, sys, urllib.request
KEY = "39a3f43061040a99a46337acdb735de7"
URL = "https://loja3don.com.br"
urls = re.findall(r"<loc>(.*?)</loc>", open("site/sitemap.xml", encoding="utf-8").read())
corpo = json.dumps({"host": "loja3don.com.br", "key": KEY, "keyLocation": f"{URL}/{KEY}.txt", "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=corpo, headers={"Content-Type": "application/json; charset=utf-8"})
try:
    r = urllib.request.urlopen(req, timeout=30)
    print("IndexNow:", r.status, len(urls), "páginas avisadas")
except Exception as e:
    print("IndexNow: aviso não enviado (", e, ")"); sys.exit(0)
