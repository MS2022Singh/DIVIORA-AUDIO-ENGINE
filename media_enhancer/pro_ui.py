# =========================================================
# [IMPORTS]
# CORE IMPORTS
# =========================================================

import os
import sys
import threading
import time
from collections import deque

import customtkinter as ctk
import numpy as np

from matplotlib.backends.backend_tkagg import (
    FigureCanvasTkAgg
)

from matplotlib.figure import Figure

# =========================================================
# [GLOBAL_STATE]
# GLOBAL ENGINE VARIABLES
# =========================================================

heartbeat_counter = 0


# =========================================================
# [PATH_FIX]
# PROJECT ROOT PATH
# =========================================================

BASE_DIR = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        ".."
    )
)

sys.path.append(BASE_DIR)


# =========================================================
# [LIVE_ENGINE_IMPORTS]
# AUDIO ENGINE IMPORTS
# =========================================================

import live_engine

from live_engine import run

from core_engine.config.default_settings import (
    DEFAULT_SETTINGS
)


# =========================================================
# [ROUTING_IMPORTS]
# ROUTING / SESSION MANAGEMENT
# =========================================================

from core_engine.routing.preset_manager import (
    save_preset,
    load_preset
)

from core_engine.routing.session_manager import (
    save_session,
    load_session
)

from core_engine.routing.macro_manager import (
    apply_macro
)


# =========================================================
# [UI_THEME]
# APPLICATION THEME
# =========================================================

ctk.set_appearance_mode(
    "dark"
)

ctk.set_default_color_theme(
    "blue"
)


# =========================================================
# [SETTINGS]
# DEFAULT SETTINGS
# =========================================================

settings = DEFAULT_SETTINGS.copy()

settings.update({
    "frequency": 1000,
    "gain": 0.0,
    "q": 1.0,
})


# =========================================================
# [SESSION_RESTORE]
# LOAD PREVIOUS SESSION
# =========================================================

loaded_session = load_session()

if loaded_session:

    settings.update(
        loaded_session
    )

    print(
        "Previous Session Restored"
    )


# =========================================================
# [ENGINE_STATE]
# ENGINE STATUS VARIABLES
# =========================================================

running = False
engine_thread = None

FFT_SIZE = 512

fft_data = np.zeros(
    (FFT_SIZE // 2) + 1
)


# =========================================================
# FFT CALLBACK
# =========================================================

def update_fft(data):

    global fft_data

    try:

        fft_data = data

    except:
        pass


live_engine.fft_callback = (
    update_fft
)

# =========================================================
# [APP]
# MAIN APPLICATION
# =========================================================

app = ctk.CTk()

app.title(
    "DIVIORA AUDIO ENGINE PRO"
)

app.geometry(
    "1500x950"
)

# =========================================================
# [MAIN_LAYOUT]
# APPLICATION GRID LAYOUT
# =========================================================

app.grid_columnconfigure(
    1,
    weight=1
)

app.grid_rowconfigure(
    0,
    weight=1
)


# =========================================================
# [SIDEBAR]
# LEFT NAVIGATION PANEL
# =========================================================

sidebar = ctk.CTkFrame(
    app,
    width=260,
    corner_radius=0
)

sidebar.grid(
    row=0,
    column=0,
    sticky="ns"
)


# =========================================================
# [CONTENT_FRAME]
# RIGHT CONTENT AREA
# =========================================================

content_frame = ctk.CTkFrame(
    app
)

content_frame.grid(
    row=0,
    column=1,
    sticky="nsew",
    padx=10,
    pady=10
)

content_frame.grid_columnconfigure(
    0,
    weight=1
)

content_frame.grid_rowconfigure(
    0,
    weight=1
)


# =========================================================
# [SIDEBAR_TITLE]
# BRAND TITLE
# =========================================================

sidebar_title = ctk.CTkLabel(
    sidebar,
    text="DIVIORA\nAUDIO ENGINE",
    font=("Segoe UI", 24, "bold")
)

sidebar_title.pack(
    pady=(30, 20)
)


# =========================================================
# [SECTION_LIST]
# NAVIGATION ITEMS
# =========================================================

sections = [

    "Dashboard",
    "DSP Chain",
    "Filters",
    "Equalizer",
    "Spatial Audio",
    "Routing Matrix",
    "Dynamics",
    "Psychoacoustics",
    "APO Config",
    "Prompt Config",
    "Tester Lab",
    "Settings"
]


# =========================================================
# [SIDEBAR_STATE]
# ACTIVE BUTTON MANAGEMENT
# =========================================================

sidebar_buttons = {}


def set_active_button(
    active_name
):

    for name, button in (
        sidebar_buttons.items()
    ):

        if name == active_name:

            button.configure(
                fg_color=(
                    "#3B82F6",
                    "#2563EB"
                )
            )

        else:

            button.configure(
                fg_color=(
                    "#1F2937",
                    "#1F2937"
                )
            )


# =========================================================
# [PAGE_SYSTEM]
# PAGE REGISTRY
# =========================================================

pages = {}


def show_page(name):

    for page in pages.values():
        page.grid_remove()

    if name in pages:
        pages[name].grid()


# =========================================================
# [PAGE_CREATOR]
# PAGE FACTORY
# =========================================================
def create_page(name):

    # ======================================
    # PAGE ROOT
    # ======================================

    page_container = ctk.CTkFrame(
        content_frame
    )

    page_container.grid(
        row=0,
        column=0,
        sticky="nsew"
    )

    pages[name] = page_container

    # ======================================
    # PAGE GRID
    # ======================================

    page_container.grid_rowconfigure(
        0,
        weight=1
    )

    page_container.grid_columnconfigure(
        0,
        weight=1
    )

    page_container.grid_columnconfigure(
        1,
        weight=0
    )

    # ======================================
    # MAIN CONTENT
    # ======================================

    content_scroll = ctk.CTkScrollableFrame(
        page_container,
        corner_radius=0
    )

    content_scroll.grid(
        row=0,
        column=0,
        sticky="nsew",
        padx=(10, 5),
        pady=10
    )

    # ======================================
    # ANALYZER PANEL
    # ======================================

    analyzer_panel = ctk.CTkFrame(
        page_container,
        width=280
    )

    analyzer_panel.grid(
        row=0,
        column=1,
        sticky="ns",
        padx=(5, 10),
        pady=10
    )

    analyzer_panel.grid_propagate(
        False
    )

    analyzer_title = ctk.CTkLabel(
        analyzer_panel,
        text="ANALYZER",
        font=(
            "Segoe UI",
            20,
            "bold"
        )
    )

    analyzer_title.pack(
        pady=(20, 20)
    )

    analyzer_box = ctk.CTkTextbox(
        analyzer_panel
    )

    analyzer_box.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=(10,15)
    )

    analyzer_box.insert(
        "end",
        "FFT ANALYZER READY\n\n"
        "Realtime diagnostics will appear here."
    )

    # ======================================
    # STATUS BAR
    # ======================================

    status_bar = ctk.CTkFrame(
        page_container,
        height=55
    )

    status_bar.grid(
        row=1,
        column=0,
        columnspan=2,
        sticky="ew",
        padx=10,
        pady=(0, 10)
    )

    status_bar.grid_propagate(
        False
    )

    for text in [

        "ENGINE: OFFLINE",
        "LATENCY: -- ms",
        "CPU: --%",
        "CLIPPING: NO"
    ]:

        ctk.CTkLabel(
            status_bar,
            text=text
        ).pack(
            side="left",
            padx=20
        )

    page_container.content_scroll = content_scroll
    return page_container

# =========================================================
# [SIDEBAR_BUTTONS]
# CREATE NAVIGATION BUTTONS
# =========================================================

