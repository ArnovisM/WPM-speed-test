import tkinter as tk
from tkinter import ttk, messagebox
import time
import random
import textwrap

# sample texts for typing practice
texts = {
    "easy": [
        "Practice makes progress.",
        "Typing fast is about accuracy first.",
        "Keep your eyes on the text, not your hands.",
        "Focus on steady rhythm and clean strokes.",
        "Consistency beats bursts of speed."
    ],
    "medium": [
        "Many developers underestimate how much accuracy influences speed. Each error breaks your rhythm, forcing corrections that slow you down more than you expect.",
        "Touch typing is like learning a musical instrument. At first you move slowly and deliberately, but with repetition your fingers learn the paths and the music starts to flow.",
        "Breathing and posture matter. Relax your shoulders, keep your wrists neutral, and let your fingers hover lightly above the keys. Tension is the enemy of speed."
    ],
    "hard": [
        "Typing is a conversation with the computer. When you type with precision, the feedback loop tightens. You think, you press, and the words appear exactly as intended. This reliability builds confidence and confidence fuels speed. The shortest path to going faster is to make fewer mistakes.",
        "Great typists rarely pound the keyboard. They glide. Their hands stay close to the home row, and their eyes stay on the screen. Like a good runner, they value cadence. They avoid heroics in favor of sustainable rhythm. Over time, this rhythm translates to impressive words per minute."
    ]
}

