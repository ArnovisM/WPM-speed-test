import tkinter as tk
from tkinter import ttk, messagebox
import time
import random
import textwrap

# TODO: add more text samples later
TEXTS = {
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

class TypingTest:
    def __init__(self):
        self.root = tk.Tk()
        self.setup_window()
        
        # state variables
        self.is_started = False
        self.is_done = False
        self.start_time = None
        self.current_text = ""
        self.wrapped_text = ""
        
        # stats
        self.chars_typed = 0
        self.correct_chars = 0
        self.total_errors = 0
        self.elapsed_time = 0.0
        
        self.difficulty = tk.StringVar(value="Medium")
        self.create_widgets()
        self.get_new_text()
        
    def setup_window(self):
        self.root.title("Typing Speed Test")
        self.root.geometry("950x600")
        self.root.configure(bg="#0b1020")
        
        # try to make it look decent
        self.style = ttk.Style()
        try:
            self.style.theme_use("clam")
        except:
            pass  # whatever, use default
            
        self.configure_styles()
        
    def configure_styles(self):
        # dark theme colors
        bg_color = "#0b1020"
        text_color = "#e6e8ee"
        
        self.style.configure("TLabel", 
                           background=bg_color, 
                           foreground=text_color, 
                           font=("Inter", 12))
        
        self.style.configure("Title.TLabel", 
                           font=("Inter", 18, "bold"))
        
        self.style.configure("Stats.TLabel", 
                           font=("JetBrains Mono", 14, "bold"))
        
        self.style.configure("TButton", 
                           font=("Inter", 12), 
                           padding=8)
        
    def create_widgets(self):
        # header section
        header_frame = ttk.Frame(self.root, padding=(16, 16, 16, 8))
        header_frame.pack(fill="x")
        
        title = ttk.Label(header_frame, text="Typing Speed Test", style="Title.TLabel")
        title.pack(side="left")
        
        # controls on the right
        controls = ttk.Frame(header_frame)
        controls.pack(side="right")
        
        ttk.Label(controls, text="Difficulty: ").pack(side="left", padx=(0, 6))
        
        self.difficulty_combo = ttk.Combobox(controls, 
                                           textvariable=self.difficulty,
                                           values=["Short", "Medium", "Long"],
                                           state="readonly",
                                           width=10)
        self.difficulty_combo.pack(side="left", padx=(0, 12))
        
        new_btn = ttk.Button(controls, text="New Text", command=self.get_new_text)
        new_btn.pack(side="left", padx=6)
        
        reset_btn = ttk.Button(controls, text="Reset", command=self.reset_test)
        reset_btn.pack(side="left", padx=6)
        
        # main content area
        content_frame = ttk.Frame(self.root, padding=(16, 8, 16, 8))
        content_frame.pack(fill="both", expand=True)
        
        # text to type
        prompt_frame = ttk.LabelFrame(content_frame, text="Text to type")
        prompt_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        self.text_display = tk.Text(prompt_frame, 
                                  wrap="word", 
                                  height=8,
                                  padx=12, 
                                  pady=12,
                                  font=("JetBrains Mono", 14),
                                  state="disabled",
                                  bg="#0f1630",
                                  fg="#cfd3e3",
                                  relief="flat")
        self.text_display.pack(fill="both", expand=True)
        
        # user input area
        input_frame = ttk.LabelFrame(content_frame, text="Start typing here")
        input_frame.pack(fill="both", expand=True)
        
        self.text_input = tk.Text(input_frame,
                                wrap="word",
                                height=8,
                                padx=12,
                                pady=12,
                                font=("JetBrains Mono", 14),
                                bg="#0f1630",
                                fg="#e6e8ee",
                                insertbackground="#e6e8ee",
                                relief="flat")
        self.text_input.pack(fill="both", expand=True)
        
        # bind events
        self.text_input.bind("<KeyRelease>", self.handle_typing)
        self.text_input.bind("<<Paste>>", lambda e: "break")  # disable paste
        
        # setup text highlighting tags
        self.text_display.tag_configure("default", foreground="#9aa3bd")
        self.text_display.tag_configure("correct", foreground="#55d187")
        self.text_display.tag_configure("incorrect", foreground="#ff6b6b", underline=1)
        self.text_display.tag_configure("current", background="#213055")
        
        # stats section
        stats_frame = ttk.Frame(self.root, padding=(16, 8, 16, 16))
        stats_frame.pack(fill="x")
        
        self.time_label = ttk.Label(stats_frame, text="Time: 0.0s", style="Stats.TLabel")
        self.time_label.pack(side="left")
        
        self.wpm_label = ttk.Label(stats_frame, text="WPM: 0", style="Stats.TLabel")
        self.wpm_label.pack(side="left", padx=24)
        
        self.accuracy_label = ttk.Label(stats_frame, text="Accuracy: 100%", style="Stats.TLabel")
        self.accuracy_label.pack(side="left", padx=24)
        
        self.net_wpm_label = ttk.Label(stats_frame, text="Net WPM: 0", style="Stats.TLabel")
        self.net_wpm_label.pack(side="left", padx=24)
        
        # progress bar
        self.progress_bar = ttk.Progressbar(stats_frame, mode="determinate", length=200)
        self.progress_bar.pack(side="right")
    
    def get_new_text(self):
        """Load a new text sample"""
        self.reset_all()
        
        selected_difficulty = self.difficulty.get()
        available_texts = TEXTS.get(selected_difficulty, TEXTS["Medium"])
        
        self.current_text = random.choice(available_texts).strip()
        self.wrapped_text = textwrap.fill(self.current_text, width=80)
        
        # display the text
        self.text_display.configure(state="normal")
        self.text_display.delete("1.0", "end")
        self.text_display.insert("1.0", self.wrapped_text)
        self.text_display.tag_add("default", "1.0", "end")
        self.text_display.configure(state="disabled")
        
        self.text_input.delete("1.0", "end")
        self.update_display()
    
    def reset_test(self):
        """Reset current test but keep the same text"""
        self.text_input.delete("1.0", "end")
        self.reset_stats()
        self.update_display()
        self.highlight_text("")
        
    def reset_all(self):
        """Reset everything including stats"""
        self.reset_stats()
        
    def reset_stats(self):
        """Reset just the timing and stats"""
        self.is_started = False
        self.is_done = False
        self.start_time = None
        self.elapsed_time = 0.0
        self.chars_typed = 0
        self.correct_chars = 0
        self.total_errors = 0
        
    def handle_typing(self, event):
        if self.is_done:
            return
            
        typed_text = self.text_input.get("1.0", "end-1c")
        
        # start timer on first keystroke
        if not self.is_started and typed_text:
            self.is_started = True
            self.start_time = time.perf_counter()
            self.update_timer()
            
        # prevent typing beyond text length
        raw_typed = typed_text.replace("\n", " ")
        if len(raw_typed) > len(self.current_text):
            # trim excess
            self.text_input.delete("1.0", "end")
            self.text_input.insert("1.0", typed_text[:-1])
            raw_typed = raw_typed[:-1]
            
        self.highlight_text(typed_text)
        self.calculate_stats(raw_typed)
        
        # check if finished
        if (self.correct_chars == len(self.current_text) and 
            len(raw_typed) == len(self.current_text)):
            self.finish_test()
    
    def calculate_stats(self, typed):
        """Update typing statistics"""
        self.chars_typed = len(typed)
        
        # count correct characters
        self.correct_chars = 0
        for i, char in enumerate(typed):
            if i < len(self.current_text) and char == self.current_text[i]:
                self.correct_chars += 1
                
        self.total_errors = max(0, self.chars_typed - self.correct_chars)
        
    def update_timer(self):
        """Update timer and stats"""
        if not self.is_started or self.is_done:
            return
            
        self.elapsed_time = time.perf_counter() - self.start_time
        self.update_display()
        self.root.after(100, self.update_timer)  # update every 100ms
        
    def update_display(self):
        """Update all the stat labels"""
        if self.elapsed_time <= 0:
            minutes = 0.001
        else:
            minutes = self.elapsed_time / 60.0
            
        # calculate WPM (words per minute)
        if self.is_started and minutes > 0:
            gross_wpm = (self.chars_typed / 5.0) / minutes
            error_rate = self.total_errors / minutes
            net_wpm = max(0.0, gross_wpm - error_rate)
        else:
            gross_wpm = 0.0
            net_wpm = 0.0
            
        # accuracy percentage
        if self.chars_typed > 0:
            accuracy = (self.correct_chars / self.chars_typed) * 100.0
        else:
            accuracy = 100.0
            
        # update labels
        self.time_label.config(text=f"Time: {self.elapsed_time:.1f}s")
        self.wpm_label.config(text=f"WPM: {gross_wpm:.1f}")
        self.accuracy_label.config(text=f"Accuracy: {accuracy:.1f}%")
        self.net_wpm_label.config(text=f"Net WPM: {net_wpm:.1f}")
        
        # progress bar
        if self.current_text:
            progress = (self.correct_chars / len(self.current_text)) * 100.0
            self.progress_bar["value"] = progress
    
    def highlight_text(self, typed_display):
        """Highlight correct/incorrect characters in the display"""
        self.text_display.configure(state="normal")
        
        # clear previous highlighting
        self.text_display.tag_remove("correct", "1.0", "end")
        self.text_display.tag_remove("incorrect", "1.0", "end")
        self.text_display.tag_remove("current", "1.0", "end")
        
        raw_typed = typed_display.replace("\n", " ")
        chars_to_check = min(len(raw_typed), len(self.current_text))
        
        # create mapping from original text positions to display positions
        display_lines = self.wrapped_text.split("\n")
        position_map = []
        text_index = 0
        
        for line_num, line in enumerate(display_lines):
            for char_pos, char in enumerate(line):
                if text_index >= len(self.current_text):
                    break
                position_map.append((line_num, char_pos))
                text_index += 1
        
        # highlight each character
        for i in range(chars_to_check):
            if i >= len(position_map):
                break
                
            line_num, char_pos = position_map[i]
            start_pos = f"{line_num + 1}.{char_pos}"
            end_pos = f"{line_num + 1}.{char_pos + 1}"
            
            if raw_typed[i] == self.current_text[i]:
                self.text_display.tag_add("correct", start_pos, end_pos)
            else:
                self.text_display.tag_add("incorrect", start_pos, end_pos)
        
        # highlight next character to type
        if chars_to_check < len(self.current_text) and chars_to_check < len(position_map):
            line_num, char_pos = position_map[chars_to_check]
            start_pos = f"{line_num + 1}.{char_pos}"
            end_pos = f"{line_num + 1}.{char_pos + 1}"
            self.text_display.tag_add("current", start_pos, end_pos)
            
        self.text_display.configure(state="disabled")
    
    def finish_test(self):
        """Handle test completion"""
        self.is_done = True
        self.elapsed_time = time.perf_counter() - self.start_time if self.start_time else 0.01
        self.update_display()
        messagebox.showinfo("Test Complete", "Nice work! You finished the typing test.")
        
    def run(self):
        """Start the application"""
        self.root.mainloop()

def main():
    app = TypingTest()
    app.run()

if __name__ == "__main__":
    main()
