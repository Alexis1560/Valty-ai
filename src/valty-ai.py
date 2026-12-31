#!/usr/bin/env python3
import json, subprocess, threading, time
from pathlib import Path
import gi
gi.require_version("Gtk", "3.0")
gi.require_foreign("cairo")
from gi.repository import Gtk, Gdk, GLib

BACKEND = "/usr/lib/valty-ai/valty-assistant.py"
ICONO = "/usr/share/icons/hicolor/scalable/apps/valty-ai.svg"
MARCA = Path.home() / ".cache/valty-ai/ultima-revision"
DIAS = 7

class Valty(Gtk.Window):
    def __init__(self):
        super().__init__(title="Valty AI")
        self.set_default_size(440, -1)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.proc, self.fase, self.timer = None, 0.0, None
        caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, border_width=12)
        self.add(caja)
        self.linea = Gtk.DrawingArea()
        self.linea.set_size_request(-1, 3)
        self.linea.connect("draw", self.dibujar)
        caja.add(self.linea)
        caja.add(Gtk.Image.new_from_file(ICONO))
        self.entrada = Gtk.Entry(placeholder_text="Pregunta o escribe: abre firefox")
        self.entrada.connect("activate", self.enviar)
        caja.add(self.entrada)
        self.texto = Gtk.Label(wrap=True, selectable=True, xalign=0, max_width_chars=50)
        caja.add(self.texto)
        self.boton = Gtk.Button(label="Actualizar Valty", no_show_all=True)
        self.boton.connect("clicked", self.actualizar)
        caja.add(self.boton)
        self.connect("key-press-event", lambda w, e: e.keyval == Gdk.KEY_Escape and (self.close() or True))
        self.connect("destroy", self.salir)
        self.show_all()
        self.entrada.grab_focus()
        self.en_hilo(self.revisar)

    def en_hilo(self, f):
        threading.Thread(target=f, daemon=True).start()

    def dibujar(self, w, cr):
        if not self.timer:
            return
        ancho = w.get_allocated_width()
        largo = ancho / 2 * min(self.fase / 0.75, 1)
        cr.set_source_rgba(0.91, 0.125, 0.22, min(1, (1 - self.fase) * 4))
        cr.rectangle(ancho - largo, 0, largo, 3)
        cr.fill()

    def tic(self):
        self.fase = (self.fase + 0.025) % 1
        self.linea.queue_draw()
        return True

    def enviar(self, _):
        consulta = self.entrada.get_text().strip()
        if not consulta or self.proc:
            return
        self.texto.set_text("Pensando… La primera vez descargo el modelo y puede tardar.")
        self.timer = GLib.timeout_add(30, self.tic)
        self.proc = subprocess.Popen(["python3", BACKEND, consulta], text=True,
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.en_hilo(self.esperar)

    def esperar(self):
        salida, error = self.proc.communicate()
        GLib.idle_add(self.mostrar, salida or error)

    def mostrar(self, respuesta):
        GLib.source_remove(self.timer)
        self.timer = self.proc = None
        self.linea.queue_draw()
        self.texto.set_text(respuesta.strip())

    def revisar(self):
        try:
            if MARCA.exists() and time.time() - MARCA.stat().st_mtime < DIAS * 86400:
                return
            r = subprocess.run(["valty-update", "--check"], capture_output=True, text=True, timeout=20)
            if r.returncode == 0:
                MARCA.parent.mkdir(parents=True, exist_ok=True)
                if json.loads(r.stdout)["hay"]:
                    GLib.idle_add(self.boton.show)
                else:
                    MARCA.touch()
        except Exception:
            pass

    def actualizar(self, _):
        self.boton.set_sensitive(False)
        self.texto.set_text("Actualizando…")
        def tarea():
            r = subprocess.run(["valty-update", "--install"], capture_output=True)
            GLib.idle_add(self.texto.set_text, "Listo. Cierra y vuelve a abrir Valty."
                          if r.returncode == 0 else "No se pudo actualizar.")
            GLib.idle_add(self.boton.set_sensitive, True)
        self.en_hilo(tarea)

    def salir(self, _):
        if self.proc:
            self.proc.terminate()
            self.proc.wait()
        Gtk.main_quit()

Valty()
Gtk.main()
