#!/usr/bin/env python3
"""Valty: comandos sencillos, sin modelo de IA. Uso: valty-assistant.py "clima en Comitán" """
import configparser, datetime, os, re, subprocess, sys, urllib.parse, urllib.request
from pathlib import Path

AYUDA = ("Puedo hacer esto:\n• abre firefox\n• busca tarea\n• clima en Comitán\n"
         "• pon Soda Stereo (en spotify)\n• crea documento lista\n• hora")


def lanzar(*orden):
    subprocess.Popen(orden, start_new_session=True,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def carpeta(nombre):
    r = subprocess.run(["xdg-user-dir", nombre], capture_output=True, text=True)
    return Path(r.stdout.strip() or Path.home())


def abrir_app(buscado):
    for base in (Path.home() / ".local/share/applications", Path("/usr/share/applications")):
        for ruta in sorted(base.glob("*.desktop")):
            cp = configparser.ConfigParser(interpolation=None, strict=False)
            try:
                cp.read(ruta, encoding="utf-8")
                app = cp["Desktop Entry"]
            except Exception:
                continue
            nombres = (app.get("Name[es]", ""), app.get("Name", ""))
            if app.get("NoDisplay") != "true" and any(buscado.lower() in n.lower() for n in nombres):
                lanzar("gio", "launch", str(ruta))
                return f"Abriendo {nombres[0] or nombres[1]}."
    return None


def buscar_archivos(nombre):
    hallados = []
    for raiz, dirs, archivos in os.walk(Path.home()):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "modelos"]
        hallados += [os.path.join(raiz, a) for a in archivos if nombre.lower() in a.lower()]
        if len(hallados) >= 8:
            break
    return "\n".join(hallados[:8]) or "No encontré archivos con ese nombre."


def clima(ciudad):
    url = f"https://wttr.in/{urllib.parse.quote(ciudad)}?format=3&lang=es"
    pedido = urllib.request.Request(url, headers={"User-Agent": "curl/8"})
    with urllib.request.urlopen(pedido, timeout=10) as r:
        return r.read().decode().strip()


def musica(que, donde):
    if donde == "spotify":
        lanzar("xdg-open", "spotify:search:" + urllib.parse.quote(que))
        return f"Busqué «{que}» en Spotify; dale a reproducir."
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(que)
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            video = re.search(r'"videoId":"([\w-]{11})"', r.read().decode())
        if video:
            url = "https://www.youtube.com/watch?v=" + video.group(1)
    except OSError:
        pass
    lanzar("xdg-open", url)
    return f"Abriendo «{que}» en YouTube."


def crear_documento(nombre):
    ruta = carpeta("DOCUMENTS") / (nombre.replace("/", "-") + ".txt")
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.touch()
    lanzar("xdg-open", str(ruta))
    return f"Documento listo: {ruta}"


def responder(texto):
    t = texto.strip().rstrip(".?!").lstrip("¿¡")
    if m := re.match(r"(?:abre|abrir)\s+(.+)", t, re.I):
        return abrir_app(m[1]) or "No encontré esa aplicación."
    if m := re.search(r"\b(?:clima|tiempo)\b(?:\s+(?:en|de)\s+(.+))?", t, re.I):
        return clima(m[1] or "")
    if m := re.match(r"(?:pon|ponme|reproduce)\s+(.+?)(?:\s+en\s+(spotify|youtube))?$", t, re.I):
        return musica(m[1], (m[2] or "youtube").lower())
    if m := re.match(r"(?:crea|crear|haz)\s+(?:un\s+)?documento\s+(.+)", t, re.I):
        return crear_documento(m[1])
    if m := re.match(r"(?:busca|buscar)\s+(?:(?:el\s+)?archivo\s+)?(.+)", t, re.I):
        return buscar_archivos(m[1])
    if re.search(r"\b(hora|fecha|día)\b", t, re.I):
        return datetime.datetime.now().strftime("%d/%m/%Y, %H:%M")
    return abrir_app(t) or AYUDA


if __name__ == "__main__":
    consulta = " ".join(sys.argv[1:]).strip()
    if not consulta:
        sys.exit(AYUDA)
    try:
        print(responder(consulta))
    except Exception as e:
        sys.exit(f"Valty no pudo hacerlo: {e}")
