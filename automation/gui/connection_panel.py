import tkinter as tk
from tkinter import ttk

from automation.gui import styles


class ConnectionPanel(tk.Frame):
    def __init__(
        self,
        parent,
        launch_callback,
        check_callback,
    ):
        super().__init__(
            parent,
            bg=styles.WHITE,
            highlightbackground=styles.BORDER,
            highlightthickness=1,
        )

        self.launch_callback = launch_callback
        self.check_callback = check_callback

        self.build_panel()

    def build_panel(self):
        title = tk.Label(
            self,
            text="Office Ally Connection",
            font=("Segoe UI", 11, "bold"),
            bg=styles.WHITE,
            fg=styles.TEXT_DARK,
        )
        title.pack(
            anchor="w",
            padx=18,
            pady=(14, 8),
        )

        body = tk.Frame(
            self,
            bg=styles.WHITE,
        )
        body.pack(
            fill="x",
            padx=18,
            pady=(0, 16),
        )

        self.connection_indicator = tk.Label(
            body,
            text="●",
            font=("Segoe UI", 15),
            bg=styles.WHITE,
            fg=styles.ERROR,
        )
        self.connection_indicator.pack(
            side="left",
        )

        self.connection_status_label = tk.Label(
            body,
            text="Not connected",
            font=("Segoe UI", 11, "bold"),
            bg=styles.WHITE,
            fg=styles.TEXT_DARK,
        )
        self.connection_status_label.pack(
            side="left",
            padx=(8, 20),
        )

        self.launch_edge_button = ttk.Button(
            body,
            text="Launch Edge",
            style="Secondary.TButton",
            command=self.launch_callback,
        )
        self.launch_edge_button.pack(
            side="left",
            padx=(0, 8),
        )

        self.check_connection_button = ttk.Button(
            body,
            text="Check Connection",
            style="Secondary.TButton",
            command=self.check_callback,
        )
        self.check_connection_button.pack(
            side="left",
        )

    def set_connected(self, connected, message=None):
        if connected:
            self.connection_indicator.config(
                fg=styles.SUCCESS,
            )
            self.connection_status_label.config(
                text=message or "Connected",
            )
        else:
            self.connection_indicator.config(
                fg=styles.ERROR,
            )
            self.connection_status_label.config(
                text=message or "Not connected",
            )

    def set_status_message(self, message):
        self.connection_status_label.config(
            text=message,
        )