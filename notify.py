#!/usr/bin/env python3
"""Send a reminder over the session bus without placing its title in argv."""

import json
import sys

import dbus


def main():
    payload = json.loads(sys.stdin.readline())
    task_id = payload["taskId"]
    actions = [
        {"label": "Ignore", "argv": ["true"]},
        {"label": "Done", "argv": ["qs", "ipc", "call", "io.github.mkry93.task-reminders", "markDone", task_id]},
    ]
    hints = dbus.Dictionary(
        {
            "urgency": dbus.Byte(0),
            "omarchy-actions": dbus.String(json.dumps(actions, separators=(",", ":"))),
            "omarchy-exec-argv": dbus.String(json.dumps(actions[0]["argv"], separators=(",", ":"))),
        },
        signature="sv",
    )
    bus = dbus.SessionBus()
    notifications = bus.get_object("org.freedesktop.Notifications", "/org/freedesktop/Notifications")
    interface = dbus.Interface(notifications, "org.freedesktop.Notifications")
    interface.Notify(
        "omarchy-action", 0, "", payload["headline"], payload["title"],
        dbus.Array([], signature="s"), hints, -1,
    )


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("Recurring Tasks: notification failed: {}".format(error), file=sys.stderr)
        raise SystemExit(1)
