import Gio from 'gi://Gio';
import St from 'gi://St';
import Clutter from 'gi://Clutter';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as PanelMenu from 'resource:///org/gnome/shell/ui/panelMenu.js';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

export default class ValtyButton extends Extension {
    enable() {
        this._b = new PanelMenu.Button(0.0, 'Valty AI', true);
        this._b.add_child(new St.Icon({gicon: Gio.icon_new_for_string(
            '/usr/share/icons/hicolor/scalable/apps/valty-ai.svg'), style_class: 'system-status-icon'}));
        const abrir = () => {
            Gio.Subprocess.new(['valty-ai'], Gio.SubprocessFlags.NONE);
            return Clutter.EVENT_STOP;
        };
        this._b.connect('button-press-event', abrir);
        this._b.connect('touch-event', (a, e) => e.type() === Clutter.EventType.TOUCH_BEGIN ? abrir() : Clutter.EVENT_PROPAGATE);
        Main.panel.addToStatusArea(this.uuid, this._b, 1, 'left');
    }
    disable() {
        this._b?.destroy();
        this._b = null;
    }
}
