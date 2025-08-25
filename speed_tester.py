import tkinter as tk
from tkinter import ttk, messagebox
import time, random, textwrap

SAMPLE_TEXTS = {
    "Short": [
        "Practice makes progress.",
        "Typing fast is about accuracy first.",
        "Keep your eyes on the text, not your hands.",
        "Focus on steady rhythm and clean strokes.",
        "Consistency beats bursts of speed."
    ],
    "Medium": [
        "Many developers underestimate how much accuracy influences speed. Each error breaks your rhythm, forcing corrections that slow you down more than you expect.",
        "Touch typing is like learning a musical instrument. At first you move slowly and deliberately, but with repetition your fingers learn the paths and the music starts to flow.",
        "Breathing and posture matter. Relax your shoulders, keep your wrists neutral, and let your fingers hover lightly above the keys. Tension is the enemy of speed."
    ],
    "Long": [
        "Typing is a conversation with the computer. When you type with precision, the feedback loop tightens. You think, you press, and the words appear exactly as intended. This reliability builds confidence and confidence fuels speed. The shortest path to going faster is to make fewer mistakes.",
        "Great typists rarely pound the keyboard. They glide. Their hands stay close to the home row, and their eyes stay on the screen. Like a good runner, they value cadence. They avoid heroics in favor of sustainable rhythm. Over time, this rhythm translates to impressive words per minute."
    ]
}

def wrap_text(txt, width=80):
    return "\n".join(textwrap.wrap(txt, width=width, break_long_words=False, replace_whitespace=False))

class TypingTesterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Typing Speed Tester")
        self.geometry("980x640")
        self.minsize(860, 540)
        self.configure(bg="#0b1020")
        self.style = ttk.Style(self)
        self._apply_theme()
        self.mode = tk.StringVar(value="Medium")
        self._build_header()
        self._build_text_area()
        self._build_footer()
        self.reset_state()
        self.new_test()

    def _apply_theme(self):
        try:
            self.style.theme_use("clam")
        except:
            pass
        self.style.configure("TLabel", background="#0b1020", foreground="#e6e8ee", font=("Inter", 12))
        self.style.configure("Header.TLabel", font=("Inter", 18, "bold"))
        self.style.configure("Stat.TLabel", font=("JetBrains Mono", 14, "bold"))
        self.style.configure("TButton", font=("Inter", 12), padding=8)
        self.style.map("TButton", background=[("active", "#2a6df4")], foreground=[("active", "#ffffff")])
        self.style.configure("TCombobox", fieldbackground="#12172b", background="#12172b", foreground="#e6e8ee")
        self.option_add("*TCombobox*Listbox*font", ("Inter", 12))

    def _build_header(self):
        top = ttk.Frame(self, padding=(16, 16, 16, 8))
        top.pack(fill="x")
        ttk.Label(top, text="Typing Speed Tester", style="Header.TLabel").pack(side="left")
        controls = ttk.Frame(top)
        controls.pack(side="right")
        ttk.Label(controls, text="Length: ").pack(side="left", padx=(0, 6))
        self.combo = ttk.Combobox(controls, textvariable=self.mode, values=["Short", "Medium", "Long"], state="readonly", width=10)
        self.combo.pack(side="left", padx=(0, 12))
        self.btn_new = ttk.Button(controls, text="New Test", command=self.new_test)
        self.btn_new.pack(side="left", padx=6)
        self.btn_reset = ttk.Button(controls, text="Reset", command=self.reset_and_keep_text)
        self.btn_reset.pack(side="left", padx=6)

    def _build_text_area(self):
        mid = ttk.Frame(self, padding=(16, 8, 16, 8))
        mid.pack(fill="both", expand=True)
        prompt_frame = ttk.LabelFrame(mid, text="Prompt")
        prompt_frame.pack(fill="both", expand=True, pady=(0, 10))
        self.prompt = tk.Text(prompt_frame, wrap="word", height=8, padx=12, pady=12,
                              font=("JetBrains Mono", 14), state="disabled", bg="#0f1630", fg="#cfd3e3",
                              relief="flat", insertwidth=0)
        self.prompt.pack(fill="both", expand=True)
        input_frame = ttk.LabelFrame(mid, text="Your typing")
        input_frame.pack(fill="both", expand=True)
        self.input = tk.Text(input_frame, wrap="word", height=8, padx=12, pady=12,
                             font=("JetBrains Mono", 14), bg="#0f1630", fg="#e6e8ee",
                             insertbackground="#e6e8ee", relief="flat", undo=True, autoseparators=True, maxundo=-1)
        self.input.pack(fill="both", expand=True)
        self.input.bind("<KeyRelease>", self.on_key)
        self.input.bind("<<Paste>>", lambda e: "break")
        self.input.bind("<Control-v>", lambda e: "break")
        self.prompt.tag_configure("base", foreground="#9aa3bd")
        self.prompt.tag_configure("correct", foreground="#55d187")
        self.prompt.tag_configure("wrong", foreground="#ff6b6b", underline=1)
        self.prompt.tag_configure("next", background="#213055")

    def _build_footer(self):
        bottom = ttk.Frame(self, padding=(16, 8, 16, 16))
        bottom.pack(fill="x")
        self.time_lbl = ttk.Label(bottom, text="Time: 0.0s", style="Stat.TLabel")
        self.time_lbl.pack(side="left")
        self.wpm_lbl = ttk.Label(bottom, text="WPM: 0", style="Stat.TLabel")
        self.wpm_lbl.pack(side="left", padx=24)
        self.acc_lbl = ttk.Label(bottom, text="Accuracy: 100%", style="Stat.TLabel")
        self.acc_lbl.pack(side="left", padx=24)
        self.net_lbl = ttk.Label(bottom, text="Net WPM: 0", style="Stat.TLabel")
        self.net_lbl.pack(side="left", padx=24)
        self.progress = ttk.Progressbar(bottom, mode="determinate", length=200)
        self.progress.pack(side="right")

    def reset_state(self):
        self.started = False
        self.finished = False
        self.start_time = None
        self.elapsed = 0.0
        self.correct_chars = 0
        self.typed_chars = 0
        self.errors = 0

    def reset_and_keep_text(self):
        self.input.delete("1.0", "end")
        self.reset_state()
        self.update_stats()
        self._highlight_prompt("")

    def new_test(self):
        self.reset_state()
        selection = self.mode.get()
        raw = random.choice(SAMPLE_TEXTS.get(selection, SAMPLE_TEXTS["Medium"])).strip()
        self.current_text_raw = raw
        self.current_text_wrapped = wrap_text(raw, width=80)
        self._set_prompt(self.current_text_wrapped)
        self.input.delete("1.0", "end")
        self.update_stats()
        self._highlight_prompt("")

    def _set_prompt(self, txt):
        self.prompt.configure(state="normal")
        self.prompt.delete("1.0", "end")
        self.prompt.insert("1.0", txt)
        self.prompt.tag_add("base", "1.0", "end")
        self.prompt.configure(state="disabled")

    def on_key(self, event):
        if self.finished:
            return
        typed = self.input.get("1.0", "end-1c")
        if not self.started and typed:
            self.started = True
            self.start_time = time.perf_counter()
            self._tick()
        max_len = len(self.current_text_raw) + 1
        raw_typed = typed.replace("\n", " ")
        if len(raw_typed) > max_len:
            self.input.delete("1.0", "end")
            self.input.insert("1.0", typed[:-1])
            raw_typed = raw_typed[:-1]
        self._highlight_prompt(typed)
        self.typed_chars = len(raw_typed)
        self.correct_chars = sum(1 for i, ch in enumerate(raw_typed)
                                 if i < len(self.current_text_raw) and ch == self.current_text_raw[i])
        self.errors = max(0, self.typed_chars - self.correct_chars)
        if self.correct_chars == len(self.current_text_raw) and self.typed_chars == len(self.current_text_raw):
            self.finished = True
            self.elapsed = max(0.01, time.perf_counter() - self.start_time if self.start_time else 0.01)
            self.update_stats()
            messagebox.showinfo("Finished!", "Great job! Test completed.")

    def _tick(self):
        if not self.started or self.finished:
            return
        self.elapsed = max(0.01, time.perf_counter() - self.start_time)
        self.update_stats()
        self.after(100, self._tick)

    def update_stats(self):
        minutes = max(0.001, self.elapsed / 60.0)
        gross_wpm = (self.typed_chars / 5.0) / minutes if self.started else 0.0
        net_wpm = max(0.0, gross_wpm - (self.errors / minutes) if self.started else 0.0)
        accuracy = (self.correct_chars / self.typed_chars * 100.0) if self.typed_chars > 0 else 100.0
        self.time_lbl.config(text=f"Time: {self.elapsed:.1f}s")
        self.wpm_lbl.config(text=f"WPM: {gross_wpm:.1f}")
        self.acc_lbl.config(text=f"Accuracy: {accuracy:.1f}%")
        self.net_lbl.config(text=f"Net WPM: {net_wpm:.1f}")
        progress = (self.correct_chars / len(self.current_text_raw) * 100.0) if self.current_text_raw else 0.0
        self.progress["value"] = progress

    def _highlight_prompt(self, typed_display_text):
        self.prompt.configure(state="normal")
        self.prompt.tag_remove("correct", "1.0", "end")
        self.prompt.tag_remove("wrong", "1.0", "end")
        self.prompt.tag_remove("next", "1.0", "end")
        raw_typed = typed_display_text.replace("\n", " ")
        n = min(len(raw_typed), len(self.current_text_raw))
        lines = self.current_text_wrapped.split("\n")
        idx_map, raw_pointer = [], 0
        for li, ln in enumerate(lines):
            for ci, ch in enumerate(ln):
                if raw_pointer >= len(self.current_text_raw):
                    break
                idx_map.append((li, ci))
                raw_pointer += 1
        for i in range(n):
            li, ci = idx_map[i]
            start, end = f"{li+1}.{ci}", f"{li+1}.{ci+1}"
            if raw_typed[i] == self.current_text_raw[i]:
                self.prompt.tag_add("correct", start, end)
            else:
                self.prompt.tag_add("wrong", start, end)
        if n < len(self.current_text_raw):
            li, ci = idx_map[n]
            start, end = f"{li+1}.{ci}", f"{li+1}.{ci+1}"
            self.prompt.tag_add("next", start, end)
        self.prompt.configure(state="disabled")

if __name__ == "__main__":
    app = TypingTesterApp()
    app.mainloop()