for section in sections:

    btn = ctk.CTkButton(
        sidebar,
        text=section,
        height=42,
        corner_radius=10,
        command=lambda s=section: (
            set_active_button(s),
            show_page(s)
        )
    )

    btn.pack(
        fill="x",
        padx=15,
        pady=4
    )

    sidebar_buttons[
        section
    ] = btn

# =========================================================
# [PAGES]
# CREATE APPLICATION PAGES
# =========================================================

dashboard_page = create_page("Dashboard")
dashboard_scroll = dashboard_page.content_scroll

dsp_page = create_page("DSP Chain")
dsp_scroll = dsp_page.content_scroll

filters_page = create_page("Filters")
filters_scroll = filters_page.content_scroll

eq_page = create_page("Equalizer")
eq_scroll = eq_page.content_scroll

spatial_page = create_page("Spatial Audio")
spatial_scroll = spatial_page.content_scroll

routing_page = create_page("Routing Matrix")
routing_scroll = routing_page.content_scroll

dynamics_page = create_page("Dynamics")
dynamics_scroll = dynamics_page.content_scroll

psycho_page = create_page("Psychoacoustics")
psycho_scroll = psycho_page.content_scroll

apo_page = create_page("APO Config")
apo_scroll = apo_page.content_scroll

prompt_page = create_page("Prompt Config")
prompt_scroll = prompt_page.content_scroll

tester_page = create_page("Tester Lab")
tester_scroll = tester_page.content_scroll

settings_page = create_page("Settings")
settings_scroll = settings_page.content_scroll

# =========================================================
# [DEFAULT_PAGE]
# INITIAL PAGE LOAD
# =========================================================

show_page(
    "DSP Chain"
)

set_active_button(
    "DSP Chain"
)


# =========================================================
# [SECTION_REFERENCES]
# UI SCROLL REFERENCES
# =========================================================

section_positions = {}


def scroll_to_section(
    section_name
):
    pass


# =========================================================
# [GRID_REFRESH]
# ROOT GRID SAFETY
# =========================================================

app.grid_rowconfigure(
    0,
    weight=1
)

app.grid_columnconfigure(
    1,
    weight=1
)

content_frame.grid_rowconfigure(
    1,
    weight=1
)

content_frame.grid_columnconfigure(
    0,
    weight=1
)

# =========================================================
# [APO_PAGE]
# APO CONFIG PAGE
# =========================================================

apo_wrapper = ctk.CTkFrame(
    apo_page
)

apo_wrapper.grid(
    row=1,
    column=0,
    sticky="nsew",
    padx=20,
    pady=20
)

ctk.CTkLabel(
    apo_wrapper,
    text="APO CONFIG",
    font=("Segoe UI", 30, "bold")
).pack(pady=(20,10))

ctk.CTkLabel(
    apo_wrapper,
    text="Equalizer APO configuration tools will appear here.",
    font=("Segoe UI", 16)
).pack()


# =========================================================
# [PROMPT_PAGE]
# PROMPT CONFIG PAGE
# =========================================================

prompt_wrapper = ctk.CTkFrame(
    prompt_page
)

prompt_wrapper.grid(
    row=1,
    column=0,
    sticky="nsew",
    padx=20,
    pady=20
)

ctk.CTkLabel(
    prompt_wrapper,
    text="PROMPT CONFIG",
    font=("Segoe UI", 30, "bold")
).pack(pady=(20,10))

ctk.CTkLabel(
    prompt_wrapper,
    text="AI / tuning prompt settings will appear here.",
    font=("Segoe UI", 16)
).pack()


# =========================================================
# [TESTER_LAB]
# TESTER LAB PAGE
# =========================================================

ctk.CTkLabel(
    tester_page,
    text="TESTER LAB",
    font=("Arial", 28, "bold")
).grid(
    row=1,
    column=0,
    pady=(20, 10)
)

ctk.CTkLabel(
    tester_page,
    text=(
        "Advanced unrestricted "
        "tester controls."
    ),
    font=("Arial", 16)
).grid(
    row=2,
    column=0,
    pady=(0, 10)
)


# =========================================================
# [TESTER_CONSOLE]
# LIVE TESTER LOG PANEL
# =========================================================

tester_console = (
    ctk.CTkTextbox(
        tester_page,
        width=1200,
        height=500
    )
)

tester_console.grid(
    row=3,
    column=0,
    sticky="nsew",
    padx=20,
    pady=10
)

tester_console.insert(
    "end",
    "DIVIORA TESTER LOG\n\n"
    "Realtime DSP processing "
    "logs will appear here.\n"
)


# =========================================================
# [DSP_MONITOR]
# LIVE DSP MONITOR
# =========================================================

dsp_monitor = ctk.CTkTextbox(
    tester_page,
    height=120
)

dsp_monitor.grid(
    row=4,
    column=0,
    sticky="ew",
    padx=20,
    pady=(0, 10)
)

dsp_monitor.insert(
    "end",
    "LIVE DSP MONITOR\n"
)


# =========================================================
# [TESTER_STATUS_LABEL]
# LIVE ENGINE STATUS
# =========================================================

tester_status_label = (
    ctk.CTkLabel(
        tester_page,
        text=(
            "Realtime Status: "
            "Waiting..."
        ),
        font=(
            "Segoe UI",
            15,
            "bold"
        )
    )
)

tester_status_label.grid(
    row=5,
    column=0,
    pady=(0, 10)
)


# =========================================================
# [SIGNAL_HISTORY]
# SIGNAL GRAPH DATA
# =========================================================

signal_history = deque(
    maxlen=60
)

# =========================================================
# [TESTER_LOGGER]
# TESTER EVENT LOGGER
# =========================================================

def log_tester(
    message
):

    try:

        timestamp = time.strftime(
            "%H:%M:%S"
        )

        tester_console.insert(
            "end",
            f"[{timestamp}] "
            f"{message}\n"
        )

        tester_console.see(
            "end"
        )

    except:
        pass


# =========================================================
# [TESTER_SNAPSHOT]
# SAVE TESTER SNAPSHOT
# =========================================================

def save_tester_snapshot():

    try:

        stats = (
            live_engine
            .performance_stats
        )

        report = f"""
==============================
DIVIORA TESTER SNAPSHOT
==============================

TIME:
{time.strftime("%Y-%m-%d %H:%M:%S")}

CPU:
{stats.get("cpu",0):.2f} %

LATENCY:
{stats.get("latency",0):.2f} ms

SIGNAL:
{stats.get(
    "signal_level",
    0
):.4f}

CLIPPING:
{live_engine.audio_levels.get(
    "clipping",
    False
)}

PEAK:
{live_engine.audio_levels.get(
    "peak",
    0
):.3f}

ENGINE:
{
"ONLINE"
if running
else
"OFFLINE"
}

==============================
"""

        filename = (
            "tester_snapshot_"
            f"{int(time.time())}"
            ".txt"
        )

        with open(
            filename,
            "w",
            encoding="utf-8"
        ) as f:

            f.write(
                report
            )

        log_tester(
            "Snapshot Saved: "
            f"{filename}"
        )

    except Exception as e:

        log_tester(
            "SNAPSHOT ERROR: "
            f"{str(e)}"
        )


# =========================================================
# [TESTER_SNAPSHOT]
# SNAPSHOT BUTTON
# =========================================================

snapshot_btn = ctk.CTkButton(
    tester_page,
    text="📸 Save Tester Snapshot",
    command=save_tester_snapshot
)

snapshot_btn.grid(
    row=6,
    column=0,
    pady=(0, 15)
)

# =========================================================
# [DSP_TOP_BAR]
# DSP TOP CONTROL BAR
# =========================================================

dsp_top_bar = ctk.CTkFrame(
    dsp_scroll,
    height=72,
    corner_radius=12
)

