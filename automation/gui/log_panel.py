import tkinter as tk

from automation.gui import styles


class LogPanel(tk.Frame):
    def __init__(self, parent):
        super().__init__(
            parent,
            bg=styles.WHITE,
            highlightbackground=styles.BORDER,
            highlightthickness=1,
        )

        self.build_panel()

    def build_panel(self):
        title = tk.Label(
            self,
            text="Activity Log",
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
            fill="both",
            expand=True,
            padx=18,
            pady=(0, 16),
        )

        scrollbar = tk.Scrollbar(
            body,
        )
        scrollbar.pack(
            side="right",
            fill="y",
        )

        self.log_text = tk.Text(
            body,
            height=8,
            font=("Consolas", 9),
            bg="#FAFBFC",
            fg=styles.TEXT_DARK,
            relief="solid",
            borderwidth=1,
            state="disabled",
            wrap="word",
            yscrollcommand=scrollbar.set,
        )
        self.log_text.pack(
            side="left",
            fill="both",
            expand=True,
        )

        scrollbar.config(
            command=self.log_text.yview,
        )

    def add_log(self, message):
        self.log_text.config(
            state="normal",
        )

        self.log_text.insert(
            "end",
            f"{message}\n",
        )

        self.log_text.see(
            "end",
        )

        self.log_text.config(
            state="disabled",
        )

    def clear(self):
        self.log_text.config(
            state="normal",
        )

        self.log_text.delete(
            "1.0",
            "end",
        )

        self.log_text.config(
            state="disabled",
        )