class TypingApp:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Typing Test App")
        self.window.geometry("900x550")
        self.window.configure(bg='#1a1a2e')
        
        self.started = False
        self.finished = False
        self.start_time = 0
        self.current_text = ""
        self.display_text = ""
        self.typed_chars = 0
        self.correct_chars = 0
        self.errors = 0
        self.time_elapsed = 0
        
        self.difficulty_var = tk.StringVar(value="medium")
        self.setup_ui()
        self.load_new_text()
        
    def setup_ui(self):
        # top section with title and controls
        top_frame = tk.Frame(self.window, bg='#1a1a2e')
        top_frame.pack(fill='x', padx=20, pady=15)
        
        title_label = tk.Label(top_frame, text="Typing Speed Test", 
                              font=('Arial', 20, 'bold'), 
                              bg='#1a1a2e', fg='white')
        title_label.pack(side='left')
        
        # controls on right side
        controls_frame = tk.Frame(top_frame, bg='#1a1a2e')
        controls_frame.pack(side='right')
        
        tk.Label(controls_frame, text="Level:", font=('Arial', 11), 
                bg='#1a1a2e', fg='white').pack(side='left', padx=(0,5))
        
        self.level_combo = ttk.Combobox(controls_frame, textvariable=self.difficulty_var,
                                       values=['easy', 'medium', 'hard'], 
                                       state='readonly', width=8)
        self.level_combo.pack(side='left', padx=(0,10))
        
        new_text_btn = tk.Button(controls_frame, text="New Text", 
                               command=self.load_new_text,
                               bg='#16213e', fg='white', 
                               font=('Arial', 10), relief='flat', padx=12)
        new_text_btn.pack(side='left', padx=5)
        
        reset_btn = tk.Button(controls_frame, text="Reset", 
                            command=self.reset_current,
                            bg='#16213e', fg='white', 
                            font=('Arial', 10), relief='flat', padx=12)
        reset_btn.pack(side='left', padx=5)
        
        # main content area
        main_frame = tk.Frame(self.window, bg='#1a1a2e')
        main_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # text display area
        display_frame = tk.LabelFrame(main_frame, text="Text to Type", 
                                    font=('Arial', 11), fg='white', bg='#1a1a2e')
        display_frame.pack(fill='both', expand=True, pady=(0,10))
        
        self.text_display = tk.Text(display_frame, height=7, wrap='word',
                                  font=('Consolas', 13), bg='#0f0f23', fg='#8892b0',
                                  state='disabled', relief='flat', padx=15, pady=10)
        self.text_display.pack(fill='both', expand=True, padx=10, pady=10)
        
        # user input area
        input_frame = tk.LabelFrame(main_frame, text="Type Here", 
                                  font=('Arial', 11), fg='white', bg='#1a1a2e')
        input_frame.pack(fill='both', expand=True)
        
        self.user_input = tk.Text(input_frame, height=7, wrap='word',
                                font=('Consolas', 13), bg='#0f0f23', fg='white',
                                relief='flat', padx=15, pady=10)
        self.user_input.pack(fill='both', expand=True, padx=10, pady=10)
        
        # disable paste
        self.user_input.bind('<Control-v>', lambda e: 'break')
        self.user_input.bind('<<Paste>>', lambda e: 'break')
        self.user_input.bind('<KeyRelease>', self.on_type)
        
        # configure text tags for highlighting
        self.text_display.tag_config('normal', foreground='#8892b0')
        self.text_display.tag_config('correct', foreground='#64ffda')
        self.text_display.tag_config('wrong', foreground='#ff5370', underline=True)
        self.text_display.tag_config('next_char', background='#2c3e50')
        
        # stats area at bottom
        stats_frame = tk.Frame(self.window, bg='#1a1a2e')
        stats_frame.pack(fill='x', padx=20, pady=15)
        
        self.time_stat = tk.Label(stats_frame, text="Time: 0.0s", 
                                font=('Consolas', 12, 'bold'), 
                                bg='#1a1a2e', fg='white')
        self.time_stat.pack(side='left')
        
        self.wpm_stat = tk.Label(stats_frame, text="WPM: 0", 
                               font=('Consolas', 12, 'bold'), 
                               bg='#1a1a2e', fg='white')
        self.wpm_stat.pack(side='left', padx=30)
        
        self.accuracy_stat = tk.Label(stats_frame, text="Accuracy: 100%", 
                                    font=('Consolas', 12, 'bold'), 
                                    bg='#1a1a2e', fg='white')
        self.accuracy_stat.pack(side='left', padx=30)
        
        # simple progress indicator
        self.progress = ttk.Progressbar(stats_frame, length=180, mode='determinate')
        self.progress.pack(side='right')
    
    def load_new_text(self):
        self.reset_everything()
        
        level = self.difficulty_var.get()
        available = texts.get(level, texts['medium'])
        self.current_text = random.choice(available)
        
        # wrap text for display
        self.display_text = textwrap.fill(self.current_text, width=70)
        
        self.text_display.config(state='normal')
        self.text_display.delete(1.0, 'end')
        self.text_display.insert(1.0, self.display_text)
        self.text_display.tag_add('normal', 1.0, 'end')
        self.text_display.config(state='disabled')
        
        self.user_input.delete(1.0, 'end')
        self.refresh_stats()
    
    def reset_current(self):
        self.user_input.delete(1.0, 'end')
        self.started = False
        self.finished = False
        self.start_time = 0
        self.typed_chars = 0
        self.correct_chars = 0
        self.errors = 0
        self.time_elapsed = 0
        self.refresh_stats()
        self.highlight_progress("")
        
    def reset_everything(self):
        self.reset_current()
        
    def on_type(self, event):
        if self.finished:
            return
            
        typed = self.user_input.get(1.0, 'end-1c')
        
        # start timing when user begins typing
        if not self.started and len(typed) > 0:
            self.started = True
            self.start_time = time.time()
            self.update_timer()
            
        # limit input length 
        typed_clean = typed.replace('\n', ' ')
        if len(typed_clean) > len(self.current_text):
            self.user_input.delete(1.0, 'end')
            self.user_input.insert(1.0, typed[:-1])
            typed_clean = typed_clean[:-1]
            
        self.highlight_progress(typed)
        self.calculate_stats(typed_clean)
        
        # check completion
        if (len(typed_clean) == len(self.current_text) and 
            self.correct_chars == len(self.current_text)):
            self.complete_test()
    
    def calculate_stats(self, typed_text):
        self.typed_chars = len(typed_text)
        self.correct_chars = 0
        
        # count correct characters
        for i in range(len(typed_text)):
            if i < len(self.current_text):
                if typed_text[i] == self.current_text[i]:
                    self.correct_chars += 1
                    
        self.errors = self.typed_chars - self.correct_chars
        if self.errors < 0:
            self.errors = 0
        
    def update_timer(self):
        if not self.started or self.finished:
            return
            
        self.time_elapsed = time.time() - self.start_time
        self.refresh_stats()
        self.window.after(50, self.update_timer)
        
    def refresh_stats(self):
        # time
        self.time_stat.config(text=f"Time: {self.time_elapsed:.1f}s")
        
        # wpm calculation
        if self.time_elapsed > 0:
            minutes = self.time_elapsed / 60
            gross_wpm = (self.typed_chars / 5) / minutes if minutes > 0 else 0
        else:
            gross_wpm = 0
            
        self.wpm_stat.config(text=f"WPM: {gross_wpm:.0f}")
        
        # accuracy
        if self.typed_chars > 0:
            acc = (self.correct_chars / self.typed_chars) * 100
        else:
            acc = 100
            
        self.accuracy_stat.config(text=f"Accuracy: {acc:.0f}%")
        
        # progress bar
        if len(self.current_text) > 0:
            progress = (self.correct_chars / len(self.current_text)) * 100
            self.progress['value'] = progress
    
    def highlight_progress(self, typed_display):
        self.text_display.config(state='normal')
        
        # clear existing highlights
        self.text_display.tag_remove('correct', 1.0, 'end')
        self.text_display.tag_remove('wrong', 1.0, 'end')
        self.text_display.tag_remove('next_char', 1.0, 'end')
        
        typed_clean = typed_display.replace('\n', ' ')
        chars_to_check = min(len(typed_clean), len(self.current_text))
        
        # build position mapping
        display_lines = self.display_text.split('\n')
        pos_map = []
        original_pos = 0
        
        for line_idx, line in enumerate(display_lines):
            for char_idx in range(len(line)):
                if original_pos >= len(self.current_text):
                    break
                pos_map.append((line_idx + 1, char_idx))
                original_pos += 1
        
        # highlight typed characters
        for i in range(chars_to_check):
            if i < len(pos_map):
                line_num, char_pos = pos_map[i]
                start_pos = f"{line_num}.{char_pos}"
                end_pos = f"{line_num}.{char_pos + 1}"
                
                if typed_clean[i] == self.current_text[i]:
                    self.text_display.tag_add('correct', start_pos, end_pos)
                else:
                    self.text_display.tag_add('wrong', start_pos, end_pos)
        
        # highlight next character
        if chars_to_check < len(self.current_text) and chars_to_check < len(pos_map):
            line_num, char_pos = pos_map[chars_to_check]
            start_pos = f"{line_num}.{char_pos}"
            end_pos = f"{line_num}.{char_pos + 1}"
            self.text_display.tag_add('next_char', start_pos, end_pos)
            
        self.text_display.config(state='disabled')
    
    def complete_test(self):
        self.finished = True
        self.time_elapsed = time.time() - self.start_time
        self.refresh_stats()
        messagebox.showinfo("Done!", "Test completed! Good job.")
        
    def start_app(self):
        self.window.mainloop()

if __name__ == "__main__":
    app = TypingApp()
    app.start_app()
