import requests
import tkinter as tk
from tkinter import scrolledtext
import threading
import time
from datetime import datetime

class AttackApp:
    def __init__(self, win):
        self.win = win
        self.win.title('Network Tool')
        self.win.geometry('600x600')
        self.win.configure(bg='#2c2c2c')
        
        self.is_attacking = False
        self.stop_flag = False
        
        self.setup_ui()
        
    def setup_ui(self):
        # ورودی URL
        tk.Label(self.win, text='Enter URL:', fg='white', bg='#2c2c2c', 
                font=('Arial', 12, 'bold')).pack(pady=(20,5))
        
        self.url_entry = tk.Entry(self.win, width=50, font=('Arial', 11), 
                                  bg='#3c3c3c', fg='white', insertbackground='white')
        self.url_entry.pack(pady=5, padx=20, fill='x')
        self.url_entry.insert(0, 'http://')
        
        # تنظیم تعداد درخواست‌ها
        tk.Label(self.win, text='Number of Requests:', fg='white', bg='#2c2c2c',
                font=('Arial', 10)).pack(pady=(10,0))
        
        self.request_count = tk.IntVar(value=100)
        request_spin = tk.Spinbox(self.win, from_=1, to=1000, 
                                  textvariable=self.request_count, width=20,
                                  bg='#3c3c3c', fg='white')
        request_spin.pack(pady=5)
        
        # دکمه‌ها
        button_frame = tk.Frame(self.win, bg='#2c2c2c')
        button_frame.pack(pady=20)
        
        self.start_btn = tk.Button(button_frame, text='START', command=self.start_attack,
                                   bg='#4caf50', fg='white', font=('Arial', 11, 'bold'),
                                   padx=20, pady=8)
        self.start_btn.pack(side='left', padx=10)
        
        self.stop_btn = tk.Button(button_frame, text='STOP', command=self.stop_attack,
                                  bg='#f44336', fg='white', font=('Arial', 11, 'bold'),
                                  padx=20, pady=8, state='disabled')
        self.stop_btn.pack(side='left', padx=10)
        
        self.clear_btn = tk.Button(button_frame, text='CLEAR', command=self.clear_log,
                                   bg='#2196f3', fg='white', font=('Arial', 11, 'bold'),
                                   padx=20, pady=8)
        self.clear_btn.pack(side='left', padx=10)
        
        # نمایش وضعیت
        self.status_label = tk.Label(self.win, text='Status: Ready', 
                                     fg='#4caf50', bg='#2c2c2c',
                                     font=('Arial', 10, 'bold'))
        self.status_label.pack(pady=10)
        
        # لاگ نمایشی
        tk.Label(self.win, text='Log:', fg='white', bg='#2c2c2c',
                font=('Arial', 10, 'bold')).pack(anchor='w', padx=20)
        
        self.log_text = scrolledtext.ScrolledText(self.win, height=20, 
                                                  bg='#1e1e1e', fg='#00ff00',
                                                  font=('Consolas', 9))
        self.log_text.pack(pady=5, padx=20, fill='both', expand=True)
        
    def log(self, message, color='#00ff00'):
        timestamp = datetime.now().strftime('%H:%M:%S')
        self.win.after(0, lambda: self._insert_log(f'[{timestamp}] {message}\n', color))
        
    def _insert_log(self, message, color):
        self.log_text.insert(tk.END, message)
        self.log_text.see(tk.END)
        
    def clear_log(self):
        self.log_text.delete(1.0, tk.END)
        
    def start_attack(self):
        url = self.url_entry.get().strip()
        
        if not url or url == 'http://':
            self.log('ERROR: Please enter a valid URL!', '#ff4444')
            return
            
        if not url.startswith(('http://', 'https://')):
            url = 'http://' + url
            
        self.is_attacking = True
        self.stop_flag = False
        
        self.start_btn.config(state='disabled', bg='#757575')
        self.stop_btn.config(state='normal', bg='#f44336')
        self.status_label.config(text='Status: Running...', fg='#ff9800')
        
        # اجرا در ترد جداگانه
        thread = threading.Thread(target=self.attack, args=(url,), daemon=True)
        thread.start()
        
    def stop_attack(self):
        self.stop_flag = True
        self.log('Stopping attack...', '#ff9800')
        
    def attack(self, url):
        total = self.request_count.get()
        success = 0
        failed = 0
        
        self.log(f'Target: {url}')
        self.log(f'Total requests: {total}')
        self.log('-' * 40)
        
        for i in range(total):
            if self.stop_flag:
                self.log('Attack stopped by user!', '#ff9800')
                break
                
            try:
                start = time.time()
                r = requests.get(url, timeout=5)
                elapsed = (time.time() - start) * 1000
                
                success += 1
                status = r.status_code
                color = '#00ff00' if status == 200 else '#ffff00'
                self.log(f'[{i+1}] Status: {status} - Time: {elapsed:.0f}ms', color)
                
            except requests.exceptions.Timeout:
                failed += 1
                self.log(f'[{i+1}] TIMEOUT', '#ff4444')
            except requests.exceptions.ConnectionError:
                failed += 1
                self.log(f'[{i+1}] CONNECTION ERROR', '#ff4444')
            except Exception as e:
                failed += 1
                self.log(f'[{i+1}] ERROR: {str(e)[:40]}', '#ff4444')
            
            if i < total - 1 and not self.stop_flag:
                time.sleep(0.1)  # تاخیر 0.1 ثانیه
        
        # نمایش خلاصه
        self.log('=' * 40, '#ff9800')
        self.log(f'COMPLETED: {success+failed} requests', '#ff9800')
        self.log(f'Successful: {success}', '#4caf50')
        self.log(f'Failed: {failed}', '#ff4444')
        if success+failed > 0:
            self.log(f'Success rate: {(success/(success+failed))*100:.1f}%', '#2196f3')
        self.log('=' * 40, '#ff9800')
        
        # بازنشانی دکمه‌ها
        self.win.after(0, self.reset_buttons)
        
    def reset_buttons(self):
        self.is_attacking = False
        self.start_btn.config(state='normal', bg='#4caf50')
        self.stop_btn.config(state='disabled', bg='#757575')
        self.status_label.config(text='Status: Ready', fg='#4caf50')

# اجرا
root = tk.Tk()
app = AttackApp(root)

# هشدار
warning = tk.Toplevel(root)
warning.title('Warning')
warning.geometry('450x200')
warning.configure(bg='#2c2c2c')

tk.Label(warning, text='⚠️ LEGAL NOTICE ⚠️', 
         fg='#ff4444', bg='#2c2c2c',
         font=('Arial', 14, 'bold')).pack(pady=15)

tk.Label(warning, text='Use this tool ONLY on your own servers\n'
                      'or systems you have permission to test.\n\n'
                      'Unauthorized use is ILLEGAL!', 
         fg='white', bg='#2c2c2c',
         justify='center').pack(pady=10)

tk.Button(warning, text='I Understand', command=warning.destroy,
         bg='#4caf50', fg='white', padx=20).pack(pady=15)

root.mainloop()