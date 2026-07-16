import os
import socket
import subprocess
import time
from pathlib import Path


CDP_HOST = "127.0.0.1"
CDP_PORT = 9222
CDP_URL = f"http://{CDP_HOST}:{CDP_PORT}"

EDGE_PROFILE_DIR = (
    Path.home()
    / "DarrenLazyMachine"
    / "EdgeProfile"
)


def is_edge_debug_running(timeout=1.0):
    """
    Returns True when Edge remote debugging is available
    on port 9222.
    """

    try:
        with socket.create_connection(
            (CDP_HOST, CDP_PORT),
            timeout=timeout,
        ):
            return True

    except OSError:
        return False


def find_edge_executable():
    """
    Finds Microsoft Edge on Windows.
    """

    local_app_data = os.environ.get(
        "LOCALAPPDATA",
        "",
    )

    possible_paths = [
        Path(
            r"C:\Program Files (x86)\Microsoft\Edge"
            r"\Application\msedge.exe"
        ),
        Path(
            r"C:\Program Files\Microsoft\Edge"
            r"\Application\msedge.exe"
        ),
        (
            Path(local_app_data)
            / "Microsoft"
            / "Edge"
            / "Application"
            / "msedge.exe"
        ),
    ]

    for path in possible_paths:
        if path.exists():
            return path

    raise FileNotFoundError(
        "Microsoft Edge could not be found."
    )


def launch_edge_debug(
    start_url="https://www.officeally.com/",
    wait_seconds=15,
):
    """
    Launches a dedicated Edge profile with remote
    debugging enabled.
    """

    if is_edge_debug_running():
        return {
            "started": False,
            "connected": True,
            "message": (
                "Edge debug mode is already running."
            ),
        }

    edge_executable = find_edge_executable()

    EDGE_PROFILE_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    command = [
        str(edge_executable),
        f"--remote-debugging-port={CDP_PORT}",
        f"--user-data-dir={EDGE_PROFILE_DIR}",
        "--no-first-run",
        "--no-default-browser-check",
        start_url,
    ]

    creation_flags = 0

    if os.name == "nt":
        creation_flags = (
            subprocess.CREATE_NEW_PROCESS_GROUP
        )

    subprocess.Popen(
        command,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=creation_flags,
    )

    deadline = time.time() + wait_seconds

    while time.time() < deadline:
        if is_edge_debug_running():
            return {
                "started": True,
                "connected": True,
                "message": (
                    "Edge opened in debug mode."
                ),
            }

        time.sleep(0.5)

    return {
        "started": True,
        "connected": False,
        "message": (
            "Edge opened, but the debug connection "
            "was not available in time."
        ),
    }