dsp_top_bar.grid(
    row=1,
    column=0,
    sticky="ew",
    padx=20,
    pady=(12, 8)
)

dsp_top_bar.pack_propagate(
    False
)


# =========================================================
# [ENGINE_STATUS_LABEL]
# ENGINE STATUS
# =========================================================

status_label = ctk.CTkLabel(
    dsp_top_bar,
    text="🔴 ENGINE OFFLINE",
    font=(
        "Segoe UI",
        18,
        "bold"
    )
)

status_label.pack(
    side="left",
    padx=(18, 20)
)


# =========================================================
# [ENGINE_START_BUTTON]
# START ENGINE BUTTON
# =========================================================

start_btn = ctk.CTkButton(
    dsp_top_bar,
    text="▶ Start Engine",
    width=150
)

start_btn.pack(
    side="left",
    padx=6
)


# =========================================================
# [ENGINE_STOP_BUTTON]
# STOP ENGINE BUTTON
# =========================================================

stop_btn = ctk.CTkButton(
    dsp_top_bar,
    text="⏹ Stop Engine",
    width=150
)

stop_btn.pack(
    side="left",
    padx=(0, 15)
)


# =========================================================
# [DSP_TOP_SPACER]
# FLEXIBLE SPACER
# =========================================================

spacer = ctk.CTkFrame(
    dsp_top_bar,
    fg_color="transparent"
)

spacer.pack(
    side="left",
    fill="x",
    expand=True
)


# =========================================================
# [EXPORT_AUDIO_BUTTON]
# EXPORT AUDIO
# =========================================================

export_btn = ctk.CTkButton(
    dsp_top_bar,
    text="⬇ Export Audio",
    width=150
)

export_btn.pack(
    side="right",
    padx=(10, 0),
    pady=5
)


# =========================================================
# [SAVE_CONFIG_BUTTON]
# SAVE SESSION CONFIG
# =========================================================

save_session_btn = ctk.CTkButton(
    dsp_top_bar,
    text="💾 Save Config",
    width=150
)

save_session_btn.pack(
    side="right",
    padx=6
)


# =========================================================
# [LOAD_CONFIG_BUTTON]
# LOAD SESSION CONFIG
# =========================================================

load_session_btn = ctk.CTkButton(
    dsp_top_bar,
    text="📂 Load Config",
    width=150
)

load_session_btn.pack(
    side="right",
    padx=6
)

# =========================================================
# [DSP_SECTION_CLASS]
# REUSABLE DSP CARD SECTION
# =========================================================

class DSPSection(
    ctk.CTkFrame
):

    def __init__(
        self,
        parent,
        title,
        removable=False
    ):

        super().__init__(
            parent,
            corner_radius=14
        )

        self.title = title
        self.is_expanded = True

        # ======================================
        # [DSP_SECTION_HEADER]
        # HEADER BAR
        # ======================================

        self.header = (
            ctk.CTkFrame(
                self,
                height=62
            )
        )

        self.header.pack_propagate(
            False
        )

        self.header.pack(
            fill="x",
            padx=8,
            pady=(8, 4)
        )

        # ======================================
        # [DSP_SECTION_TITLE]
        # TITLE LABEL
        # ======================================

        self.title_label = (
            ctk.CTkLabel(
                self.header,
                text=title,
                font=(
                    "Segoe UI",
                    18,
                    "bold"
                )
            )
        )

        self.title_label.pack(
            side="left",
            padx=18
        )

        # ======================================
        # [DSP_EXPAND_BUTTON]
        # COLLAPSE / EXPAND
        # ======================================

        self.expand_btn = (
            ctk.CTkButton(
                self.header,
                text="−",
                width=46,
                height=36,
                command=(
                    self.toggle_body
                )
            )
        )

        self.expand_btn.pack(
            side="right",
            padx=8
        )

        # ======================================
        # [DSP_REMOVE_BUTTON]
        # REMOVE SECTION
        # ======================================

        self.remove_btn = None

        if removable:

            self.remove_btn = (
                ctk.CTkButton(
                    self.header,
                    text="✕",
                    width=46,
                    height=36,
                    fg_color="#B91C1C",
                    hover_color="#991B1B",
                    command=lambda:
                    remove_dsp_block(self)
                )
            )

            self.remove_btn.pack(
                side="right",
                padx=6
            )

        # ======================================
        # [DSP_SECTION_BODY]
        # MAIN CONTENT AREA
        # ======================================

        self.body = (
            ctk.CTkFrame(
                self
            )
        )

        self.body.pack(
            
            fill="x",
            padx=10,
            pady=(0, 10)
        )  

    # =====================================================
    # [DSP_TOGGLE_BODY]
    # COLLAPSE / EXPAND
    # =====================================================

    def toggle_body(
        self
    ):

        if self.is_expanded:

            self.body.pack_forget()

            self.expand_btn.configure(
                text="+"
            )

        else:

            self.body.pack(
                fill="both",
                expand=True,
                padx=10,
                pady=(0, 10)
            )

            self.expand_btn.configure(
                text="−"
            )

        self.is_expanded = (
            not self.is_expanded
        )

# =====================================================
# [DSP_DESTROY_BLOCK]
# SAFE REMOVE DSP CARD
# =====================================================

def remove_dsp_block(widget):

         global dsp_blocks

         try:

                   dsp_blocks[:] = [

                             block for block in dsp_blocks

                             if block.get(
                                      "widget"
                              ) != widget
                   ]

                   widget.destroy()

                   log_tester(
                             f"{widget.title} removed"
                    )

         except Exception as e:

                   log_tester(
                             f"Remove Error: {e}"
                    )

# =========================================================
# [DSP_CONTAINER]
# MAIN DSP AREA
# =========================================================

dsp_container = ctk.CTkFrame(
    dsp_scroll,
    corner_radius=12
)

dsp_container.grid(
    row=2,
    column=0,
    sticky="nsew",
    padx=20,
    pady=(10, 20)
)

dsp_page.grid_rowconfigure(
    2,
    weight=1
)

dsp_page.grid_columnconfigure(
    0,
    weight=1
)
# =========================================================
# [DSP_REGISTRY]
# LIVE DSP BLOCK STORAGE
# =========================================================

dsp_blocks = []

block_counter = 1


# =========================================================
# [DSP_HEADER]
# DSP TITLE AREA
# =========================================================

dsp_header = ctk.CTkFrame(
    dsp_container
)

dsp_header.grid(
    row=0,
    column=0,
    sticky="ew",
    pady=(0, 8)
)

ctk.CTkLabel(
    dsp_header,
    text="DSP CHAIN",
    font=(
        "Segoe UI",
        24,
        "bold"
    )
).pack(
    side="left",
    padx=12
)


# =========================================================
# [ADD_DSP_BUTTON]
# CREATE NEW DSP BLOCK
# =========================================================

add_dsp_btn = ctk.CTkButton(
    dsp_header,
    text="+ Add DSP Block",
    width=180
)

add_dsp_btn.pack(
    side="right",
    padx=10
)

# =========================================================
# [DSP_BLOCK_AREA]
# DYNAMIC DSP HOLDER
# =========================================================

dsp_block_area = ctk.CTkFrame(
    dsp_container
)

dsp_block_area.grid(
    row=1,
    column=0,
    sticky="nsew",
    padx=4,
    pady=(0, 20)
)

# =========================================================
# [DSP_BLOCK_COUNTER]
# TITLE GENERATOR
# =========================================================

def get_next_block_name():

    global block_counter

    name = (
        f"DSP BLOCK "
        f"{block_counter}"
    )

    block_counter += 1

    return name 

# =========================================================
# [DSP_DYNAMIC_BLOCKS]
# CREATE DSP BLOCK
# =========================================================

