"""
graphic_engine.py
-----------------
A terminal-based game engine with a scalable ASCII character,
a three-column HUD bar, and a fixed 5-line bottom panel.

Layout:
  ┌──────────────────────────────────┐
  │ LIVES: 5        15:00       LV 1 │  ← three-column HUD (stampThree)
  ├──────────────────────────────────┤
  │                                  │
  │        (ASCII character)         │  ← scalable, centred (stamp)
  │          viewport height         │    height = width // 2 - overhead
  │                                  │
  ├──────────────────────────────────┤
  │ (5 fixed lines of status/log)    │  ← fixed-height bottom panel
  └──────────────────────────────────┘

The screen is kept SQUARE: terminal characters are roughly twice as tall
as they are wide, so we set height = width // 2.  Subtracting the fixed
rows (top border, HUD, 2× mid rule, 5 log lines, bottom border = 10 rows)
leaves the remaining rows for the central viewport.
"""

from shutil import get_terminal_size
from os import system, name

# ─── Terminal Dimensions ───────────────────────────────────────────────────────
width  = get_terminal_size().columns   # number of columns
# Characters are ~2× taller than wide, so width // 2 gives a square screen.
height = width // 2                    # total rows the frame should occupy

# Fixed rows consumed by the frame chrome:
#   top border (1) + HUD (1) + mid rule (1) + mid rule (1) +
#   log lines (5)  + bottom border (1) = 10 rows
OVERHEAD = 10
# Remaining rows are given to the central viewport
VIEWPORT_ROWS = max(1, height - OVERHEAD)

# ─── Box Style ─────────────────────────────────────────────────────────────────
BOLD = False  # False = thin lines, True = double/bold lines

if not BOLD:
    # Thin box-drawing characters: ─ │ ┌ ┐ ├ ┤ └ ┘
    TABLE = "─│┌┐├┤└┘"
else:
    # Bold/double box-drawing characters: ═ ║ ╔ ╗ ╠ ╣ ╚ ╝
    TABLE = "═║╔╗╠╣╚╝"

# Index reference for TABLE:
#   0=─  1=│  2=┌  3=┐  4=├  5=┤  6=└  7=┘

# ─── Horizontal Rules ─────────────────────────────────────────────────────────
# Pre-built horizontal dividers (saves recomputing each frame)
RULE_TOP    = TABLE[2] + TABLE[0] * (width - 2) + TABLE[3]  # ┌────...────┐
RULE_MID    = TABLE[4] + TABLE[0] * (width - 2) + TABLE[5]  # ├────...────┤
RULE_BOTTOM = TABLE[6] + TABLE[0] * (width - 2) + TABLE[7]  # └────...────┘

# ─── Rendering Helpers ─────────────────────────────────────────────────────────

def stamp(text: str) -> None:
    """
    Print each line of *text* centred within the box borders.
    Handles multi-line strings by splitting on newlines.
    """
    for line in text.split("\n"):
        print(TABLE[1] + str(line).center(width - 2) + TABLE[1])


def stampRight(text: str) -> None:
    """
    Print each line of *text* left-aligned inside the box (right-padded).
    Used by the original code for the HUD and the bottom prompt.
    """
    for line in text.split("\n"):
        padding = width - len(line) - 3          # 1 border + 1 space + 1 border
        print(TABLE[1] + " " + line + " " * padding + TABLE[1])


def stampThree(left: str, center: str, right: str) -> None:
    """
    Print a single line with three independent text segments:
      • *left*   – aligned to the left margin
      • *center* – centred in the full inner width
      • *right*  – aligned to the right margin

    The three strings share the same line without overlapping.
    If the combined length would overflow, the text is simply truncated.

    inner_width = width - 2  (strips the two │ borders)

    Algorithm
    ---------
    1. Centre *center* in inner_width to know its exact start/end columns.
    2. Place *left* at column 0  (after the left border).
    3. Place *right* at the last column (before the right border).
    4. Overlay the three strings into a blank canvas of inner_width chars.
    """
    inner = width - 2          # usable columns between the two │ borders

    # Build a mutable canvas filled with spaces
    canvas = [" "] * inner

    # --- LEFT: starts at position 0 ----------------------------------------
    for i, ch in enumerate(left):
        if i < inner:
            canvas[i] = ch

    # --- CENTER: centred on the canvas -------------------------------------
    start = (inner - len(center)) // 2
    for i, ch in enumerate(center):
        pos = start + i
        if 0 <= pos < inner:
            canvas[pos] = ch

    # --- RIGHT: ends at the last position -----------------------------------
    start_r = inner - len(right)
    for i, ch in enumerate(right):
        pos = start_r + i
        if 0 <= pos < inner:
            canvas[pos] = ch

    print(TABLE[1] + "".join(canvas) + TABLE[1])


