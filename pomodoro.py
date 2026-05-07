import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import datetime
import threading

DATA_FILE = 'pomodoro_data.json'

class PomodoroApp:
    def __init__(self, root):
        self.root = root
        self.root.title('番茄钟')
        self.root.geometry('400x650')
        self.root.resizable(False, False)
        self.root.configure(bg='#1a1a2e')

        self.work_minutes = 25
        self.break_minutes = 5
        self.time_left = self.work_minutes * 60
        self.is_running = False
        self.is_break = False
        self.timer = None
        self.selected_task_index = None

        self.load_data()
        self.setup_ui()
        self.update_display()

    def load_data(self):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                self.data = json.load(f)
        except:
            self.data = {'tasks': [], 'stats': {'total_pomodoros': 0, 'total_minutes': 0}}

    def save_data(self):
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def setup_ui(self):
        # Title
        title = tk.Label(self.root, text='🍅 番茄钟', font=('SimHei', 24, 'bold'),
                        bg='#1a1a2e', fg='#e94560')
        title.pack(pady=15)

        # Timer frame
        timer_frame = tk.Frame(self.root, bg='#16213e', bd=1, relief='solid')
        timer_frame.pack(padx=20, pady=10, fill='x')

        self.timer_label = tk.Label(timer_frame, text='25:00', font=('Consolas', 48, 'bold'),
                                   bg='#16213e', fg='#fff')
        self.timer_label.pack(pady=20)

        self.status_label = tk.Label(timer_frame, text='准备开始', font=('SimHei', 12),
                                    bg='#16213e', fg='#aaa')
        self.status_label.pack()

        # Buttons
        btn_frame = tk.Frame(timer_frame, bg='#16213e')
        btn_frame.pack(pady=15)

        self.start_btn = tk.Button(btn_frame, text='开始', font=('SimHei', 12),
                                   bg='#e94560', fg='#fff', width=8, command=self.start_timer)
        self.start_btn.grid(row=0, column=0, padx=5)

        self.pause_btn = tk.Button(btn_frame, text='暂停', font=('SimHei', 12),
                                   bg='#4a4a6a', fg='#fff', width=8, command=self.pause_timer)
        self.pause_btn.grid(row=0, column=1, padx=5)

        self.reset_btn = tk.Button(btn_frame, text='重置', font=('SimHei', 12),
                                   bg='#4a4a6a', fg='#fff', width=8, command=self.reset_timer)
        self.reset_btn.grid(row=0, column=2, padx=5)

        # Settings
        settings_frame = tk.Frame(timer_frame, bg='#16213e')
        settings_frame.pack(pady=10)

        tk.Label(settings_frame, text='专注:', bg='#16213e', fg='#aaa').grid(row=0, column=0)
        self.work_var = tk.StringVar(value='25')
        work_entry = tk.Entry(settings_frame, textvariable=self.work_var, width=5, bg='#2a2a4e', fg='#fff')
        work_entry.grid(row=0, column=1)
        tk.Label(settings_frame, text='分', bg='#16213e', fg='#aaa').grid(row=0, column=2)

        tk.Label(settings_frame, text='休息:', bg='#16213e', fg='#aaa').grid(row=0, column=3, padx=(15,0))
        self.break_var = tk.StringVar(value='5')
        break_entry = tk.Entry(settings_frame, textvariable=self.break_var, width=5, bg='#2a2a4e', fg='#fff')
        break_entry.grid(row=0, column=4)
        tk.Label(settings_frame, text='分', bg='#16213e', fg='#aaa').grid(row=0, column=5)

        # Tasks section
        task_frame = tk.Frame(self.root, bg='#1a1a2e')
        task_frame.pack(padx=20, pady=10, fill='both', expand=True)

        tk.Label(task_frame, text='📝 任务列表', font=('SimHei', 14, 'bold'),
                bg='#1a1a2e', fg='#4ecca3').pack(anchor='w')

        task_input_frame = tk.Frame(task_frame, bg='#1a1a2e')
        task_input_frame.pack(fill='x', pady=10)

        self.task_entry = tk.Entry(task_input_frame, font=('SimHei', 11), bg='#2a2a4e', fg='#fff')
        self.task_entry.pack(side='left', fill='x', expand=True, padx=(0,10))
        self.task_entry.bind('<Return>', lambda e: self.add_task())

        add_btn = tk.Button(task_input_frame, text='添加', font=('SimHei', 11),
                           bg='#4ecca3', fg='#1a1a2e', command=self.add_task)
        add_btn.pack(side='right')

        # Task list
        self.task_listbox = tk.Listbox(task_frame, font=('SimHei', 11),
                                       bg='#16213e', fg='#fff', selectbackground='#e94560',
                                       selectforeground='#fff', height=5)
        self.task_listbox.pack(fill='both', expand=True)
        self.task_listbox.bind('<<ListboxSelect>>', self.on_task_select)
        self.task_listbox.bind('<Delete>', self.delete_task)

        # Stats section
        stats_frame = tk.Frame(self.root, bg='#16213e', bd=1, relief='solid')
        stats_frame.pack(padx=20, pady=10, fill='x')

        tk.Label(stats_frame, text='📊 统计', font=('SimHei', 12, 'bold'),
                bg='#16213e', fg='#4ecca3').pack(pady=(10,5))

        stats_inner = tk.Frame(stats_frame, bg='#16213e')
        stats_inner.pack(pady=5)

        self.total_pomo_label = tk.Label(stats_inner, text='总番茄数: 0',
                                        font=('SimHei', 11), bg='#16213e', fg='#e94560')
        self.total_pomo_label.grid(row=0, column=0, padx=20)

        self.total_min_label = tk.Label(stats_inner, text='总分钟数: 0',
                                       font=('SimHei', 11), bg='#16213e', fg='#e94560')
        self.total_min_label.grid(row=0, column=1, padx=20)

        self.render_tasks()
        self.render_stats()

    def update_display(self):
        mins = self.time_left // 60
        secs = self.time_left % 60
        self.timer_label.config(text=f'{mins:02d}:{secs:02d}')
        self.root.title(f'{mins:02d}:{secs:02d} - 番茄钟')

    def start_timer(self):
        if self.is_running:
            return
        self.is_running = True
        self.start_btn.config(state='disabled', bg='#666')

        try:
            self.work_minutes = max(1, min(60, int(self.work_var.get()) or 25))
            self.break_minutes = max(1, min(30, int(self.break_var.get()) or 5))
        except:
            pass

        self.timer = threading.Thread(target=self.timer_countdown, daemon=True)
        self.timer.start()

    def timer_countdown(self):
        while self.time_left > 0 and self.is_running:
            self.root.after(1000, self.tick)
            import time
            time.sleep(1)

        if self.time_left <= 0:
            self.root.after(0, self.on_timer_complete)

    def tick(self):
        if self.is_running and self.time_left > 0:
            self.time_left -= 1
            self.update_display()

    def on_timer_complete(self):
        self.is_running = False
        self.start_btn.config(state='normal', bg='#e94560')

        if self.is_break:
            self.is_break = False
            self.time_left = self.work_minutes * 60
            self.status_label.config(text='专注时间')
            self.add_log('休息结束 🔄')
            self.show_notification('休息结束', '开始新的专注时间！')
        else:
            self.is_break = True
            self.time_left = self.break_minutes * 60
            self.status_label.config(text='休息时间', fg='#4ecca3')
            self.data['stats']['total_pomodoros'] += 1
            self.data['stats']['total_minutes'] += self.work_minutes
            self.add_log(f'完成 {self.work_minutes} 分钟专注 ✅')
            self.show_notification('番茄钟完成！', '恭喜！休息一下吧~')
            self.save_data()
            self.render_stats()

        self.update_display()

    def add_log(self, action):
        today = datetime.date.today().isoformat()
        now = datetime.datetime.now().strftime('%H:%M')

        if 'logs' not in self.data:
            self.data['logs'] = {}

        if today not in self.data['logs']:
            self.data['logs'][today] = []

        self.data['logs'][today].insert(0, {'time': now, 'action': action})
        if len(self.data['logs'][today]) > 50:
            self.data['logs'][today].pop()

    def show_notification(self, title, body):
        messagebox.showinfo(title, body)

    def pause_timer(self):
        if not self.is_running:
            return
        self.is_running = False
        self.start_btn.config(state='normal', bg='#e94560')
        self.start_btn.config(text='继续')

    def reset_timer(self):
        self.is_running = False
        self.is_break = False
        self.time_left = self.work_minutes * 60
        self.status_label.config(text='准备开始', fg='#aaa')
        self.start_btn.config(state='normal', bg='#e94560', text='开始')
        self.update_display()

    def add_task(self):
        text = self.task_entry.get().strip()
        if not text:
            return

        self.data['tasks'].append({'text': text, 'completed': False, 'pomodoros': 0})
        self.task_entry.delete(0, 'end')
        self.save_data()
        self.render_tasks()

    def render_tasks(self):
        self.task_listbox.delete(0, 'end')
        for i, task in enumerate(self.data['tasks']):
            prefix = '✓' if task['completed'] else '○'
            text = f'{prefix} {task["text"]}'
            self.task_listbox.insert('end', text)
            if task['completed']:
                self.task_listbox.itemconfig(i, fg='#666')

    def render_stats(self):
        self.total_pomo_label.config(text=f'总番茄数: {self.data["stats"]["total_pomodoros"]}')
        self.total_min_label.config(text=f'总分钟数: {self.data["stats"]["total_minutes"]}')

    def on_task_select(self, event):
        selection = self.task_listbox.curselection()
        if not selection:
            return

        self.selected_task_index = selection[0]
        task = self.data['tasks'][self.selected_task_index]

        if not task['completed']:
            task['completed'] = True
            task['pomodoros'] += 1
            self.save_data()
            self.render_tasks()

    def delete_task(self, event):
        selection = self.task_listbox.curselection()
        if selection:
            i = selection[0]
            del self.data['tasks'][i]
            self.save_data()
            self.render_tasks()

if __name__ == '__main__':
    root = tk.Tk()
    app = PomodoroApp(root)
    root.mainloop()