def create_dsp_block(
    title=None
):

    global dsp_blocks

    # ======================================
    # [DSP_BLOCK_TITLE]
    # AUTO NAME
    # ======================================

    if title is None:

        title = (
            get_next_block_name()
        )

    # ======================================
    # [DSP_CARD]
    # MAIN DSP CARD
    # ======================================

    block = DSPSection(
        dsp_block_area,
        title,
        removable=True
    )

    block.pack(
        fill="x",
        padx=8,
        pady=8,
    )

    body = block.body

    # ======================================
    # [DSP_SETTINGS]
    # DSP CONFIG
    # ======================================

    block_settings = {

        "type": "Peak",
        "channels": "L,R",
        "frequency": 1000.0,
        "gain": 0.0,
        "q": 1.0,
        "enabled": 1
    }

    # ======================================
    # [DSP_FILTER_TYPE]
    # FILTER DROPDOWN
    # ======================================

    top_controls = ctk.CTkFrame(
                     body
            )
    top_controls.pack(
                     fill="x",
                     padx=12,
                     pady=(8,10)
            )

    filter_frame = ctk.CTkFrame(
                     top_controls,
                     fg_color="transparent"
           )
    filter_frame.pack(
                        side="left",
                        fill="x",
                        expand=True,
                        padx=(0,6)
           )

    ctk.CTkLabel(
                    filter_frame,
                    text="Filter"
            ).pack(anchor="w")

    filter_type_var = ctk.StringVar(
                     value="Peak"
           )

    filter_dropdown = ctk.CTkOptionMenu(
                     filter_frame,
                     variable=filter_type_var,
                     width=180,
                     values=[
                                "Peak",
                               "Low Pass",
                               "High Pass",
                               "Low Shelf",
                               "High Shelf",
                               "Band Pass",
                              "Notch"
                     ]
           )

    filter_dropdown.pack(fill="x")

    channel_frame = ctk.CTkFrame(
                      top_controls,
                     fg_color="transparent"
            )

    channel_frame.pack(
                     side="left",
                     fill="x",
                    expand=True,
                    padx=(6,0)
           )

    ctk.CTkLabel(
                    channel_frame,
                    text="Channel"
           ).pack(anchor="w")

    channel_var = ctk.StringVar(
                     value="L,R"
            )

    channel_dropdown = ctk.CTkOptionMenu(
                     channel_frame,
                     variable=channel_var,
                     width=140,
                     values=[
                                "L",
                                "R",
                                "L,R",
                                "MID",
                                "SIDE"
                     ]
           )

    channel_dropdown.pack(fill="x")

    # ======================================
    # [DSP_FREQUENCY_CONTROL]
    # FREQUENCY
    # ======================================

    freq_frame = ctk.CTkFrame(
        body
    )

    freq_frame.pack(
        fill="x",
        padx=12,
        pady=(12, 6)
    )

    ctk.CTkLabel(
        freq_frame,
        text="Frequency (Hz)"
    ).pack(
        anchor="w"
    )

    freq_control = ctk.CTkFrame(
        freq_frame
    )

    freq_control.pack(
        fill="x"
    )

    frequency_slider = (
        ctk.CTkSlider(
            freq_control,
            from_=20,
            to=20000
        )
    )

    frequency_slider.set(
        1000
    )

    frequency_slider.pack(
        side="left",
        fill="x",
        expand=True,
        padx=(0, 10)
    )

    frequency_entry = (
        ctk.CTkEntry(
            freq_control,
            width=90
        )
    )

    frequency_entry.insert(
        0,
        "1000"
    )

    frequency_entry.pack(
        side="right"
    )

    # ======================================
    # [DSP_GAIN_CONTROL]
    # GAIN
    # ======================================

    gain_frame = ctk.CTkFrame(
        body
    )

    gain_frame.pack(
        fill="x",
        padx=12,
        pady=6
    )

    ctk.CTkLabel(
        gain_frame,
        text="Gain (dB)"
    ).pack(
        anchor="w"
    )

    gain_control = (
        ctk.CTkFrame(
            gain_frame
        )
    )

    gain_control.pack(
        fill="x"
    )

    gain_slider = (
        ctk.CTkSlider(
            gain_control,
            from_=-24,
            to=24
        )
    )

    gain_slider.set(
        0
    )

    gain_slider.pack(
        side="left",
        fill="x",
        expand=True,
        padx=(0, 10)
    )

    gain_entry = (
        ctk.CTkEntry(
            gain_control,
            width=90
        )
    )

    gain_entry.insert(
        0,
        "0"
    )

    gain_entry.pack(
        side="right"
    )

    # ======================================
    # [DSP_Q_CONTROL]
    # Q FACTOR
    # ======================================

    q_frame = ctk.CTkFrame(
        body
    )

    q_frame.pack(
        fill="x",
        padx=12,
        pady=6
    )

    ctk.CTkLabel(
        q_frame,
        text="Q Factor"
    ).pack(
        anchor="w"
    )

    q_control = ctk.CTkFrame(
        q_frame
    )

    q_control.pack(
        fill="x"
    )

    q_slider = (
        ctk.CTkSlider(
            q_control,
            from_=0.1,
            to=10.0
        )
    )

    q_slider.set(
        1.0
    )

    q_slider.pack(
        side="left",
        fill="x",
        expand=True,
        padx=(0, 10)
    )

    q_entry = (
        ctk.CTkEntry(
            q_control,
            width=90
        )
    )

    q_entry.insert(
        0,
        "1.0"
    )

    q_entry.pack(
        side="right"
    )

    # ======================================
    # [DSP_ENABLE_SWITCH]
    # ENABLE / DISABLE
    # ======================================

    enabled_var = (
        ctk.IntVar(
            value=1
        )
    )

    enabled_switch = (
        ctk.CTkSwitch(
            body,
            text="Enabled",
            variable=enabled_var
        )
    )

    enabled_switch.pack(
        anchor="w",
        padx=12,
        pady=10
    )

    # ======================================
    # [DSP_SETTINGS_UPDATE]
    # LIVE SETTINGS UPDATE
    # ======================================

    def update_block_settings(
        event=None
    ):

        try:

            block_settings[
                "type"
            ] = (
                filter_type_var.get()
            )

            block_settings[
                "channels"
            ] = (
                channel_var.get()
            )

            block_settings[
                "frequency"
            ] = float(
                frequency_entry.get()
            )

            block_settings[
                "gain"
            ] = float(
                gain_entry.get()
            )

            block_settings[
                "q"
            ] = float(
                q_entry.get()
            )

            block_settings[
                "enabled"
            ] = int(
                enabled_var.get()
            )

        except Exception as e:

            log_tester(
                f"DSP Sync Error: "
                f"{e}"
            )

        sync_dsp_to_engine()

    # ======================================
    # [DSP_ENTRY_SYNC]
    # ENTRY → SLIDER SYNC
    # ======================================

    def sync_frequency_entry(
        event=None
    ):

        try:

            value = float(
                frequency_entry.get()
            )

            frequency_slider.set(
                value
            )

            update_block_settings()

        except:
            pass


    def sync_gain_entry(
        event=None
    ):

        try:

            value = float(
                gain_entry.get()
            )

            gain_slider.set(
                value
            )

            update_block_settings()

        except:
            pass


    def sync_q_entry(
        event=None
    ):

        try:

            value = float(
                q_entry.get()
            )

            q_slider.set(
                value
            )

            update_block_settings()

        except:
            pass


    # ======================================
    # [DSP_SLIDER_SYNC]
    # SLIDER → ENTRY SYNC
    # ======================================

    frequency_slider.configure(

        command=lambda x: (

            frequency_entry.delete(
                0,
                "end"
            ),

            frequency_entry.insert(
                0,
                f"{float(x):.2f}"
            ),

            update_block_settings()
        )
    )

    gain_slider.configure(

        command=lambda x: (

            gain_entry.delete(
                0,
                "end"
            ),

            gain_entry.insert(
                0,
                f"{float(x):.2f}"
            ),

            update_block_settings()
        )
    )

    q_slider.configure(

        command=lambda x: (

            q_entry.delete(
                0,
                "end"
            ),

            q_entry.insert(
                0,
                f"{float(x):.2f}"
            ),

            update_block_settings()
        )
    )


    # ======================================
    # [DSP_LIVE_BINDINGS]
    # LIVE CALLBACKS
    # ======================================

    filter_dropdown.configure(
        command=lambda x:
        update_block_settings()
    )

    channel_dropdown.configure(
        command=lambda x:
        update_block_settings()
    )

    enabled_switch.configure(
        command=update_block_settings
    )

    frequency_entry.bind(
        "<KeyRelease>",
        sync_frequency_entry
    )

    gain_entry.bind(
        "<KeyRelease>",
        sync_gain_entry
    )

    q_entry.bind(
        "<KeyRelease>",
        sync_q_entry
    )


    # ======================================
    # [DSP_REGISTRY_SAVE]
    # SAVE DSP BLOCK
    # ======================================

    block_data = {

        "widget": block,

        "settings":
        block_settings,

        "enabled":
        enabled_var,

        "frequency":
        frequency_entry,

        "gain":
        gain_entry,

        "q":
        q_entry
    }

    dsp_blocks.append(
        block_data
    )

    update_block_settings()

    log_tester(
        f"{title} created"
    )

    app.update_idletasks()

    return block


