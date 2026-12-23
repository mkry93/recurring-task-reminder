#!/usr/bin/env python3
"""Send a reminder over the session bus without placing its title in argv."""

import json
import sys

import dbus


def main():
    payload = json.loads(sys.stdin.readline())
    task_id = payload["taskId"]
    due_at = payload.get("dueAt")
    replaces_id = int(payload.get("replacesId") or 0)
    include_actions = payload.get("includeActions", True)
    hints_dict = {"urgency": dbus.Byte(1)}
    # Use omarchy-action so all reminders bypass Do Not Disturb and fullscreen quiet mode.
    app_name = "omarchy-action"
    if include_actions:
        if due_at is not None:
            done_argv = ["omarchy-shell", "io.github.mkry93.task-reminders", "markDoneAt", task_id, str(int(due_at))]
        else:
            done_argv = ["omarchy-shell", "io.github.mkry93.task-reminders", "markDone", task_id]
        actions = [
            {"label": "Ignore", "argv": ["true"]},
            {"label": "Done", "argv": done_argv},
        ]
        hints_dict["omarchy-actions"] = dbus.String(json.dumps(actions, separators=(",", ":")))
        hints_dict["omarchy-exec-argv"] = dbus.String(json.dumps(actions[0]["argv"], separators=(",", ":")))
    hints = dbus.Dictionary(hints_dict, signature="sv")
    bus = dbus.SessionBus()
    notifications = bus.get_object("org.freedesktop.Notifications", "/org/freedesktop/Notifications")
    interface = dbus.Interface(notifications, "org.freedesktop.Notifications")
    nid = interface.Notify(
        app_name, replaces_id, "task-due-symbolic", payload["headline"], payload["title"],
        dbus.Array([], signature="s"), hints, 30000,
    )
    print(int(nid))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("Recurring Tasks: notification failed: {}".format(error), file=sys.stderr)
        raise SystemExit(1)
