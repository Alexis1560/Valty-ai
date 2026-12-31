#!/usr/bin/env python3
"""Backend de Valty AI. Uso: valty-assistant.py "tu pregunta" """
import configparser, json, os, signal, subprocess, sys, time, urllib.error, urllib.request
from pathlib import Path

CONF = Path("/etc/valty-ai.conf")
MODELO = os.environ.get("VALTY_MODEL") or (CONF.read_text().strip() if CONF.exists() else "") or "qwen3.5:4b"
URL = "http://127.0.0.1:11434"
BASE = next((d for d in (Path.home() / "VALT-APPS", Path.home() / "VALT-apps") if d.is_dir()), Path.home() / "VALT-APPS")
os.environ["OLLAMA_MODELS"] = str(BASE / "valty-ai" / "modelos")
SISTEMA = ("Eres Valty, el asistente de VALT OS. Responde en español, breve y claro. "
           "Si no sabes algo, dilo. No inventes comandos ni datos.")


def abrir_app(texto):
    palabras = texto.strip().split(maxsplit=1)
    if len(palabras) < 2 or palabras[0].lower() not in ("abre", "abrir"):
        return None
    buscado = palabras[1].lower()
    for carpeta in (Path.home() / ".local/share/applications", Path("/usr/share/applications")):
        for ruta in sorted(carpeta.glob("*.desktop")):
            cp = configparser.ConfigParser(interpolation=None, strict=False)
            try:
                cp.read(ruta, encoding="utf-8")
                app = cp["Desktop Entry"]
            except Exception:
                continue
            nombres = (app.get("Name[es]", ""), app.get("Name", ""))
            if app.get("NoDisplay") != "true" and any(buscado in n.lower() for n in nombres):
                subprocess.Popen(["gio", "launch", str(ruta)], start_new_session=True)
                return f"Abriendo {nombres[0] or nombres[1]}."
    return None


def activo():
    try:
        urllib.request.urlopen(URL, timeout=1)
        return True
    except OSError:
        return False


def enviar(ruta, datos, espera=180):
    pedido = urllib.request.Request(URL + ruta, json.dumps(datos).encode(),
                                    {"Content-Type": "application/json"})
    return urllib.request.urlopen(pedido, timeout=espera)


def asegurar_modelo():
    try:
        enviar("/api/show", {"model": MODELO}).close()
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        with enviar("/api/pull", {"model": MODELO}, 600) as r:
            for linea in r:
                error = json.loads(linea).get("error")
                if error:
                    raise RuntimeError(error)


def preguntar(texto=None):
    servidor = None
    try:
        if not activo():
            servidor = subprocess.Popen(["ollama", "serve"], start_new_session=True,
                                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            for _ in range(50):
                if activo():
                    break
                time.sleep(0.2)
        datos = {"model": MODELO, "system": SISTEMA, "prompt": texto,
                 "stream": False, "think": False, "keep_alive": 0}
        asegurar_modelo()
        if texto is None:
            return "Modelo listo."
        with enviar("/api/generate", datos) as r:
            return json.load(r)["response"].strip()
    finally:
        if servidor:
            os.killpg(servidor.pid, signal.SIGTERM)
            servidor.wait()


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    consulta = " ".join(sys.argv[1:]).strip()
    if not consulta:
        sys.exit("Escribe una pregunta.")
    try:
        print(preguntar() if consulta == "--preparar" else abrir_app(consulta) or preguntar(consulta))
    except Exception as e:
        sys.exit(f"Valty no pudo responder: {e}")