# =========================================================
# [LIVE_DSP_SYNC]
# REALTIME DSP → ENGINE UPDATE
# =========================================================

def sync_dsp_to_engine():

    try:

        live_engine.settings[
            "dsp_blocks"
        ] = []

        for block in dsp_blocks:

            try:

                block[
                    "settings"
                ][
                    "frequency"
                ] = float(
                    block[
                        "frequency"
                    ].get()
                )

                block[
                    "settings"
                ][
                    "gain"
                ] = float(
                    block[
                        "gain"
                    ].get()
                )

                block[
                    "settings"
                ][
                    "q"
                ] = float(
                    block[
                        "q"
                    ].get()
                )

                block[
                    "settings"
                ][
                    "enabled"
                ] = int(
                    block[
                        "enabled"
                    ].get()
                )

                live_engine.settings[
                    "dsp_blocks"
                ].append(
                    block[
                        "settings"
                    ]
                )

            except Exception as e:

                log_tester(
                    f"DSP Sync Error: {e}"
                )

    except Exception as e:

        log_tester(
            f"Live Sync Error: {e}"
        )

# =========================================================
# [DEFAULT_DSP_BLOCK]
# CREATE BASIC DSP
# =========================================================

create_dsp_block(
    "BASIC DSP"
)


# =========================================================
# [ADD_DSP_BUTTON_BIND]
# ADD DSP BUTTON ACTION
# =========================================================

add_dsp_btn.configure(
    command=create_dsp_block
)

# =========================================================
# [ENGINE_CONTROL]
# ENGINE MANAGEMENTa
# =========================================================

def start_engine():

    global running
    global engine_thread

    # ======================================
    # [ENGINE_ALREADY_RUNNING]
    # SAFETY CHECK
    # ======================================

    if running:

        log_tester(
            "Engine already running"
        )

        return

    # ======================================
    # [DSP_SYNC]
    # UI → ENGINE SETTINGS
    # ======================================

    try:

        live_engine.settings[
            "dsp_blocks"
        ] = []

        for block in dsp_blocks:

            try:

                block[
                    "settings"
                ][
                    "frequency"
                ] = float(
                    block[
                        "frequency"
                    ].get()
                )

                block[
                    "settings"
                ][
                    "gain"
                ] = float(
                    block[
                        "gain"
                    ].get()
                )

                block[
                    "settings"
                ][
                    "q"
                ] = float(
                    block[
                        "q"
                    ].get()
                )

                block[
                    "settings"
                ][
                    "enabled"
                ] = int(
                    block[
                        "enabled"
                    ].get()
                )

                live_engine.settings[
                    "dsp_blocks"
                ].append(

                    block[
                        "settings"
                    ]
                )

            except Exception as e:

                log_tester(
                    f"DSP Sync "
                    f"Error: {e}"
                )

        # ==================================
        # [DSP_DEBUG]
        # DEBUG PRINT
        # ==================================

        print(
            "\n===== "
            "DSP DEBUG ====="
        )

        for i, block in enumerate(

            live_engine.settings[
                "dsp_blocks"
            ],

            1
        ):

            print(
                f"BLOCK {i}: "
                f"{block}"
            )

    except Exception as e:

        log_tester(
            f"DSP Transfer "
            f"Error: {e}"
        )

    # ======================================
    # [ENGINE_START_REQUEST]
    # START REQUEST
    # ======================================

    log_tester(
        "Engine start requested"
    )

    live_engine.stop_flag = False
    running = True

    status_label.configure(
        text="🟡 STARTING..."
    )

    tester_status_label.configure(
        text=(
            "Realtime Status: "
            "Starting..."
        )
    )

    # ======================================
    # [ENGINE_THREAD]
    # START AUDIO THREAD
    # ======================================

    def run_engine():

        global running

        try:

            log_tester(
                "Audio engine thread started"
            )

            run(live_engine.settings)

        except Exception as e:

            log_tester(
                f"ENGINE ERROR: "
                f"{e}"
            )

        finally:

            running = False

            status_label.configure(
                text=(
                    "🔴 ENGINE "
                    "OFFLINE"
                )
            )

            tester_status_label.configure(
                text=(
                    "Realtime Status: "
                    "Stopped"
                )
            )

            log_tester(
                "Engine stopped"
            )

    engine_thread = (
        threading.Thread(
            target=run_engine,
            daemon=True
        )
    )

    engine_thread.start()

    # ======================================
    # [ENGINE_STARTED]
    # STATUS UPDATE
    # ======================================

    status_label.configure(
        text=(
            "🟢 ENGINE "
            "ONLINE"
        )
    )

    tester_status_label.configure(
        text=(
            "Realtime Status: "
            "Running"
        )
    )

    log_tester(
        "Engine online"
    )


# =========================================================
# [STOP_ENGINE]
# STOP ENGINE
# =========================================================

def stop_engine():

    global running

    if not running:

        log_tester(
            "Engine already stopped"
        )

        return

    try:

        running = False

        live_engine.running = False
        live_engine.stop()

        status_label.configure(
            text=(
                "🔴 ENGINE "
                "OFFLINE"
            )
        )

        tester_status_label.configure(
            text=(
                "Realtime Status: "
                "Stopped"
            )
        )

        log_tester(
            "Engine stop requested"
        )

    except Exception as e:

        log_tester(
            f"STOP ERROR: "
            f"{e}"
        )


# =========================================================
# [BUTTON_BINDINGS]
# BUTTON ACTIONS
# =========================================================

start_btn.configure(
    command=start_engine
)

stop_btn.configure(
    command=stop_engine
)


# =========================================================
# [SESSION_BUTTONS]
# SAVE / LOAD CONFIG
# =========================================================

def save_current_session():

    try:

        settings["dsp_blocks"] = [
            block["settings"]
            for block in dsp_blocks
        ]
        save_session(
            settings
        )

        log_tester(
            "Session saved"
        )

    except Exception as e:

        log_tester(
            f"SAVE ERROR: "
            f"{e}"
        )

# =========================================================
# LOAD CURRENT SESSION
# =========================================================

