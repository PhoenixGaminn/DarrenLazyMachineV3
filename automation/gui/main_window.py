import math
import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from automation.browser import get_officeally_page
from automation.edge_launcher import (
    is_edge_debug_running,
    launch_edge_debug,
)
from automation.gui import styles
from automation.gui.connection_panel import ConnectionPanel
from automation.gui.log_panel import LogPanel
from automation.gui.progress_panel import ProgressPanel
from automation.pipeline.claim_data_pipeline import (
    prepare_claim_data,
)
from automation.repositories.payer_repository import (
    PayerRepository,
)
from automation.validators.claim_preflight import (
    ClaimPreflightValidator,
)
from automation.workflows.claim_workflow import (
    ClaimWorkflow,
)

from scripts.config_loader import load_settings


class MainWindow:
    def __init__(self):
        self.root = tk.Tk()

        self.root.title("DarrenLazyMachine")
        self.root.geometry("1000x860")
        self.root.minsize(900, 780)
        self.root.configure(bg=styles.BACKGROUND)

        self.prepared_data = None
        self.validation_results = []
        self.stop_requested = False
        self.automation_running = False

        self.total_patients = 0
        self.completed_patients = 0
        self.failed_patients = 0
        self.total_claim_pages = 0

        self.configure_styles()
        self.build_window()

        self.root.after(
            500,
            self.check_connection_silent,
        )

    # =====================================================
    # Styles
    # =====================================================

    def configure_styles(self):
        style = ttk.Style()

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Primary.TButton",
            font=("Segoe UI", 11, "bold"),
            padding=(18, 10),
            background=styles.DARK_BLUE,
            foreground=styles.WHITE,
        )

        style.map(
            "Primary.TButton",
            background=[
                ("active", styles.LIGHT_BLUE),
                ("disabled", "#AAB7C4"),
            ],
            foreground=[
                ("disabled", "#EEF2F6"),
            ],
        )

        style.configure(
            "Success.TButton",
            font=("Segoe UI", 11, "bold"),
            padding=(18, 10),
            background=styles.SUCCESS,
            foreground=styles.WHITE,
        )

        style.map(
            "Success.TButton",
            background=[
                ("active", "#157347"),
                ("disabled", "#AAB7C4"),
            ],
            foreground=[
                ("disabled", "#EEF2F6"),
            ],
        )

        style.configure(
            "Secondary.TButton",
            font=("Segoe UI", 10),
            padding=(14, 8),
        )

        style.configure(
            "Payer.TRadiobutton",
            font=("Segoe UI", 11, "bold"),
            background=styles.WHITE,
            foreground=styles.TEXT_DARK,
            padding=(8, 6),
        )

        style.map(
            "Payer.TRadiobutton",
            background=[
                ("active", styles.WHITE),
                ("selected", styles.WHITE),
            ],
            foreground=[
                ("selected", styles.DARK_BLUE),
            ],
        )

        style.configure(
            "App.Horizontal.TProgressbar",
            troughcolor="#E5EAF0",
            background=styles.LIGHT_BLUE,
            thickness=18,
        )

    # =====================================================
    # Main Layout
    # =====================================================

    def build_window(self):
        self.build_header()

        content = tk.Frame(
            self.root,
            bg=styles.BACKGROUND,
        )
        content.pack(
            fill="both",
            expand=True,
            padx=24,
            pady=20,
        )

        self.connection_panel = ConnectionPanel(
            content,
            launch_callback=self.launch_edge,
            check_callback=self.check_connection,
        )
        self.connection_panel.pack(
            fill="x",
            pady=(0, 14),
        )

        self.build_payer_panel(content)
        self.build_workbook_panel(content)

        self.progress_panel = ProgressPanel(content)
        self.progress_panel.pack(
            fill="x",
            pady=(0, 14),
        )

        self.log_panel = LogPanel(content)
        self.log_panel.pack(
            fill="both",
            expand=True,
            pady=(0, 14),
        )

        self.build_action_bar(content)

        self.log_panel.add_log("Application ready.")
        self.log_panel.add_log(
            "Step 1: Select a source workbook and prepare claims."
        )
        self.log_panel.add_log(
            "Step 2: Review the cleaned workbook, then create claims."
        )

    # =====================================================
    # Header
    # =====================================================

    def build_header(self):
        header = tk.Frame(
            self.root,
            bg=styles.DARK_BLUE,
            height=88,
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        title_container = tk.Frame(
            header,
            bg=styles.DARK_BLUE,
        )
        title_container.pack(
            side="left",
            padx=24,
            pady=14,
        )

        title = tk.Label(
            title_container,
            text="DarrenLazyMachine",
            font=("Segoe UI", 22, "bold"),
            bg=styles.DARK_BLUE,
            fg=styles.WHITE,
        )
        title.pack(anchor="w")

        subtitle = tk.Label(
            title_container,
            text="Office Ally Claim Automation",
            font=("Segoe UI", 10),
            bg=styles.DARK_BLUE,
            fg="#DCEBFA",
        )
        subtitle.pack(anchor="w")

        version = tk.Label(
            header,
            text="Version 1.0",
            font=("Segoe UI", 9),
            bg=styles.DARK_BLUE,
            fg="#DCEBFA",
        )
        version.pack(
            side="right",
            padx=24,
        )

    # =====================================================
    # Shared Panel
    # =====================================================

    def create_panel(
        self,
        parent,
        title,
    ):
        outer = tk.Frame(
            parent,
            bg=styles.WHITE,
            highlightbackground=styles.BORDER,
            highlightthickness=1,
        )
        outer.pack(
            fill="x",
            pady=(0, 14),
        )

        title_label = tk.Label(
            outer,
            text=title,
            font=("Segoe UI", 11, "bold"),
            bg=styles.WHITE,
            fg=styles.TEXT_DARK,
        )
        title_label.pack(
            anchor="w",
            padx=18,
            pady=(14, 8),
        )

        body = tk.Frame(
            outer,
            bg=styles.WHITE,
        )
        body.pack(
            fill="x",
            padx=18,
            pady=(0, 16),
        )

        return body

    # =====================================================
    # Payer Selection
    # =====================================================

    def build_payer_panel(
        self,
        parent,
    ):
        body = self.create_panel(
            parent,
            "Payer Selection",
        )

        row = tk.Frame(
            body,
            bg=styles.WHITE,
        )
        row.pack(fill="x")

        self.payer_var = tk.StringVar(
            value="HCLA_VFC",
        )

        instruction = tk.Label(
            row,
            text="Select the payer configuration for this run:",
            font=("Segoe UI", 10),
            bg=styles.WHITE,
            fg=styles.TEXT_MUTED,
        )
        instruction.pack(
            side="left",
            padx=(0, 20),
        )

        hcla_button = ttk.Radiobutton(
            row,
            text="HCLA",
            value="HCLA_VFC",
            variable=self.payer_var,
            style="Payer.TRadiobutton",
            command=self.on_payer_changed,
        )
        hcla_button.pack(
            side="left",
            padx=(0, 18),
        )

        iehp_button = ttk.Radiobutton(
            row,
            text="IEHP",
            value="IEHP",
            variable=self.payer_var,
            style="Payer.TRadiobutton",
            command=self.on_payer_changed,
        )
        iehp_button.pack(side="left")

        self.selected_payer_label = tk.Label(
            row,
            text="Selected: HCLA",
            font=("Segoe UI", 10, "bold"),
            bg=styles.WHITE,
            fg=styles.DARK_BLUE,
        )
        self.selected_payer_label.pack(
            side="right",
        )

    # =====================================================
    # Source Workbook
    # =====================================================

    def build_workbook_panel(
        self,
        parent,
    ):
        body = self.create_panel(
            parent,
            "Source Workbook",
        )

        row = tk.Frame(
            body,
            bg=styles.WHITE,
        )
        row.pack(fill="x")

        self.workbook_var = tk.StringVar(
            value="No workbook selected",
        )

        workbook_entry = ttk.Entry(
            row,
            textvariable=self.workbook_var,
            state="readonly",
        )
        workbook_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 10),
        )

        self.browse_button = ttk.Button(
            row,
            text="Browse",
            style="Secondary.TButton",
            command=self.browse_source_file,
        )
        self.browse_button.pack(side="right")

        self.open_cleaned_button = ttk.Button(
            row,
            text="Open Cleaned Workbook",
            style="Secondary.TButton",
            command=self.open_cleaned_workbook,
            state="disabled",
        )
        self.open_cleaned_button.pack(
            side="right",
            padx=(0, 8),
        )

    # =====================================================
    # Action Buttons
    # =====================================================

    def build_action_bar(
        self,
        parent,
    ):
        action_bar = tk.Frame(
            parent,
            bg=styles.BACKGROUND,
        )
        action_bar.pack(
            fill="x",
            pady=(4, 0),
        )

        self.create_claims_button = ttk.Button(
            action_bar,
            text="Create Office Ally Claims",
            style="Success.TButton",
            command=self.confirm_and_create_claims,
            state="disabled",
        )
        self.create_claims_button.pack(
            side="right",
        )

        self.prepare_button = ttk.Button(
            action_bar,
            text="Prepare Claims",
            style="Primary.TButton",
            command=self.prepare_claims,
        )
        self.prepare_button.pack(
            side="right",
            padx=(0, 10),
        )

        self.stop_button = ttk.Button(
            action_bar,
            text="Stop",
            style="Secondary.TButton",
            command=self.stop_processing,
            state="disabled",
        )
        self.stop_button.pack(
            side="right",
            padx=(0, 10),
        )

    # =====================================================
    # Edge Connection
    # =====================================================

    def launch_edge(self):
        self.connection_panel.set_status_message(
            "Launching Edge..."
        )

        self.log_panel.add_log(
            "Launching Edge in automation mode..."
        )

        self.root.update_idletasks()

        try:
            result = launch_edge_debug()

            self.connection_panel.set_connected(
                result["connected"],
                result["message"],
            )

            self.log_panel.add_log(
                result["message"]
            )

            if result["connected"]:
                self.log_panel.add_log(
                    "Log into Office Ally before creating claims."
                )

            self.refresh_create_button_state()

        except Exception as error:
            self.connection_panel.set_connected(
                False,
                "Edge launch failed",
            )

            self.log_panel.add_log(
                f"Edge launch failed: {error}"
            )

            messagebox.showerror(
                "Unable to Launch Edge",
                str(error),
            )

    def check_connection(self):
        connected = is_edge_debug_running()

        if connected:
            self.connection_panel.set_connected(
                True,
                "Edge automation connection available",
            )

            self.log_panel.add_log(
                "Edge debug connection confirmed."
            )

        else:
            self.connection_panel.set_connected(
                False,
                "Not connected",
            )

            self.log_panel.add_log(
                "Edge debug connection was not found."
            )

            messagebox.showwarning(
                "Not Connected",
                (
                    "Edge is not running in automation mode.\n\n"
                    "Click Launch Edge first."
                ),
            )

        self.refresh_create_button_state()

    def check_connection_silent(self):
        connected = is_edge_debug_running()

        if connected:
            self.connection_panel.set_connected(
                True,
                "Edge automation connection available",
            )

            self.log_panel.add_log(
                "Existing Edge automation session found."
            )

        else:
            self.connection_panel.set_connected(
                False,
                "Not connected",
            )

        self.refresh_create_button_state()

    # =====================================================
    # Workbook Selection
    # =====================================================

    def browse_source_file(self):
        file_path = filedialog.askopenfilename(
            title="Select Raw Claims Workbook",
            filetypes=[
                ("Excel files", "*.xlsx *.xlsm"),
            ],
        )

        if not file_path:
            return

        self.workbook_var.set(file_path)
        self.prepared_data = None
        self.validation_results = []

        self.open_cleaned_button.config(
            state="disabled"
        )

        self.create_claims_button.config(
            state="disabled"
        )

        self.progress_panel.reset()

        self.progress_panel.set_current_step(
            "Source workbook selected"
        )

        self.log_panel.add_log(
            f"Source workbook selected: {file_path}"
        )

    def open_cleaned_workbook(self):
        if not self.prepared_data:
            messagebox.showwarning(
                "No Cleaned Workbook",
                "Prepare the claims first.",
            )
            return

        output_file = self.prepared_data.get(
            "output_file"
        )

        if (
            not output_file
            or not os.path.exists(output_file)
        ):
            messagebox.showerror(
                "File Not Found",
                "The cleaned workbook could not be found.",
            )
            return

        try:
            os.startfile(output_file)

            self.log_panel.add_log(
                f"Opened cleaned workbook: {output_file}"
            )

        except OSError as error:
            messagebox.showerror(
                "Unable to Open Workbook",
                str(error),
            )

    # =====================================================
    # Payer
    # =====================================================

    def on_payer_changed(self):
        selected_payer = self.payer_var.get()

        if selected_payer == "HCLA_VFC":
            display_name = "HCLA"
        elif selected_payer == "IEHP":
            display_name = "IEHP"
        else:
            display_name = selected_payer

        self.selected_payer_label.config(
            text=f"Selected: {display_name}"
        )

        self.log_panel.add_log(
            f"Payer selected: {display_name}"
        )

        self.refresh_create_button_state()

    # =====================================================
    # Stage 1 — Prepare Claims
    # =====================================================

    def prepare_claims(self):
        source_file = self.workbook_var.get()

        if (
            not source_file
            or source_file == "No workbook selected"
        ):
            messagebox.showerror(
                "Source File Required",
                "Select the raw claims workbook first.",
            )
            return

        if not os.path.exists(source_file):
            messagebox.showerror(
                "File Not Found",
                "The selected source workbook could not be found.",
            )
            return

        self.stop_requested = False
        self.prepared_data = None
        self.validation_results = []

        self.set_preparing_state(True)

        self.progress_panel.set_current_step(
            "Preparing claim data"
        )
        self.progress_panel.set_progress(2)

        self.log_panel.add_log(
            "Starting claim preparation..."
        )

        try:
            result = prepare_claim_data(
                source_file
            )

            patients = result["patients"]

            validator = ClaimPreflightValidator()

            validation_results = validator.validate_all(
                patients,
                start_index=0,
            )

            invalid_results = [
                item
                for item in validation_results
                if not item["is_valid"]
            ]

            self.validation_results = validation_results

            if invalid_results:
                self.prepared_data = result

                self.open_cleaned_button.config(
                    state="normal"
                )

                self.progress_panel.set_current_step(
                    "Preflight validation failed"
                )

                self.progress_panel.set_progress(10)

                self.log_panel.add_log(
                    "Preflight validation found patient issues."
                )

                for item in invalid_results:
                    self.log_panel.add_log(
                        f"Patient {item['patient_number']} | "
                        f"{item['name']} | "
                        f"ID: {item['insured_id']}"
                    )

                    for error in item["errors"]:
                        self.log_panel.add_log(
                            f"  - {error}"
                        )

                messagebox.showwarning(
                    "Claims Need Review",
                    (
                        f"{len(invalid_results)} patient(s) failed "
                        "preflight validation.\n\n"
                        "Open the cleaned workbook, correct the issues, "
                        "save it, and click Prepare Claims again."
                    ),
                )

                return

            self.prepared_data = result

            self.total_patients = result[
                "patient_count"
            ]

            estimated_claim_pages = sum(
                max(
                    1,
                    math.ceil(
                        len(patient.dx_codes) / 12
                    ),
                )
                for patient in patients
            )

            self.open_cleaned_button.config(
                state="normal"
            )

            self.progress_panel.set_current_patient("-")
            self.progress_panel.set_current_step(
                "Claims ready for review"
            )

            self.progress_panel.set_patient_progress(
                current=0,
                total=self.total_patients,
            )

            self.progress_panel.set_preparation_statistics(
                patient_count=self.total_patients,
                validation_issues=result[
                    "validation_issue_count"
                ],
                unmatched_addresses=result[
                    "unmatched_address_count"
                ],
            )

            self.progress_panel.set_progress(15)

            self.log_panel.add_log(
                "Claim preparation completed."
            )

            self.log_panel.add_log(
                f"Patients ready: {self.total_patients}"
            )

            self.log_panel.add_log(
                f"Estimated claim pages: "
                f"{estimated_claim_pages}"
            )

            self.log_panel.add_log(
                f"Cleaned workbook: "
                f"{result['output_file']}"
            )

            self.refresh_create_button_state()

            messagebox.showinfo(
                "Claims Ready",
                (
                    "Claim preparation and preflight validation "
                    "completed successfully.\n\n"
                    f"Patients ready: {self.total_patients}\n"
                    f"Estimated claim pages: "
                    f"{estimated_claim_pages}\n\n"
                    "Review the cleaned workbook if needed. "
                    "When ready, click Create Office Ally Claims."
                ),
            )

        except Exception as error:
            self.prepared_data = None

            self.open_cleaned_button.config(
                state="disabled"
            )

            self.create_claims_button.config(
                state="disabled"
            )

            self.progress_panel.set_current_step(
                "Claim preparation failed"
            )
            self.progress_panel.set_progress(0)

            self.log_panel.add_log(
                f"ERROR: {error}"
            )

            messagebox.showerror(
                "Preparation Error",
                str(error),
            )

        finally:
            self.set_preparing_state(False)
            self.refresh_create_button_state()

    # =====================================================
    # Stage 2 — Create Claims
    # =====================================================

    def confirm_and_create_claims(self):
        if not self.prepared_data:
            messagebox.showwarning(
                "Claims Not Prepared",
                "Prepare and validate the claims first.",
            )
            return

        if not is_edge_debug_running():
            messagebox.showwarning(
                "Office Ally Not Connected",
                (
                    "Launch Edge, log into Office Ally, "
                    "and confirm the connection first."
                ),
            )
            return

        patients = self.prepared_data["patients"]

        estimated_pages = sum(
            max(
                1,
                math.ceil(
                    len(patient.dx_codes) / 12
                ),
            )
            for patient in patients
        )

        selected_payer = self.payer_var.get()

        confirmed = messagebox.askyesno(
            "Create Office Ally Claims",
            (
                "You are about to create Office Ally claim drafts.\n\n"
                f"Patients: {len(patients)}\n"
                f"Estimated claim pages: {estimated_pages}\n"
                f"Payer: {selected_payer}\n\n"
                "Continue?"
            ),
        )

        if not confirmed:
            self.log_panel.add_log(
                "Claim creation cancelled by user."
            )
            return

        self.stop_requested = False
        self.automation_running = True

        self.completed_patients = 0
        self.failed_patients = 0
        self.total_claim_pages = 0

        self.set_automation_state(True)

        worker = threading.Thread(
            target=self.run_claim_automation,
            daemon=True,
        )
        worker.start()

    def run_claim_automation(self):
        playwright = None

        try:
            settings = load_settings()
            claim_defaults = settings[
                "claim_defaults"
            ]

            selected_payer = self.payer_var.get()

            payer_repo = PayerRepository()
            payer = payer_repo.get(
                selected_payer
            )

            patients = list(
                self.prepared_data["patients"]
            )

            batch_settings = settings.get(
                "batch_processing",
                {},
            )

            start_index = int(
                batch_settings.get(
                    "start_patient_index",
                    0,
                )
            )

            maximum_patients = int(
                batch_settings.get(
                    "maximum_patients",
                    0,
                )
            )

            patients = patients[start_index:]

            if maximum_patients > 0:
                patients = patients[
                    :maximum_patients
                ]

            self.total_patients = len(patients)

            self.queue_log(
                "Connecting to Office Ally..."
            )

            playwright, browser, page = (
                get_officeally_page()
            )

            workflow = ClaimWorkflow(
                page=page,
                payer=payer,
                claim_defaults=claim_defaults,
                pause_for_review=False,
                progress_callback=self.workflow_progress_callback,
            )

            for patient_index, patient in enumerate(
                patients,
                start=1,
            ):
                if self.stop_requested:
                    self.queue_log(
                        "Stop request accepted. "
                        "No additional patients will start."
                    )
                    break

                patient_name = (
                    f"{patient.last_name}, "
                    f"{patient.first_name}"
                )

                self.queue_ui(
                    self.progress_panel.set_current_patient,
                    patient_name,
                )

                self.queue_ui(
                    self.progress_panel.set_patient_progress,
                    patient_index - 1,
                    self.total_patients,
                )

                self.queue_log(
                    f"Starting patient "
                    f"{patient_index} of "
                    f"{self.total_patients}: "
                    f"{patient_name}"
                )

                try:
                    pages_created = (
                        workflow.process_patient(
                            patient
                        )
                    )

                    self.completed_patients += 1
                    self.total_claim_pages += (
                        pages_created
                    )

                    self.queue_log(
                        f"Completed {patient_name} | "
                        f"Claim pages: {pages_created}"
                    )

                except Exception as error:
                    self.failed_patients += 1

                    self.queue_log(
                        f"FAILED {patient_name}: "
                        f"{error}"
                    )

                    stop_on_error = batch_settings.get(
                        "stop_on_error",
                        False,
                    )

                    if stop_on_error:
                        raise

                self.queue_ui(
                    self.update_automation_statistics
                )

                self.queue_ui(
                    self.progress_panel.set_patient_progress,
                    patient_index,
                    self.total_patients,
                )

            if self.stop_requested:
                final_step = "Automation stopped"
            else:
                final_step = "Automation completed"

            self.queue_ui(
                self.progress_panel.set_current_step,
                final_step,
            )

            self.queue_ui(
                self.show_completion_summary
            )

        except Exception as error:
            self.queue_log(
                f"AUTOMATION ERROR: {error}"
            )

            self.queue_ui(
                self.progress_panel.set_current_step,
                "Automation failed",
            )

            self.queue_ui(
                messagebox.showerror,
                "Automation Error",
                str(error),
            )

        finally:
            if playwright is not None:
                try:
                    playwright.stop()
                except Exception:
                    pass

            self.automation_running = False

            self.queue_ui(
                self.set_automation_state,
                False,
            )

            self.queue_ui(
                self.refresh_create_button_state
            )

    # =====================================================
    # Workflow Progress
    # =====================================================

    def workflow_progress_callback(
        self,
        event,
    ):
        message = event.get(
            "message",
            "Processing",
        )

        self.queue_ui(
            self.progress_panel.set_current_step,
            message,
        )

        self.queue_log(
            message
        )

    def update_automation_statistics(self):
        self.progress_panel.set_statistics(
            completed=self.completed_patients,
            failed=self.failed_patients,
            claim_pages=self.total_claim_pages,
        )

    def show_completion_summary(self):
        if self.stop_requested:
            title = "Automation Stopped"
        else:
            title = "Automation Complete"

        messagebox.showinfo(
            title,
            (
                f"Patients completed: "
                f"{self.completed_patients}\n"
                f"Patients failed: "
                f"{self.failed_patients}\n"
                f"Claim pages created: "
                f"{self.total_claim_pages}"
            ),
        )

    # =====================================================
    # Stop
    # =====================================================

    def stop_processing(self):
        if not self.automation_running:
            return

        confirmed = messagebox.askyesno(
            "Stop Automation",
            (
                "Stop after the current patient finishes?\n\n"
                "The current claim will not be interrupted."
            ),
        )

        if not confirmed:
            return

        self.stop_requested = True

        self.progress_panel.set_current_step(
            "Stop requested"
        )

        self.log_panel.add_log(
            "Stop requested. The current patient "
            "will finish before stopping."
        )

        self.stop_button.config(
            state="disabled"
        )

    # =====================================================
    # Button States
    # =====================================================

    def set_preparing_state(
        self,
        preparing,
    ):
        if preparing:
            self.prepare_button.config(
                state="disabled"
            )
            self.create_claims_button.config(
                state="disabled"
            )
            self.browse_button.config(
                state="disabled"
            )
            self.open_cleaned_button.config(
                state="disabled"
            )
        else:
            self.prepare_button.config(
                state="normal"
            )
            self.browse_button.config(
                state="normal"
            )

            if self.prepared_data:
                self.open_cleaned_button.config(
                    state="normal"
                )

    def set_automation_state(
        self,
        running,
    ):
        if running:
            self.prepare_button.config(
                state="disabled"
            )
            self.create_claims_button.config(
                state="disabled"
            )
            self.browse_button.config(
                state="disabled"
            )
            self.open_cleaned_button.config(
                state="disabled"
            )
            self.stop_button.config(
                state="normal"
            )
        else:
            self.prepare_button.config(
                state="normal"
            )
            self.browse_button.config(
                state="normal"
            )
            self.stop_button.config(
                state="disabled"
            )

            if self.prepared_data:
                self.open_cleaned_button.config(
                    state="normal"
                )

    def refresh_create_button_state(self):
        ready = (
            self.prepared_data is not None
            and not self.automation_running
            and is_edge_debug_running()
            and all(
                result.get("is_valid", False)
                for result in self.validation_results
            )
        )

        self.create_claims_button.config(
            state=(
                "normal"
                if ready
                else "disabled"
            )
        )

    # =====================================================
    # Thread-Safe GUI Helpers
    # =====================================================

    def queue_ui(
        self,
        callback,
        *args,
    ):
        self.root.after(
            0,
            lambda: callback(*args),
        )

    def queue_log(
        self,
        message,
    ):
        self.queue_ui(
            self.log_panel.add_log,
            message,
        )

    # =====================================================
    # Application Start
    # =====================================================

    def run(self):
        self.root.mainloop()
        