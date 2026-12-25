import tkinter as tk
from tkinter import font
import random
import math
import re
from fractions import Fraction

# -------------------- MEME NUMBERS (expanded) --------------------
MEME_NUMBERS = {
    "69": "nice 😏",
    "420": "blaze it 🍃",
    "666": "the number of the beast 😈",
    "21": "what's 9+10? 😂",
    "404": "not found",
    "300": "THIS IS SPARTA!",
    "0": "chillin' 🧊",
    "67": "677777!!!!!!!!!!!!!!!!!!!!!!!🔥🔥🔥🔥🔥🔥",
    "143": "i love you ❤️",
    "187": "on the cops 💀",
    "42069": "nice²",
    "777": "lucky 🎰",
    "808": "heartbreak 💔",
    "1234": "countin' up",
    "555": "crying in the club 😭",
    "80085": "BOOBS",
    "58008": "BOOBS upside down",
    "5318008": "BOOBIES",
    "8008135": "BOOBIES deluxe",
    "69420": "nice³",
    "420691337": "elite gamer moment",
    "1337": "LEET",
    "1738": "Fetty Wap",
    "1017": "Gucci Mane",
    "88": "double infinity",
    "123456789": "almost counting",
    "314159": "π slice",
    "271828": "e-azy",
    "161803": "golden ratio vibes",
    "1111": "make a wish ✨",
    "1212": "angel numbers",
    "14"  : "happy birthday ariq my cousin "
}

# -------------------- SLANG & ERROR --------------------
SLANG_RESULTS = [
    "sheesh", "bussin'", "fr", "periodt", "slay", "LETS GOOOOOO",
    "no cap 🧢", "bet", "ate and left no crumbs", "slay the boots down",
    "it's giving ... correct", "delulu is the solulu", "skibidi dop dop",
    "gyatt", "rizzler", "sigma grindset", "sus", "ick",
    "main character energy", "rent free", "lowkey valid",
    "highkey facts", "ong", "frfr", "say less", "vibing",
    "understood the assignment", "mother is mothering",
    "this ate", "the math is mathing", "yassified digits",
    "brain goes brrr", "certified slay", "it's the answer for me",
]

ERROR_MESSAGES = [
    "math ain't mathin' 🤨",
    "sir, this is a Wendy's 🍔",
    "vibes are off 💀",
    "skill issue",
    "you thought you ate? ... leave the crumbs",
    "error 404: brain cells not found",
    "that's a no from me dawg",
    "girl, what is this 😭",
    "the numbers are giving ... nothing",
    "ratio + L + you fell off",
    "sus input detected 🕵️",
    "delulu is NOT the solulu here",
    "ripped the vibes, try again",
]

# -------------------- STYLES --------------------
BG = "#0b0914"
BTN_BG = "#1b1730"
BTN_FG = "#e0def4"
ACCENT = "#ff66c4"
ACCENT_FG = "#0b0914"
DISPLAY_BG = "#16122b"
DISPLAY_FG = "#e0def4"
STATUS_FG = "#00d2ff"
FONT_FAMILY = "Segoe UI"
SHIFT_ACTIVE_BG = "#ff66c4"
SHIFT_ACTIVE_FG = "#0b0914"

# -------------------- GLOBAL STATE --------------------
last_answer = 0
current_expression = ""
history = []

last_result_decimal = None
last_result_fraction_str = None
show_as_fraction = False

# 2nd (shift) state
shift_active = False
shift_buttons = {}   # dict to store refs to buttons we need to swap

# -------------------- HELPERS --------------------
def get_meme_phrase(text):
    if text.isdigit():
        return MEME_NUMBERS.get(text, "")
    return ""

def sanitize(expr):
    expr = expr.replace("Ans", str(last_answer))
    expr = expr.replace('×', '*')
    expr = expr.replace('÷', '/')
    expr = expr.replace('−', '-')
    expr = expr.replace('^', '**')
    expr = expr.replace('√', 'sqrt')
    expr = expr.replace('∛', 'cbrt')
    expr = expr.replace('π', 'pi')
    return expr

def _safe_dict_rad():
    return {
        'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
        'asin': math.asin, 'acos': math.acos, 'atan': math.atan,
        'sinh': math.sinh, 'cosh': math.cosh, 'tanh': math.tanh,
        'asinh': math.asinh, 'acosh': math.acosh, 'atanh': math.atanh,
        'log': math.log10, 'ln': math.log,
        'sqrt': math.sqrt, 'cbrt': lambda x: x ** (1 / 3),
        'pi': math.pi, 'e': math.e,
        'abs': abs,
        'fact': math.factorial,
        'nPr': lambda n, r: math.perm(n, r),
        'nCr': lambda n, r: math.comb(n, r),
        'exp': math.exp,
        'pow': pow,
    }