def load_current_session():

    global settings
    global dsp_blocks

    try:

        loaded = load_session()

        if not loaded:
            return

        settings.update(
            loaded
        )

        # ==========================
        # REMOVE OLD BLOCKS
        # ==========================

        for block in dsp_blocks[:]:

            try:

                block[
                    "widget"
                ].destroy()

            except:
                pass

        dsp_blocks.clear()

        # ==========================
        # REBUILD DSP BLOCKS
        # ==========================

        saved_blocks = loaded.get(
            "dsp_blocks",
            []
        )

        if not saved_blocks:

            create_dsp_block(
                "BASIC DSP"
            )

        else:

            for i, dsp in enumerate(
                saved_blocks
            ):

                title = (
                    "BASIC DSP"
                    if i == 0
                    else None
                )

                create_dsp_block(
                    title
                )

        log_tester(
            "Session loaded"
        )

    except Exception as e:

        log_tester(
            f"LOAD ERROR: "
            f"{e}"
        )

# =========================================================
# [DASHBOARD_PAGE]
# MAIN DASHBOARD
# =========================================================

dashboard_title = (
    ctk.CTkLabel(
        dashboard_scroll,
        text="DASHBOARD",
        font=(
            "Segoe UI",
            30,
            "bold"
        )
    )
)

dashboard_title.pack(
    pady=(20, 12)
)


# =========================================================
# [DASHBOARD_OVERVIEW]
# OVERVIEW STATUS CARDS
# =========================================================

overview_frame = (
    ctk.CTkFrame(
        dashboard_page
    )
)

overview_frame.pack(
    fill="x",
    padx=20,
    pady=10
)

overview_cards = {}


def create_dashboard_card(
    parent,
    title,
    value
):

    card = ctk.CTkFrame(
        parent,
        width=240,
        height=130,
        corner_radius=14
    )

    card.pack(
        side="left",
        padx=10,
        pady=10,
        fill="both",
        expand=True
    )

    card.pack_propagate(
        False
    )

    ctk.CTkLabel(
        card,
        text=title,
        font=(
            "Segoe UI",
            16,
            "bold"
        )
    ).pack(
        pady=(18, 6)
    )

    value_label = (
        ctk.CTkLabel(
            card,
            text=value,
            font=(
                "Segoe UI",
                22
            )
        )
    )

    value_label.pack()

    return value_label


# =========================================================
# [DASHBOARD_CARDS]
# LIVE STATUS PANELS
# =========================================================

overview_cards[
    "engine"
] = create_dashboard_card(
    overview_frame,
    "ENGINE",
    "OFFLINE"
)

overview_cards[
    "latency"
] = create_dashboard_card(
    overview_frame,
    "LATENCY",
    "-- ms"
)

overview_cards[
    "cpu"
] = create_dashboard_card(
    overview_frame,
    "CPU USAGE",
    "-- %"
)

overview_cards[
    "signal"
] = create_dashboard_card(
    overview_frame,
    "SIGNAL",
    "NO AUDIO"
)

# =========================================================
# [LIVE_METERS]
# LIVE AUDIO METERS
# =========================================================

meter_frame = ctk.CTkFrame(
    dashboard_page
)

meter_frame.pack(
    fill="x",
    padx=20,
    pady=(10, 12)
)

ctk.CTkLabel(
    meter_frame,
    text="LIVE AUDIO LEVELS",
    font=(
        "Segoe UI",
        20,
        "bold"
    )
).pack(
    pady=(15, 12)
)

left_meter = ctk.CTkProgressBar(
    meter_frame,
    height=18
)

left_meter.pack(
    fill="x",
    padx=20,
    pady=8
)

left_meter.set(0)

right_meter = (
    ctk.CTkProgressBar(
        meter_frame,
        height=18
    )
)

right_meter.pack(
    fill="x",
    padx=20,
    pady=(0, 15)
)

right_meter.set(0)


# =========================================================
# [FFT_PANEL]
# FFT VISUALIZER
# =========================================================

fft_frame = ctk.CTkFrame(
    dashboard_page
)

fft_frame.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=10
)

ctk.CTkLabel(
    fft_frame,
    text="REALTIME FFT",
    font=(
        "Segoe UI",
        20,
        "bold"
    )
).pack(
    pady=(15, 10)
)

fft_figure = Figure(
    figsize=(8, 3),
    dpi=100
)

fft_axis = (
    fft_figure.add_subplot(
        111
    )
)

fft_axis.set_title(
    "Frequency Spectrum"
)

fft_axis.set_xlabel(
    "Frequency"
)

fft_axis.set_ylabel(
    "Amplitude"
)

fft_canvas = (
    FigureCanvasTkAgg(
        fft_figure,
        master=fft_frame
    )
)

fft_canvas.draw()

fft_canvas.get_tk_widget().pack(
    fill="both",
    expand=True,
    padx=10,
    pady=(0, 15)
)


# =========================================================
# [PERFORMANCE_PANEL]
# ENGINE PERFORMANCE
# =========================================================

performance_frame = (
    ctk.CTkFrame(
        dashboard_page
    )
)

performance_frame.pack(
    fill="x",
    padx=20,
    pady=(5, 20)
)

ctk.CTkLabel(
    performance_frame,
    text="PERFORMANCE",
    font=(
        "Segoe UI",
        20,
        "bold"
    )
).pack(
    pady=(15, 10)
)

performance_text = (
    ctk.CTkTextbox(
        performance_frame,
        height=120
    )
)

performance_text.pack(
    fill="x",
    padx=15,
    pady=(0, 15)
)

performance_text.insert(
    "end",
    "CPU Usage: -- %\n"
    "Latency: -- ms\n"
    "Signal: --\n"
    "Clipping: NO\n"
)


# =========================================================
# [SYSTEM_STATUS]
# ENGINE STATUS PANEL
# =========================================================

system_status_frame = (
    ctk.CTkFrame(
        dashboard_page
    )
)

system_status_frame.pack(
    fill="x",
    padx=20,
    pady=(0, 20)
)

system_status_label = (
    ctk.CTkLabel(
        system_status_frame,
        text=(
            "SYSTEM STATUS: "
            "READY"
        ),
        font=(
            "Segoe UI",
            16,
            "bold"
        )
    )
)

system_status_label.pack(
    pady=12
)

# =========================================================
# REFRESH FFT
# =========================================================

def refresh_fft():

    try:

        fft_axis.clear()

        fft_axis.plot(
            fft_data
        )

        fft_axis.set_title(
            "Frequency Spectrum"
        )

        fft_axis.set_xlabel(
            "Frequency"
        )

        fft_axis.set_ylabel(
            "Amplitude"
        )

        fft_canvas.draw_idle()

    except:
        pass

    app.after(
        40,
        refresh_fft
    )

# =========================================================
# [DASHBOARD_REFRESH]
# LIVE DASHBOARD UPDATE
# =========================================================

def refresh_dashboard():

    try:

        stats = (
            live_engine
            .performance_stats
        )

        overview_cards[
            "engine"
        ].configure(
            text=(
                "ONLINE"
                if running
                else "OFFLINE"
            )
        )

        overview_cards["latency"].configure(
            text=f"{stats.get('latency', 0):.1f} ms"
        )

        overview_cards["cpu"].configure(
            text=f"{stats.get('cpu', 0):.1f}%"
        )

        signal_level = (
            stats.get(
                "signal_level",
                0
            )
        )

        overview_cards[
            "signal"
        ].configure(
            text=(
                "ACTIVE"
                if signal_level > 0
                else "NO AUDIO"
            )
        )

        left_meter.set(
            min(
                signal_level,
                1.0
            )
        )

        right_meter.set(
            min(
                signal_level,
                1.0
            )
        )

        performance_text.delete(
            "1.0",
            "end"
        )

        performance_text.insert(
            "end",
            f"CPU Usage: "
            f"{stats.get('cpu',0):.2f}%\n"

            f"Latency: "
            f"{stats.get('latency',0):.2f} ms\n"

            f"Signal: "
            f"{signal_level:.4f}\n"

            f"Clipping: "
            f"{live_engine.audio_levels.get('clipping', False)}\n"
        )

        app.after(
            250,
            refresh_dashboard
        )

    except Exception as e:

        log_tester(
            f"Dashboard Error: "
            f"{e}"
        )