# ─── Game State ────────────────────────────────────────────────────────────────

# Scalable ASCII character sprite (centred by stamp())
CHARACTER = """\
                 ..    ...............   .....
                ..     .~~~..~~~.......  .....
              . .      .~++~...~~.............
           ...          ...~~...~+............
      .......         ...~~......~~...........
   .........         .~+...~~...~.+~..........
   .........       ..~~~++. .~~.~~++..........
   .........       ...~+~~.   .~~~+++~........
  ......~..        ...~o~.~~.   .~~+~+~.......
.........        ..~+~+oooo+~      ...~~......
.......           .~~.~oooo~.         ......  
.......           .....~oo~~.  .       .....  
.........       .  ....+++~.         ......   
.~~++~~....          .~++~.       ............
.~+oo++~~....               ................. 
..+ooo+~~..  ..            ....... .~~....... 
.~oo++~....     .             .    ....~~~....
..++~.....                      .........~~...
.........              ..      ...~~~++~~.....
..                    ..~..    .~+++++++~.. ..
.           ...     ....~~~..   ~++++~...    .
             ..     ...~~~~~.. .~~.........   
             ..      ....~~.... .~........... \
"""

# Game state dictionary – all mutable values in one place
state = {
    "lives":    5,
    "level":    1,
    "time":     "15:00",
    "scene":    CHARACTER,          # main viewport content
    "log":      ["", "", "", "", ""],  # bottom panel: always exactly 5 blank lines
}


def push_log(message: str) -> None:
    """
    Append *message* to the 5-line scrolling log, dropping the oldest entry.
    The prompt '>' is rendered outside the box by the main loop, not here.
    """
    state["log"].append(message)
    state["log"] = state["log"][-5:]   # keep only the last 5 lines


# ─── Input Handler ─────────────────────────────────────────────────────────────

def player_action(command: str) -> None:
    """
    Interpret a player command and mutate *state* accordingly.

    Commands:
      quit          – exit the game
      say <text>    – print <text> in the log ("say" alone prints nothing extra)
      del           – clear the main viewport
      print         – demo viewport animation
      lv+           – debug: level up
      die           – debug: lose a life
    """
    if command == "quit":
        quit()

    elif command.startswith("say"):
        # Everything after "say" (and the space) is the message.
        # "say" alone → empty message; "say hello world" → "hello world"
        message = command[3:].strip()
        push_log(message)

    elif command == "del":
        state["scene"] = ""         # clear the main viewport

    elif command == "print":        # demo animation stub
        state["scene"] = ">\n>>\n>>>\n>>\n>"

    elif command == "lv+":          # debug: level up
        state["level"] += 1

    elif command == "die":          # debug: lose a life
        state["lives"] = max(0, state["lives"] - 1)
        push_log("You died!")

    else:
        push_log(f"Unknown: {command}")


# ─── Render Loop ───────────────────────────────────────────────────────────────

def render() -> None:
    """
    Draw the full frame to the terminal.

    Frame structure:
      RULE_TOP
      HUD bar          ← stampThree: LIVES left | TIME centre | LV right
      RULE_MID
      Main viewport    ← stamp: scene padded/trimmed to VIEWPORT_ROWS lines
      RULE_MID
      Bottom panel     ← stampRight: exactly 5 log lines
      RULE_BOTTOM
    """
    # ── HUD strings ──────────────────────────────────────────────────────────
    hud_left   = f"LIVES: {state['lives']}"
    hud_center = state["time"]
    hud_right  = f"LV {state['level']}"

    # ── Viewport: trim or pad the scene to exactly VIEWPORT_ROWS lines ───────
    scene_lines = state["scene"].split("\n")
    # Trim from the bottom if too tall
    scene_lines = scene_lines[:VIEWPORT_ROWS]
    # Pad with blank lines if too short (keeps the box square)
    while len(scene_lines) < VIEWPORT_ROWS:
        scene_lines.append("")

    # ── Bottom panel: pad/trim to exactly 5 lines ────────────────────────────
    log_lines = state["log"][-5:]
    while len(log_lines) < 5:
        log_lines.insert(0, "")

    # ── Draw ─────────────────────────────────────────────────────────────────
    print(RULE_TOP)
    stampThree(hud_left, hud_center, hud_right)
    print(RULE_MID)
    for line in scene_lines:
        # Each scene line is centred inside the border
        print(TABLE[1] + str(line).center(width - 2) + TABLE[1])
    print(RULE_MID)
    for line in log_lines:
        stampRight(line)
    print(RULE_BOTTOM)


# ─── Entry Point ───────────────────────────────────────────────────────────────

system("cls" if name == "nt" else "clear")   # initial clear

while True:
    render()
    cmd = input(" > ").strip().lower()
    player_action(cmd)
    system("cls" if name == "nt" else "clear")