def _safe_dict_deg():
    d = _safe_dict_rad()
    d['sin'] = lambda x: math.sin(math.radians(x))
    d['cos'] = lambda x: math.cos(math.radians(x))
    d['tan'] = lambda x: math.tan(math.radians(x))
    d['asin'] = lambda x: math.degrees(math.asin(x))
    d['acos'] = lambda x: math.degrees(math.acos(x))
    d['atan'] = lambda x: math.degrees(math.atan(x))
    return d

# -------------------- GUI --------------------
root = tk.Tk()
root.title("💅 calc · skibidi sigma edition · scientific")
root.geometry("500x620")
root.resizable(False, False)
root.configure(bg=BG)

angle_mode = tk.StringVar(value="DEG")
status_var = tk.StringVar()
slang_clear_id = [None]
error_clear_id = [None]

def toggle_angle_mode():
    if angle_mode.get() == "DEG":
        angle_mode.set("RAD")
    else:
        angle_mode.set("DEG")
    angle_btn.config(text=angle_mode.get())

def update_status(meme_phrase=None, slang=None, error=None):
    if slang_clear_id[0]:
        root.after_cancel(slang_clear_id[0])
        slang_clear_id[0] = None
    if error_clear_id[0]:
        root.after_cancel(error_clear_id[0])
        error_clear_id[0] = None

    if meme_phrase:
        status_var.set(meme_phrase)
    elif error:
        status_var.set(error)
        error_clear_id[0] = root.after(2500, lambda: status_var.set(""))
    elif slang:
        status_var.set(slang)
        slang_clear_id[0] = root.after(2000, lambda: status_var.set(""))
    else:
        status_var.set("")

def update_display():
    lines = [""] * (3 - len(history))
    lines.extend(history)
    lines.append(current_expression)
    content = "\n".join(lines)

    display.config(state="normal")
    display.delete("1.0", "end")
    display.insert("1.0", content)
    display.config(state="disabled")

def on_display_click(event):
    idx = display.index(f"@{event.x},{event.y}")
    line_num = int(idx.split('.')[0])
    line_text = display.get(f"{line_num}.0", f"{line_num}.end")
    if '=' in line_text:
        expr_part = line_text.split('=', 1)[0].strip()
        global current_expression
        current_expression = expr_part
        update_display()

def ac_clear():
    global current_expression, history, last_result_decimal, last_result_fraction_str, show_as_fraction
    current_expression = ""
    history.clear()
    last_result_decimal = None
    last_result_fraction_str = None
    show_as_fraction = False
    update_display()
    update_status()

def s_to_d_toggle():
    global show_as_fraction, history
    if last_result_decimal is None or last_result_fraction_str is None or not history:
        update_status(error="nothing to convert 🤷")
        return
    show_as_fraction = not show_as_fraction
    last_line = history[-1]
    expr_part = last_line.split("=")[0]
    if show_as_fraction:
        new_line = f"{expr_part}={last_result_fraction_str}"
    else:
        new_line = f"{expr_part}={last_result_decimal}"
    history[-1] = new_line
    update_display()

# ---------- 2ND (SHIFT) LOGIC ----------
def toggle_shift():
    global shift_active
    shift_active = not shift_active
    # Update the shift button appearance
    if shift_active:
        shift_btn.config(bg=SHIFT_ACTIVE_BG, fg=SHIFT_ACTIVE_FG, text="2nd ✓")
    else:
        shift_btn.config(bg=BTN_BG, fg=ACCENT, text="2nd")

    # Swap button labels for √ ↔ ⁿ√ and x² ↔ xⁿ
    if shift_active:
        shift_buttons['√'].config(text="ⁿ√")
        shift_buttons['x²'].config(text="xⁿ")
    else:
        shift_buttons['√'].config(text="√")
        shift_buttons['x²'].config(text="x²")

# ---- actions for the alternate buttons ----
def insert_nth_root():
    """Insert template for nth root: ^(1/   then user types the index and closes )"""
    global current_expression, shift_active
    if current_expression and (current_expression[-1].isdigit() or current_expression[-1] == ')'):
        current_expression += "^(1/"
    else:
        current_expression += "^(1/"
    update_display()
    # turn off shift after use
    if shift_active:
        toggle_shift()

def insert_custom_power():
    """Insert template for custom power: ^(   user types exponent and closes )"""
    global current_expression, shift_active
    if current_expression and (current_expression[-1].isdigit() or current_expression[-1] == ')'):
        current_expression += "^("
    else:
        current_expression += "^("
    update_display()
    if shift_active:
        toggle_shift()

