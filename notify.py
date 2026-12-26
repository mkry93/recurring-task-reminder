#!/usr/bin/env python3
"""Send a reminder over the session bus without placing its title in argv."""

import json
import sys

import dbus


def main():
    payload = json.loads(sys.stdin.readline())
    bus = dbus.SessionBus()
    notifications = bus.get_object("org.freedesktop.Notifications", "/org/freedesktop/Notifications")
    interface = dbus.Interface(notifications, "org.freedesktop.Notifications")
    if payload.get("action") == "close":
        for raw_id in payload.get("notificationIds") or []:
            try:
                nid = int(raw_id)
                if nid > 0:
                    interface.CloseNotification(dbus.UInt32(nid))
            except Exception:
                pass
        return
    task_id = payload["taskId"]
    due_at = payload.get("dueAt")
    replaces_id = int(payload.get("replacesId") or 0)
    include_actions = payload.get("includeActions", True)
    sticky = bool(payload.get("sticky", False))
    hints_dict = {"urgency": dbus.Byte(2 if sticky else 1)}
    expire_timeout = 0 if sticky else 30000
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
    nid = interface.Notify(
        app_name, replaces_id, "task-due-symbolic", payload["headline"], payload["title"],
        dbus.Array([], signature="s"), hints, expire_timeout,
    )
    print(int(nid))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("Recurring Tasks: notification failed: {}".format(error), file=sys.stderr)
        raise SystemExit(1)
