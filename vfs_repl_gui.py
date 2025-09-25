"""
VFS Shell Emulator (Stage 1 - REPL)

Описание:
- Простой GUI-эмулятор оболочки UNIX-подобной ОС.
- Окно имеет заголовок с именем VFS.
- Ввод парсится простым разбиением по пробелам: command + args.
- Обрабатываются заглушечные команды: ls, cd (выводят своё имя и аргументы).
- Команда exit завершает приложение.
- Сообщает об ошибках: неизвестная команда, неверные аргументы.

Как запускать:
$ python vfs_repl_gui.py

Короткая демонстрация (пример интерактивной сессии):
> ls -la /home
ls called with args: ['-la', '/home']
> cd
Error: cd requires exactly one argument.
> cd /etc
cd called with args: ['/etc']
> unknowncmd arg1
Error: unknown command 'unknowncmd'
> exit
(приложение закрывается)

Пример коммита для репозитория (в корне проекта):
$ git add vfs_repl_gui.py
$ git commit -m "feat(vfs): add GUI REPL prototype with ls/cd stubs and exit command"

Дальнейшие шаги (за пределами этапа 1):
- Реализовать внутреннюю VFS-модель и реальные реализации команд.
- Поддержку пайпов, перенаправлений, парсинг кавычек, истории команд.
- Юнит-тесты и интеграционные тесты CLI.

"""

import tkinter as tk
from tkinter import scrolledtext
import sys

PROMPT = "vfs:$ "
WINDOW_TITLE = "VFS - Emulator"

class VFSREPLApp:
    def __init__(self, root):
        self.root = root
        root.title(WINDOW_TITLE)

        # Create a scrolled text widget to act as terminal output
        self.terminal = scrolledtext.ScrolledText(root, wrap=tk.WORD, state=tk.DISABLED, height=20, width=80)
        self.terminal.pack(padx=8, pady=(8,0), fill=tk.BOTH, expand=True)

        # Entry for input
        self.input_var = tk.StringVar()
        self.input_entry = tk.Entry(root, textvariable=self.input_var)
        self.input_entry.pack(fill=tk.X, padx=8, pady=8)
        self.input_entry.bind('<Return>', self.on_enter)
        self.input_entry.focus()

        # Initial prompt
        self.print_prompt()

        # Simple command history pointer
        self.history = []
        self.history_index = None
        self.input_entry.bind('<Up>', self.on_history_up)
        self.input_entry.bind('<Down>', self.on_history_down)

    def print(self, text):
        self.terminal.configure(state=tk.NORMAL)
        self.terminal.insert(tk.END, text + '\n')
        self.terminal.see(tk.END)
        self.terminal.configure(state=tk.DISABLED)

    def print_prompt(self):
        self.terminal.configure(state=tk.NORMAL)
        self.terminal.insert(tk.END, PROMPT)
        self.terminal.see(tk.END)
        self.terminal.configure(state=tk.DISABLED)

    def echo_input(self, text):
        # show the input after the prompt
        self.terminal.configure(state=tk.NORMAL)
        self.terminal.insert(tk.END, text + '\n')
        self.terminal.configure(state=tk.DISABLED)

    def on_enter(self, event=None):
        raw = self.input_var.get()
        # echo the command into the terminal (simulate terminal behavior)
        self.echo_input(raw)
        # save to history
        if raw.strip():
            self.history.append(raw)
        self.history_index = None
        self.input_var.set('')

        # Process command
        try:
            self.process_command(raw)
        except Exception as e:
            self.print(f"Error: {e}")

        # Print new prompt
        self.print_prompt()

    def on_history_up(self, event=None):
        if not self.history:
            return 'break'
        if self.history_index is None:
            self.history_index = len(self.history) - 1
        else:
            self.history_index = max(0, self.history_index - 1)
        self.input_var.set(self.history[self.history_index])
        return 'break'

    def on_history_down(self, event=None):
        if not self.history or self.history_index is None:
            return 'break'
        self.history_index = min(len(self.history) - 1, self.history_index + 1)
        self.input_var.set(self.history[self.history_index])
        return 'break'

    def simple_parse(self, raw_line):
        # Требование: простой парсер, разделяющий ввод на команду и аргументы по пробелам.
        # Используем str.split() — это не поддерживает кавычки намеренно.
        parts = raw_line.strip().split()
        if not parts:
            return None, []
        cmd = parts[0]
        args = parts[1:]
        return cmd, args

    def process_command(self, raw_line):
        cmd, args = self.simple_parse(raw_line)
        if cmd is None:
            return

        # Dispatch
        if cmd == 'ls':
            self.cmd_ls(args)
        elif cmd == 'cd':
            self.cmd_cd(args)
        elif cmd == 'exit':
            self.cmd_exit(args)
        else:
            self.print(f"Error: unknown command '{cmd}'")

    # -- command implementations (stubs) --
    def cmd_ls(self, args):
        # stub: выводит свое имя и аргументы
        self.print(f"ls called with args: {args}")

    def cmd_cd(self, args):
        # stub: требует ровно один аргумент — демонстрация обработки неверных аргументов
        if len(args) != 1:
            self.print("Error: cd requires exactly one argument.")
            return
        self.print(f"cd called with args: {args}")

    def cmd_exit(self, args):
        if args:
            self.print("Error: exit does not accept arguments.")
            return
        self.print("Exiting...")
        self.root.after(200, self.root.destroy)


if __name__ == '__main__':
    root = tk.Tk()
    app = VFSREPLApp(root)
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("Interrupted", file=sys.stderr)
        try:
            root.destroy()
        except Exception:
            pass
