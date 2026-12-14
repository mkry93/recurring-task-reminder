#!/usr/bin/env python3
"""Send a reminder over the session bus without placing its title in argv."""

import json
import sys

import dbus


def main():
    payload = json.loads(sys.stdin.readline())
    task_id = payload["taskId"]
    include_actions = payload.get("includeActions", True)
    hints_dict = {"urgency": dbus.Byte(0)}
    app_name = "Recurring Tasks"
    if include_actions:
        actions = [
            {"label": "Ignore", "argv": ["true"]},
            {"label": "Done", "argv": ["omarchy-shell", "io.github.mkry93.task-reminders", "markDone", task_id]},
        ]
        hints_dict["omarchy-actions"] = dbus.String(json.dumps(actions, separators=(",", ":")))
        hints_dict["omarchy-exec-argv"] = dbus.String(json.dumps(actions[0]["argv"], separators=(",", ":")))
        app_name = "omarchy-action"
    hints = dbus.Dictionary(hints_dict, signature="sv")
    bus = dbus.SessionBus()
    notifications = bus.get_object("org.freedesktop.Notifications", "/org/freedesktop/Notifications")
    interface = dbus.Interface(notifications, "org.freedesktop.Notifications")
    interface.Notify(
        app_name, 0, "", payload["headline"], payload["title"],
        dbus.Array([], signature="s"), hints, -1,
    )


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("Recurring Tasks: notification failed: {}".format(error), file=sys.stderr)
        raise SystemExit(1)
