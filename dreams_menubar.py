"""#326 The dream workshop in the menu bar of the Mac: a star (✺) with the scene's progress, the status, the scene under way
(its part, step, progress and the time left) and Start, Pause, Stop, Automatic. What it shows and offers is
`workshop.menu` (tested); this file only draws it with AppKit (pyobjc, already there for Syphon) and is started by its
launchd agent (`dream-dreams install`). It reads the service's status file every 2 s and writes only the mode."""
import objc
from AppKit import (NSApplication, NSApplicationActivationPolicyAccessory, NSMenu, NSMenuItem, NSStatusBar,
                    NSVariableStatusItemLength)
from Foundation import NSObject, NSTimer

import workshop


class Bar(NSObject):
    def init(self):
        self = objc.super(Bar, self).init()
        if self is None:
            return None
        self.item = NSStatusBar.systemStatusBar().statusItemWithLength_(NSVariableStatusItemLength)
        self.shown = None
        self.tick_(None)
        self.timer = NSTimer.scheduledTimerWithTimeInterval_target_selector_userInfo_repeats_(
            2.0, self, "tick:", None, True)
        return self

    def tick_(self, timer):
        try:
            m = workshop.menu(workshop.status())
        except Exception as e:                       # a broken status file never ends the widget
            m = {"title": "✺ ?", "lines": [repr(e)[:80]], "actions": []}
        if m == self.shown:
            return
        self.shown = m
        self.item.button().setTitle_(m["title"])
        menu = NSMenu.alloc().init()
        menu.setAutoenablesItems_(False)
        for line in m["lines"]:
            it = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(line, None, "")
            it.setEnabled_(False)
            menu.addItem_(it)
        menu.addItem_(NSMenuItem.separatorItem())
        for key, label, enabled in m["actions"]:
            it = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(label, "act:", "")
            it.setTarget_(self)
            it.setRepresentedObject_(key)
            it.setEnabled_(bool(enabled))
            menu.addItem_(it)
        menu.addItem_(NSMenuItem.separatorItem())
        menu.addItem_(NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(workshop.i18n.t("Quit"), "terminate:", ""))
        self.item.setMenu_(menu)

    def act_(self, sender):
        key = str(sender.representedObject())
        if key == "library":
            workshop.open_library()
        elif key in workshop.MODES:
            workshop.set_mode(key)
        self.shown = None
        self.tick_(None)


def main():
    app = NSApplication.sharedApplication()
    app.setActivationPolicy_(NSApplicationActivationPolicyAccessory)   # no Dock icon, only the menu bar
    bar = Bar.alloc().init()
    app.run()
    del bar


if __name__ == "__main__":
    main()
