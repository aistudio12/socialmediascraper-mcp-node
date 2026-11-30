"""Original MIT test diagnostic, not a production network sandbox."""
import socket
import sys

attempts = 0


def _observe(event, args):
    global attempts
    if event == "socket.connect" and args[0].family in (socket.AF_INET, socket.AF_INET6):
        attempts += 1
        raise PermissionError("This test refuses external Python socket connections")


sys.addaudithook(_observe)