def click(key):
    global current_expression, last_answer, history, last_result_decimal, last_result_fraction_str, show_as_fraction
    global shift_active

    # If shift is active and we press a shifted button, perform alt action
    if shift_active and key in ('√', 'x²'):
        if key == '√':
            insert_nth_root()
        else:
            insert_custom_power()
        return

    # Normal processing
    current = current_expression

    if key == "C":
        current_expression = ""
        history.clear()
        update_display()
        update_status()
        return
    if key == "⌫":
        current_expression = current[:-1]
        update_display()
        meme = get_meme_phrase(current_expression)
        update_status(meme_phrase=meme)
        return
    if key == "=":
        try:
            expr = sanitize(current)
            mode = angle_mode.get()
            safe_dict = _safe_dict_deg() if mode == "DEG" else _safe_dict_rad()
            result = eval(expr, {"__builtins__": None}, safe_dict)
            if isinstance(result, float) and result == int(result):
                result = int(result)
            last_result_decimal = result
            show_as_fraction = False
            try:
                frac = Fraction(result).limit_denominator(1000)
                if abs(float(frac) - result) < 1e-9:
                    last_result_fraction_str = f"{frac.numerator}/{frac.denominator}"
                else:
                    last_result_fraction_str = None
            except Exception:
                last_result_fraction_str = None
            completed = f"{current}={result}"
            history.append(completed)
            if len(history) > 3:
                history.pop(0)
            current_expression = ""
            last_answer = result
            update_display()
            meme = get_meme_phrase(str(result))
            if meme:
                update_status(meme_phrase=meme)
            else:
                update_status(slang=random.choice(SLANG_RESULTS))
        except Exception:
            current_expression = ""
            update_display()
            update_status(error=random.choice(ERROR_MESSAGES))
        return

    func_with_paren = [
        "sin", "cos", "tan", "asin", "acos", "atan",
        "log", "ln", "sqrt", "cbrt", "10^", "nPr", "nCr"
    ]
    if key in func_with_paren:
        current_expression = current + key + "("
        update_display()
        update_status()
        return

    if key == "π":
        current_expression = current + "π"
        update_display()
        update_status()
        return
    if key == "e":
        current_expression = current + "e"
        update_display()
        update_status()
        return
    # x² and x³ here only if shift not active (already handled)
    if key == "x²":
        if current and (current[-1].isdigit() or current[-1] == ')'):
            current_expression = current + "^(2)"
        update_display()
        update_status()
        return
    if key == "x³":
        if current and (current[-1].isdigit() or current[-1] == ')'):
            current_expression = current + "^(3)"
        update_display()
        update_status()
        return
    if key == "x⁻¹":
        if current and (current[-1].isdigit() or current[-1] == ')'):
            current_expression = current + "^(-1)"
        update_display()
        update_status()
        return

    if key == "!":
        new_expr = re.sub(r'(\d+)$', lambda m: f'fact({m.group(1)})', current)
        if new_expr != current:
            current_expression = new_expr
        update_display()
        update_status()
        return
    if key == "EXP":
        current_expression = current + "×10^"
        update_display()
        update_status()
        return
    if key == "±":
        if current:
            try:
                num = float(current)
                if num.is_integer():
                    num = int(num)
                current_expression = str(-num)
            except ValueError:
                pass
        update_display()
        update_status()
        return
    if key == "Ans":
        current_expression = current + "Ans"
        update_display()
        update_status()
        return

    new_text = current + key
    current_expression = new_text
    update_display()
    meme = get_meme_phrase(new_text)
    update_status(meme_phrase=meme)

# -------------------- KEYBOARD BINDINGS --------------------
def key_handler(event):
    special = {
        'BackSpace': '⌫', 'Return': '=', 'KP_Enter': '=',
        'Escape': 'AC', 'Delete': 'C',
        'KP_Add': '+', 'KP_Subtract': '−', 'KP_Multiply': '×',
        'KP_Divide': '÷', 'KP_Decimal': '.'
    }
    keysym = event.keysym
    if keysym in special:
        key = special[keysym]
        if key == 'AC':
            ac_clear()
        else:
            click(key)
        return "break"
    if keysym.startswith('KP_') and keysym[3:].isdigit():
        click(keysym[3:])
        return "break"
    char = event.char
    if not char:
        return
    char_map = {
        '0':'0','1':'1','2':'2','3':'3','4':'4','5':'5','6':'6','7':'7','8':'8','9':'9',
        '+':'+', '-':'−', '*':'×', '/':'÷', '^':'^',
        '(':'(', ')':')', '.':'.', '%':'%',
        'a':'Ans', 'p':'π', 'e':'e', 'E':'EXP', '!':'!'
    }
    if char in char_map:
        click(char_map[char])
        return "break"

root.bind('<Key>', key_handler)

# -------------------- BUILD WIDGETS --------------------
display_font = font.Font(family="Consolas", size=16, weight="normal")
btn_font = font.Font(family=FONT_FAMILY, size=11, weight="bold")
status_font = font.Font(family=FONT_FAMILY, size=11, slant="italic")

