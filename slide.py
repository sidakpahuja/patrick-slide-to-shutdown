#!/usr/bin/env python3
import argparse
import datetime
import math
import os
import subprocess
import time
from urllib.parse import urlparse, unquote
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, Gio, GLib, GdkPixbuf, Pango, PangoCairo

parser = argparse.ArgumentParser()
parser.add_argument("--dry-run", action="store_true", help="Exit instead of powering off")
parser.add_argument("--threshold", type=float, default=.65)
args = parser.parse_args()
if not .3 <= args.threshold <= .95:
    parser.error("threshold must be between .3 and .95")

class Slide(Gtk.Window):
    def __init__(self):
        super().__init__(title="Patrick Slide to Shutdown")
        self.set_decorated(False)
        self.set_keep_above(True)
        self.fullscreen()
        self.area = Gtk.DrawingArea()
        self.add(self.area)
        self.area.add_events(Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.BUTTON_RELEASE_MASK | Gdk.EventMask.POINTER_MOTION_MASK)
        self.area.connect("draw", self.draw)
        self.area.connect("button-press-event", self.press)
        self.area.connect("motion-notify-event", self.motion)
        self.area.connect("button-release-event", self.release)
        self.connect("key-press-event", self.key)
        self.connect("destroy", Gtk.main_quit)
        self.pos = -1.0
        self.target = .58
        self.drag = None
        self.action = None
        self.last = time.monotonic()
        self.wall = None
        try:
            settings = Gio.Settings.new("org.cinnamon.desktop.background")
            uri = urlparse(settings.get_string("picture-uri"))
            if uri.scheme == "file":
                self.wall = GdkPixbuf.Pixbuf.new_from_file(unquote(uri.path))
        except (GLib.Error, ValueError):
            pass
        self.scaled = None
        self.cache_size = None
        self.area.add_tick_callback(self.tick)
        self.show_all()

    def tick(self, widget, clock):
        now = time.monotonic()
        dt = min(.05, now-self.last)
        self.last = now
        if self.drag is None:
            self.pos += (self.target-self.pos)*(1-math.exp(-dt*16))
            if abs(self.pos-self.target)<.005:
                self.pos=self.target
                if self.action:
                    if self.action=="shutdown" and not args.dry_run:
                        try:
                            subprocess.Popen(["systemctl","poweroff"])
                        except OSError as exc:
                            print(exc)
                    self.destroy()
                    return False
        self.area.queue_draw()
        return True

    def label(self, cr, text, size, x, y, alpha=1):
        layout=PangoCairo.create_layout(cr)
        layout.set_text(text,-1)
        layout.set_font_description(Pango.FontDescription.from_string("Sans "+str(size)))
        w,h=layout.get_pixel_size()
        cr.set_source_rgba(1,1,1,alpha)
        cr.move_to(x-w/2,y-h/2)
        PangoCairo.show_layout(cr,layout)

    def draw(self, widget, cr):
        w,h=widget.get_allocated_width(),widget.get_allocated_height()
        cr.set_source_rgb(.055,.065,.085)
        cr.paint()
        self.label(cr,"Esc to cancel  •  Drag down to shut down",14,w/2,h*.91,.65)
        bottom=self.pos*h
        cr.save()
        cr.rectangle(0,0,w,max(0,bottom))
        cr.clip()
        if self.wall:
            if self.cache_size!=(w,h):
                scale=max(w/self.wall.get_width(),h/self.wall.get_height())
                self.scaled=self.wall.scale_simple(max(1,int(self.wall.get_width()*scale)),max(1,int(self.wall.get_height()*scale)),GdkPixbuf.InterpType.BILINEAR)
                self.cache_size=(w,h)
            Gdk.cairo_set_source_pixbuf(cr,self.scaled,(w-self.scaled.get_width())/2,bottom-h+(h-self.scaled.get_height())/2)
            cr.paint()
        else:
            cr.set_source_rgb(.13,.21,.32)
            cr.paint()
        cr.set_source_rgba(0,0,0,.34)
        cr.paint()
        now=datetime.datetime.now()
        self.label(cr,now.strftime("%H:%M"),54,w/2,bottom-h*.31)
        self.label(cr,now.strftime("%A, %d %B"),18,w/2,bottom-h*.23)
        self.label(cr,"Release to shut down" if self.drag and self.pos>=args.threshold else "Slide to shut down your PC",20,w/2,bottom-65)
        self.label(cr,"⌄",28,w/2,bottom-30)
        cr.restore()
        return False

    def press(self, widget, event):
        if event.button==1 and not self.action and event.y<=self.pos*widget.get_allocated_height():
            self.drag=(event.y,self.pos)
            return True
        return False

    def motion(self, widget, event):
        if self.drag:
            self.pos=max(-.1,min(1.05,self.drag[1]+(event.y-self.drag[0])/widget.get_allocated_height()))
        return True

    def release(self, widget, event):
        if self.drag is not None and event.button==1:
            self.drag=None
            if self.pos>=args.threshold:
                self.target=1.05
                self.action="shutdown"
            elif self.pos<.32:
                self.cancel()
            else:
                self.target=.58
        return True

    def cancel(self):
        self.drag=None
        self.target=-.05
        self.action="cancel"

    def key(self, widget, event):
        if event.keyval==Gdk.KEY_Escape:
            self.cancel()
            return True
        return False

Slide()
Gtk.main()
