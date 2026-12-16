#!/usr/bin/env python3
"""Publica UNA imagen en @litoralnorteseguros por la API oficial de Meta.

Solo se usa despues de que Facundo dio el OK.
Uso:
  python3 publicar.py --imagen URL_JPG_PUBLICA --texto-archivo copy.txt [--red instagram|facebook]
  python3 publicar.py --imagen URL1 --imagen URL2 ... --texto-archivo copy.txt   (carrusel, 2 a 10 imagenes)
  python3 publicar.py --verificar            (solo lectura, no publica)

Lee el token de la variable de entorno META_TOKEN. Nunca lo imprime.
Imprime al final una linea JSON con media_id y permalink.
Copia de respaldo: repo LitoralnorteSeguros/imagenes, herramientas/publicar.py
"""
import argparse, json, os, sys, time, urllib.parse, urllib.request, urllib.error

API = "https://graph.facebook.com/v23.0"
IG_ID = "17841480900479744"  # @litoralnorteseguros
PAGE_ID = "1520096974523456"  # Pagina de Facebook Litoral Norte Seguros


def token():
    t = os.environ.get("META_TOKEN", "").strip()
    if not t:
        sys.exit("ERROR: falta la variable META_TOKEN en este entorno")
    return t


def call(method, path, params, tok=None):
    params = dict(params, access_token=tok or token())
    data = urllib.parse.urlencode(params).encode()
    if method == "GET":
        req = urllib.request.Request(f"{API}/{path}?{data.decode()}")
    else:
        req = urllib.request.Request(f"{API}/{path}", data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            err = json.load(e).get("error", {})
        except Exception:
            err = {"message": str(e)}
        sys.exit(f"ERROR de Meta en {path}: code={err.get('code')} {err.get('message')}")


def verificar():
    info = call("GET", IG_ID, {"fields": "username,media_count"})
    cupo = call("GET", f"{IG_ID}/content_publishing_limit", {"fields": "quota_usage,config"})
    print(json.dumps({"cuenta": info, "cupo": cupo.get("data")}, ensure_ascii=False))


def esperar(cid):
    for _ in range(30):
        st = call("GET", cid, {"fields": "status_code"}).get("status_code")
        if st == "FINISHED":
            break
        if st in ("ERROR", "EXPIRED"):
            sys.exit(f"ERROR: el contenedor quedo en {st}")
        time.sleep(4)
    else:
        sys.exit("ERROR: el contenedor no termino de procesarse")


def publicar(imagenes, texto):
    for im in imagenes:
        if not im.lower().split("?")[0].endswith((".jpg", ".jpeg")):
            sys.exit("ERROR: Instagram solo acepta JPG por la API")
    if len(imagenes) == 1:
        cid = call("POST", f"{IG_ID}/media", {"image_url": imagenes[0], "caption": texto})["id"]
    else:
        hijos = []
        for im in imagenes:
            h = call("POST", f"{IG_ID}/media", {"image_url": im, "is_carousel_item": "true"})["id"]
            esperar(h)
            hijos.append(h)
        cid = call("POST", f"{IG_ID}/media", {"media_type": "CAROUSEL", "children": ",".join(hijos),
                                               "caption": texto})["id"]
    esperar(cid)
    pub = call("POST", f"{IG_ID}/media_publish", {"creation_id": cid})
    mid = pub["id"]
    link = call("GET", mid, {"fields": "permalink"}).get("permalink")
    print(json.dumps({"red": "instagram", "media_id": mid, "permalink": link}))


def page_token():
    for pg in call("GET", "me/accounts", {"fields": "id,access_token"}).get("data", []):
        if pg.get("id") == PAGE_ID and pg.get("access_token"):
            return pg["access_token"]
    sys.exit("ERROR: el token no tiene acceso a la Pagina de Facebook (falta pages_manage_posts o el activo)")


def publicar_facebook(imagenes, texto):
    pt = page_token()
    if len(imagenes) == 1:
        r = call("POST", f"{PAGE_ID}/photos", {"url": imagenes[0], "message": texto, "published": "true"}, tok=pt)
        pid = r.get("post_id") or r.get("id")
    else:
        fotos = [call("POST", f"{PAGE_ID}/photos", {"url": im, "published": "false"}, tok=pt)["id"]
                 for im in imagenes]
        params = {"message": texto}
        for i, f in enumerate(fotos):
            params[f"attached_media[{i}]"] = json.dumps({"media_fbid": f})
        pid = call("POST", f"{PAGE_ID}/feed", params, tok=pt)["id"]
    print(json.dumps({"red": "facebook", "post_id": pid,
                      "permalink": f"https://www.facebook.com/{pid}"}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--verificar", action="store_true")
    ap.add_argument("--imagen", action="append", help="repetir para carrusel (2 a 10)")
    ap.add_argument("--texto-archivo")
    ap.add_argument("--red", choices=["instagram", "facebook"], default="instagram")
    a = ap.parse_args()
    if a.verificar:
        verificar()
    elif a.imagen and a.texto_archivo:
        if len(a.imagen) > 10:
            sys.exit("ERROR: maximo 10 imagenes por carrusel")
        with open(a.texto_archivo, encoding="utf-8") as f:
            texto = f.read().strip()
        (publicar_facebook if a.red == "facebook" else publicar)(a.imagen, texto)
    else:
        ap.print_help()