top_frame = tk.Frame(root, bg=BG)
top_frame.pack(fill="x", padx=15, pady=(15, 5))

# Shift (2nd) button on the left
shift_btn = tk.Button(
    top_frame, text="2nd", font=btn_font,
    bg=BTN_BG, fg=ACCENT, bd=0, relief="flat",
    command=toggle_shift, padx=8, pady=2
)
shift_btn.pack(side="left", padx=(0, 10))

# Angle mode on the right
angle_btn = tk.Button(
    top_frame, textvariable=angle_mode, font=btn_font,
    bg=BTN_BG, fg=ACCENT, bd=0, relief="flat",
    command=toggle_angle_mode, padx=8, pady=2
)
angle_btn.pack(side="right", padx=(5, 0))

display_frame = tk.Frame(root, bg=BG)
display_frame.pack(fill="x", padx=20, pady=(0, 5))

display = tk.Text(
    display_frame, font=display_font, bg=DISPLAY_BG, fg=DISPLAY_FG,
    bd=0, relief="flat", height=4, wrap="none", state="disabled"
)
display.pack(fill="x", ipady=8, padx=5, pady=5)
display.bind("<Button-1>", on_display_click)

status_label = tk.Label(
    root, textvariable=status_var, font=status_font, bg=BG, fg=STATUS_FG, anchor="e"
)
status_label.pack(fill="x", padx=25, pady=(0, 10))

button_frame = tk.Frame(root, bg=BG)
button_frame.pack(padx=10, pady=10, fill="both", expand=True)

for r in range(8):
    button_frame.rowconfigure(r, weight=1)
for c in range(6):
    button_frame.columnconfigure(c, weight=1)

# ---------- BUTTON LAYOUT (ALL ORIGINAL) ----------
layout_specs = [
    (0, 0, "sin", 1, 1), (0, 1, "cos", 1, 1), (0, 2, "tan", 1, 1),
    (0, 3, "log", 1, 1), (0, 4, "ln", 1, 1), (0, 5, "π", 1, 1),
    (1, 0, "asin", 1, 1), (1, 1, "acos", 1, 1), (1, 2, "atan", 1, 1),
    (1, 3, "√", 1, 1), (1, 4, "x²", 1, 1), (1, 5, "x³", 1, 1),
    (2, 0, "nPr", 1, 1), (2, 1, "nCr", 1, 1), (2, 2, "!", 1, 1),
    (2, 3, "x⁻¹", 1, 1), (2, 4, "10^", 1, 1), (2, 5, "e", 1, 1),
    (3, 0, "(", 1, 1), (3, 1, ")", 1, 1), (3, 2, "⌫", 1, 1),
    (3, 3, "C", 1, 1), (3, 4, "÷", 1, 1), (3, 5, "×", 1, 1),
    (4, 0, "7", 1, 1), (4, 1, "8", 1, 1), (4, 2, "9", 1, 1),
    (4, 3, "−", 1, 1), (4, 4, "%", 1, 1), (4, 5, "±", 1, 1),
    (5, 0, "4", 1, 1), (5, 1, "5", 1, 1), (5, 2, "6", 1, 1),
    (5, 3, "+", 1, 1), (5, 4, "EXP", 1, 1), (5, 5, "^", 1, 1),
    (6, 0, "1", 1, 1), (6, 1, "2", 1, 1), (6, 2, "3", 1, 1),
    (6, 3, ".", 1, 1), (6, 4, "=", 2, 1),
    (7, 0, "0", 2, 1), (7, 2, "Ans", 1, 1),
    (7, 3, "AC", 1, 1), (7, 4, "S↔D", 2, 1),
]

for (r, c, text, colspan, rowspan) in layout_specs:
    if text == "AC":
        cmd = ac_clear
    elif text == "S↔D":
        cmd = s_to_d_toggle
    else:
        cmd = lambda t=text: click(t)

    if text == "=":
        bg = ACCENT
        fg = ACCENT_FG
        active_bg = "#ff8ad4"
    else:
        bg = BTN_BG
        fg = BTN_FG
        active_bg = "#2d264a"

    btn = tk.Button(
        button_frame, text=text, font=btn_font,
        bg=bg, fg=fg, activebackground=active_bg, activeforeground="white",
        bd=0, relief="flat", padx=5, pady=8, command=cmd
    )
    btn.grid(row=r, column=c, columnspan=colspan, rowspan=rowspan,
             sticky="nsew", padx=2, pady=2)

    # Remember the √ and x² buttons for shift swapping
    if text == "√":
        shift_buttons['√'] = btn
    elif text == "x²":
        shift_buttons['x²'] = btn

update_display()
root.mainloop()