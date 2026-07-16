import tkinter as tk
from tkinter import ttk

from automation.gui import styles


class ProgressPanel(tk.Frame):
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
            text="Automation Progress",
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

        info_grid = tk.Frame(
            body,
            bg=styles.WHITE,
        )
        info_grid.pack(
            fill="x",
        )

        info_grid.columnconfigure(
            1,
            weight=1,
        )

        self.current_patient_value = self.add_info_row(
            info_grid,
            row=0,
            label="Current Patient:",
            value="-",
        )

        self.current_step_value = self.add_info_row(
            info_grid,
            row=1,
            label="Current Step:",
            value="Waiting",
        )

        self.patient_count_value = self.add_info_row(
            info_grid,
            row=2,
            label="Patient Progress:",
            value="0 of 0",
        )

        self.statistics_value = self.add_info_row(
            info_grid,
            row=3,
            label="Results:",
            value=(
                "Completed: 0   "
                "Failed: 0   "
                "Claim Pages: 0"
            ),
        )

        self.progress_var = tk.DoubleVar(
            value=0,
        )

        self.progress_bar = ttk.Progressbar(
            body,
            variable=self.progress_var,
            maximum=100,
            style="App.Horizontal.TProgressbar",
        )
        self.progress_bar.pack(
            fill="x",
            pady=(14, 4),
        )

        self.progress_percent_label = tk.Label(
            body,
            text="0%",
            font=("Segoe UI", 9),
            bg=styles.WHITE,
            fg=styles.TEXT_MUTED,
        )
        self.progress_percent_label.pack(
            anchor="e",
        )

    def add_info_row(
        self,
        parent,
        row,
        label,
        value,
    ):
        label_widget = tk.Label(
            parent,
            text=label,
            font=("Segoe UI", 10, "bold"),
            bg=styles.WHITE,
            fg=styles.TEXT_DARK,
        )
        label_widget.grid(
            row=row,
            column=0,
            sticky="w",
            pady=3,
            padx=(0, 14),
        )

        value_widget = tk.Label(
            parent,
            text=value,
            font=("Segoe UI", 10),
            bg=styles.WHITE,
            fg=styles.TEXT_DARK,
        )
        value_widget.grid(
            row=row,
            column=1,
            sticky="w",
            pady=3,
        )

        return value_widget

    def set_current_patient(self, patient_name):
        self.current_patient_value.config(
            text=patient_name or "-",
        )

    def set_current_step(self, step):
        self.current_step_value.config(
            text=step or "Waiting",
        )

    def set_patient_progress(
        self,
        current,
        total,
    ):
        self.patient_count_value.config(
            text=f"{current} of {total}",
        )

        if total > 0:
            percentage = (
                current / total
            ) * 100
        else:
            percentage = 0

        self.set_progress(percentage)

    def set_statistics(
        self,
        completed=0,
        failed=0,
        claim_pages=0,
    ):
        self.statistics_value.config(
            text=(
                f"Completed: {completed}   "
                f"Failed: {failed}   "
                f"Claim Pages: {claim_pages}"
            ),
        )

    def set_preparation_statistics(
        self,
        patient_count,
        validation_issues,
        unmatched_addresses,
    ):
        self.statistics_value.config(
            text=(
                f"Patients: {patient_count}   "
                f"Validation Issues: "
                f"{validation_issues}   "
                f"Unmatched Addresses: "
                f"{unmatched_addresses}"
            ),
        )

    def set_progress(self, percentage):
        percentage = max(
            0,
            min(float(percentage), 100),
        )

        self.progress_var.set(
            percentage,
        )

        self.progress_percent_label.config(
            text=f"{percentage:.0f}%",
        )

    def reset(self):
        self.set_current_patient("-")
        self.set_current_step("Waiting")

        self.patient_count_value.config(
            text="0 of 0",
        )

        self.set_statistics(
            completed=0,
            failed=0,
            claim_pages=0,
        )

        self.set_progress(0)