refresh_dashboard()

refresh_fft()

# =========================================================
# [ROUTING_MATRIX]
# ROUTING MATRIX PAGE
# =========================================================

routing_title = (
    ctk.CTkLabel(
        routing_page,
        text="ROUTING MATRIX",
        font=(
            "Segoe UI",
            30,
            "bold"
        )
    )
)

routing_title.pack(
    pady=(20, 15)
)


# =========================================================
# [ROUTING_MATRIX_CARD]
# MAIN ROUTING CARD
# =========================================================

routing_frame = ctk.CTkFrame(
    routing_page
)

routing_frame.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=15
)


# =========================================================
# [ROUTING_MATRIX_GRID]
# ROUTING SWITCH GRID
# =========================================================

matrix_container = (
    ctk.CTkFrame(
        routing_frame
    )
)

matrix_container.pack(
    fill="x",
    padx=20,
    pady=20
)

columns = [
    "L",
    "R",
    "C",
    "SUB"
]

rows = [
    "L",
    "R",
    "C",
    "SUR"
]


# ======================================
# [ROUTING_HEADERS]
# TOP HEADER
# ======================================

ctk.CTkLabel(
    matrix_container,
    text=""
).grid(
    row=0,
    column=0,
    padx=10,
    pady=8
)

for col_index, col_name in enumerate(
    columns
):

    ctk.CTkLabel(
        matrix_container,
        text=col_name,
        font=(
            "Segoe UI",
            14,
            "bold"
        )
    ).grid(
        row=0,
        column=col_index + 1,
        padx=12,
        pady=10
    )


# ======================================
# [ROUTING_BODY]
# SWITCH BODY
# ======================================

routing_switches = {}

for row_index, row_name in enumerate(
    rows
):

    ctk.CTkLabel(
        matrix_container,
        text=row_name,
        font=(
            "Segoe UI",
            14,
            "bold"
        )
    ).grid(
        row=row_index + 1,
        column=0,
        padx=12,
        pady=12
    )

    for col_index, col_name in enumerate(
        columns
    ):

        key = (
            f"{row_name}_"
            f"{col_name}"
        )

        switch_var = (
            ctk.IntVar(
                value=1
            )
        )

        switch = (
            ctk.CTkCheckBox(
                matrix_container,
                text="",
                variable=(
                    switch_var
                )
            )
        )

        switch.grid(
            row=row_index + 1,
            column=col_index + 1,
            padx=14,
            pady=12
        )

        routing_switches[
            key
        ] = switch_var


# =========================================================
# [ROUTING_RATIOS]
# PRECISION ROUTING RATIOS
# =========================================================

ratio_title = (
    ctk.CTkLabel(
        routing_frame,
        text=(
            "PRECISION "
            "ROUTING RATIOS"
        ),
        font=(
            "Segoe UI",
            22,
            "bold"
        )
    )
)

ratio_title.pack(
    pady=(15, 12)
)

ratio_frame = (
    ctk.CTkFrame(
        routing_frame
    )
)

ratio_frame.pack(
    fill="x",
    padx=20,
    pady=(0, 20)
)

routing_keys = [

    ("L → L", "left_to_left"),
    ("L → R", "left_to_right"),
    ("L → Center", "left_to_center"),
    ("L → Sub", "left_to_sub"),
    ("L → Surround", "left_to_surround"),

    ("R → L", "right_to_left"),
    ("R → R", "right_to_right"),
    ("R → Center", "right_to_center"),
    ("R → Sub", "right_to_sub"),
    ("R → Surround", "right_to_surround")
]


# ======================================
# [ROUTING_RATIO_INPUTS]
# INPUT BOXES
# ======================================

for label, key in routing_keys:

    row = ctk.CTkFrame(
        ratio_frame
    )

    row.pack(
        fill="x",
        pady=4,
        padx=8
    )

    ctk.CTkLabel(
        row,
        text=label,
        width=180
    ).pack(
        side="left",
        padx=12
    )

    entry = (
        ctk.CTkEntry(
            row,
            width=120
        )
    )

    entry.insert(
        0,
        str(
            settings.get(
                key,
                0.0
            )
        )
    )

    entry.pack(
        side="right",
        padx=12
    )

    def save_ratio(
        event=None,
        k=key,
        e=entry
    ):

        try:

            settings[k] = (
                float(
                    e.get()
                )
            )

        except:
            pass

    entry.bind(
        "<KeyRelease>",
        save_ratio
    )


# =========================================================
# [ROUTING_SAVE]
# SAVE ROUTING PRESET
# =========================================================

def save_routing_preset():

    try:

        save_preset(
            settings
        )

        log_tester(
            "Routing preset saved"
        )

    except Exception as e:

        log_tester(
            f"Routing Save "
            f"Error: {e}"
        )


routing_save_btn = (
    ctk.CTkButton(
        routing_page,
        text=(
            "💾 Save "
            "Routing Preset"
        ),
        command=(
            save_routing_preset
        )
    )
)

routing_save_btn.pack(
    pady=(0, 20)
)

# =========================================================
# [FILTERS_PAGE]
# FILTER PROCESSING
# =========================================================

filters_section = DSPSection(
    filters_page,
    "FILTERS"
)

filters_section.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=20
)

filters_body = (
    filters_section.body
)

ctk.CTkLabel(
    filters_body,
    text="FILTER PROCESSING",
    font=(
        "Segoe UI",
        28,
        "bold"
    )
).pack(
    pady=(20, 10)
)

ctk.CTkLabel(
    filters_body,
    text=(
        "High Pass, Low Pass, "
        "Band Pass, Notch, "
        "Shelf Filters"
    ),
    font=(
        "Segoe UI",
        16
    )
).pack(
    pady=(0, 20)
)


# =========================================================
# [FILTER_CARDS]
# FILTER MODULES
# =========================================================

filter_modules = [

    "High Pass Filter",
    "Low Pass Filter",
    "Band Pass Filter",
    "Notch Filter",
    "Low Shelf Filter",
    "High Shelf Filter"
]

for module in filter_modules:

    card = DSPSection(
        filters_body,
        module
    )

    card.pack(
        fill="x",
        padx=15,
        pady=8
    )

    ctk.CTkLabel(
        card.body,
        text=(
            f"{module} "
            f"controls "
            f"coming soon."
        )
    ).pack(
        pady=15
    )


# =========================================================
# [EQ_PAGE]
# EQUALIZER PAGE
# =========================================================

eq_section = DSPSection(
    eq_page,
    "EQUALIZER"
)

eq_section.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=20
)

eq_body = eq_section.body

ctk.CTkLabel(
    eq_body,
    text="PARAMETRIC EQ",
    font=(
        "Segoe UI",
        28,
        "bold"
    )
).pack(
    pady=(20, 10)
)

ctk.CTkLabel(
    eq_body,
    text=(
        "Professional "
        "multi-band "
        "parametric EQ."
    ),
    font=(
        "Segoe UI",
        16
    )
).pack(
    pady=(0, 20)
)


# =========================================================
# [EQ_BANDS]
# MULTIBAND EQ
# =========================================================

eq_bands = [

    "Sub Bass",
    "Bass",
    "Low Mid",
    "Mid",
    "Upper Mid",
    "Presence",
    "Brilliance"
]

for band in eq_bands:

    band_card = (
        DSPSection(
            eq_body,
            band
        )
    )

    band_card.pack(
        fill="x",
        padx=15,
        pady=8
    )

    ctk.CTkLabel(
        band_card.body,
        text=(
            f"{band} "
            f"band "
            f"controls "
            f"coming soon."
        )
    ).pack(
        pady=15
    )


# =========================================================
# [DYNAMICS_PAGE]
# DYNAMICS PROCESSING
# =========================================================

dynamics_section = DSPSection(
    dynamics_page,
    "DYNAMICS"
)

dynamics_section.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=20
)

dynamics_body = (
    dynamics_section.body
)

ctk.CTkLabel(
    dynamics_body,
    text="DYNAMICS ENGINE",
    font=(
        "Segoe UI",
        28,
        "bold"
    )
).pack(
    pady=(20, 10)
)

ctk.CTkLabel(
    dynamics_body,
    text=(
        "Compression, "
        "Limiting, "
        "Expansion "
        "and Dynamics."
    ),
    font=(
        "Segoe UI",
        16
    )
).pack(
    pady=(0, 20)
)


# =========================================================
# [DYNAMICS_MODULES]
# DYNAMICS CARDS
# =========================================================

dynamics_modules = [

    "Compressor",
    "Limiter",
    "Expander",
    "Gate",
    "Soft Clipper",
    "Peak Control"
]

for module in dynamics_modules:

    module_card = (
        DSPSection(
            dynamics_body,
            module
        )
    )

    module_card.pack(
        fill="x",
        padx=15,
        pady=8
    )

    ctk.CTkLabel(
        module_card.body,
        text=(
            f"{module} "
            f"controls "
            f"coming soon."
        )
    ).pack(
        pady=15
    )

# =========================================================
# [SPATIAL_AUDIO_PAGE]
# SPATIAL AUDIO ENGINE
# =========================================================

spatial_section = DSPSection(
    spatial_page,
    "SPATIAL AUDIO"
)

spatial_section.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=20
)

spatial_body = (
    spatial_section.body
)

ctk.CTkLabel(
    spatial_body,
    text="SPATIAL AUDIO",
    font=(
        "Segoe UI",
        28,
        "bold"
    )
).pack(
    pady=(20, 10)
)

ctk.CTkLabel(
    spatial_body,
    text=(
        "HRTF, surround "
        "virtualization, "
        "room simulation "
        "and immersive "
        "audio controls."
    ),
    font=(
        "Segoe UI",
        16
    )
).pack(
    pady=(0, 20)
)


# =========================================================
# [SPATIAL_MODULES]
# SPATIAL MODULES
# =========================================================

spatial_modules = [

    "HRTF Engine",
    "Virtual Surround",
    "Speaker Simulation",
    "Room Simulation",
    "Head Tracking",
    "Center Extraction",
    "Stereo Width"
]

for module in spatial_modules:

    module_card = (
        DSPSection(
            spatial_body,
            module
        )
    )

    module_card.pack(
        fill="x",
        padx=15,
        pady=8
    )

    ctk.CTkLabel(
        module_card.body,
        text=(
            f"{module} "
            f"controls "
            f"coming soon."
        )
    ).pack(
        pady=15
    )


# =========================================================
# [PSYCHOACOUSTICS_PAGE]
# PSYCHOACOUSTIC ENGINE
# =========================================================

psycho_section = DSPSection(
    psycho_page,
    "PSYCHOACOUSTICS"
)

psycho_section.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=20
)

psycho_body = (
    psycho_section.body
)

ctk.CTkLabel(
    psycho_body,
    text="PSYCHOACOUSTICS",
    font=(
        "Segoe UI",
        28,
        "bold"
    )
).pack(
    pady=(20, 10)
)

ctk.CTkLabel(
    psycho_body,
    text=(
        "Harmonic enhancement, "
        "perceived clarity, "
        "spatial perception "
        "and psychoacoustic "
        "processing."
    ),
    font=(
        "Segoe UI",
        16
    )
).pack(
    pady=(0, 20)
)


# =========================================================
# [PSYCHO_MODULES]
# PSYCHO MODULES
# =========================================================

psycho_modules = [

    "Exciter",
    "Harmonic Generator",
    "Clarity Enhancer",
    "Perceived Loudness",
    "Transient Shaping",
    "Stereo Perception",
    "Air Enhancement"
]

for module in psycho_modules:

    module_card = (
        DSPSection(
            psycho_body,
            module
        )
    )

    module_card.pack(
        fill="x",
        padx=15,
        pady=8
    )

    ctk.CTkLabel(
        module_card.body,
        text=(
            f"{module} "
            f"controls "
            f"coming soon."
        )
    ).pack(
        pady=15
    )


# =========================================================
# [SETTINGS_PAGE]
# GLOBAL SETTINGS
# =========================================================

settings_section = DSPSection(
    settings_page,
    "SETTINGS"
)

settings_section.pack(
    fill="x",
    expand=False,
    padx=20,
    pady=20
)

settings_body = (
    settings_section.body
)

ctk.CTkLabel(
    settings_body,
    text="GLOBAL SETTINGS",
    font=(
        "Segoe UI",
        28,
        "bold"
    )
).pack(
    pady=(20, 10)
)


# =========================================================
# [SETTINGS_OPTIONS]
# SETTINGS CONTROLS
# =========================================================

settings_options = [

    "Auto Save Session",
    "Enable Tester Mode",
    "GPU Acceleration",
    "Realtime FFT",
    "Auto DSP Recovery",
    "Low Latency Mode"
]

for option in settings_options:

    switch = (
        ctk.CTkSwitch(
            settings_body,
            text=option
        )
    )

    switch.pack(
        anchor="w",
        padx=20,
        pady=8
    )


# =========================================================
# [SETTINGS_SAVE]
# SAVE SETTINGS
# =========================================================

save_settings_btn = (
    ctk.CTkButton(
        settings_body,
        text="💾 Save Settings"
    )
)

save_settings_btn.pack(
    pady=20
)

# =========================================================
# [APP_STARTUP]
# INITIAL APP LOAD
# =========================================================

log_tester(
    "DIVIORA AUDIO ENGINE "
    "initialized"
)

log_tester(
    "Tester Lab ready"
)

log_tester(
    "DSP System loaded"
)

log_tester(
    "Routing Matrix loaded"
)

log_tester(
    "Dashboard ready"
)


# =========================================================
# [DEFAULT_VIEW]
# INITIAL PAGE
# =========================================================

set_active_button(
    "DSP Chain"
)


# =========================================================
# [SAFE_CLOSE]
# CLEAN APPLICATION EXIT
# =========================================================

def on_closing():

    global running

    try:

        log_tester(
            "Closing application..."
        )

        # ===============================
        # ENGINE SHUTDOWN
        # ===============================

        if running:

            try:

                running = False

                live_engine.running = False

                live_engine.stop()

                log_tester(
                    "Audio engine stopped"
                )

            except Exception as e:

                log_tester(
                    f"Engine stop "
                    f"error: {e}"
                )

        # ===============================
        # SESSION SAVE
        # ===============================

        try:

            settings["dsp_blocks"] = [

                block["settings"]

                for block in dsp_blocks
            ]

            save_session(
                settings
            )

            log_tester(
                "Session auto-saved"
            )

        except Exception as e:

            log_tester(
                f"Session save "
                f"error: {e}"
            )

  
        # ===============================
        # APP DESTROY
        # ===============================

        app.destroy()

    except Exception as e:

        print(
            "Close Error:",
            e
        )

        app.destroy()


# =========================================================
# [WINDOW_PROTOCOL]
# WINDOW CLOSE EVENT
# =========================================================

app.protocol(
    "WM_DELETE_WINDOW",
    on_closing
)


# =========================================================
# [APP_MAIN_LOOP]
# APPLICATION LOOP
# =========================================================

app.mainloop()

