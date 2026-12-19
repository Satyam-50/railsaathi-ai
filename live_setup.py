"""Windows desktop sign-in. No credentials are accepted by the HTTP server."""
import queue
import threading
import tkinter as tk
import webbrowser
from tkinter import messagebox

from backend.providers import feeds
from start_local import connect_railradar, listen, local_environment, probe
from windows_vault import WindowsVault

NAVY, TEAL, INK, MUTED = "#112e3e", "#006c61", "#152f3e", "#476172"
MASK = "\u2022"
VAULT_ERROR = ("Windows Credential Manager is unavailable here. Open Start-RailSaathi-Live.cmd "
               "from File Explorer to save, or continue for this session only.")


def verify(token):
    """Return only display-safe text. Never pass exception payloads to the GUI."""
    try:
        connect_railradar(token)
    except feeds.RailAccessError as error:
        return str(error)  # Fixed messages defined by the adapter.
    except ValueError:
        return "Paste just the key, without spaces or the word Bearer."
    except Exception:
        return "RailRadar could not verify the train lookup. Check your internet connection and try again."
    return ""


class Setup:
    def __init__(self, root, vault, port=8080, open_browser=True):
        self.root, self.vault = root, vault
        self.port, self.open_browser = port, open_browser
        self.server = None
        self.busy = False
        self.has_saved = False
        self.replies = queue.SimpleQueue()
        root.title("RailSaathi AI  |  RailRadar")
        root.configure(bg="white")
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.option_add("*Font", "{Segoe UI} 10")
        root.report_callback_exception = self.unexpected
        top = tk.Frame(root, bg=NAVY, padx=26, pady=17)
        top.pack(fill="x")
        tk.Label(top, text="RailSaathi AI     /     RAILRADAR", fg="#9ce5d1", bg=NAVY,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.head = tk.Label(top, text="Connect your railway account", fg="white", bg=NAVY,
                             font=("Segoe UI", 17, "bold"))
        self.head.pack(anchor="w", pady=(4, 0))
        self.body = tk.Frame(root, bg="white", padx=26, pady=20)
        self.body.pack(fill="both", expand=True)
        self.form = tk.Frame(self.body, bg="white")
        self.form.pack(fill="x")
        self.label(self.form, "RailRadar API key", bold=True)
        line = tk.Frame(self.form, bg="white")
        line.pack(fill="x", pady=(6, 8))
        self.entry = tk.Entry(line, width=30, show=MASK, exportselection=False, relief="flat",
                              font=("Segoe UI", 12), fg=INK, highlightthickness=2,
                              highlightcolor=TEAL, highlightbackground="#b5c8ce")
        self.entry.pack(side="left", fill="x", expand=True, ipady=6)
        self.toggle = self.button(line, "Show", self.reveal)
        self.toggle.pack(side="left", padx=(6, 0))
        self.entry.bind("<Control-v>", self.paste)
        self.entry.bind("<Control-V>", self.paste)
        self.entry.bind("<Return>", lambda e: self.submit())
        self.entry.bind("<FocusOut>", lambda e: self.mask() if e.widget == self.entry else None)
        self.entry.bind("<<Copy>>", lambda e: "break")
        self.entry.bind("<<Cut>>", lambda e: "break")
        root.bind("<Unmap>", lambda e: self.mask())
        self.label(self.form, "Press Ctrl+V to paste. We check a train lookup over HTTPS before saving "
                   "to Windows Credential Manager for this Windows user.", color=MUTED)
        self.notice = self.label(self.body, "", color=TEAL)
        self.notice.pack_configure(pady=(12, 10))
        self.primary = self.button(self.body, "Save and Verify", self.submit, primary=True)
        self.primary.pack(fill="x")
        self.other = tk.Frame(self.body, bg="white")
        self.other.pack(fill="x", pady=(10, 0))
        self.retry = self.button(self.other, "Retry saved key", self.use_saved)
        self.remove = self.button(self.other, "Forget saved key", self.forget)
        self.stop = self.button(self.other, "Stop and change key", self.change)
        self.entry.focus_set()
        root.after(50, self.use_saved)

    @staticmethod
    def label(parent, text, color=INK, bold=False):
        widget = tk.Label(parent, text=text, fg=color, bg="white", justify="left",
                          anchor="w", wraplength=414, font=("Segoe UI", 10, "bold" if bold else "normal"))
        widget.pack(fill="x")
        return widget

    @staticmethod
    def button(parent, title, action, primary=False):
        return tk.Button(parent, text=title, command=action, relief="flat", cursor="hand2",
                         font=("Segoe UI", 10, "bold"), padx=12, pady=7,
                         bg=TEAL if primary else "#eaf2f3", fg="white" if primary else INK,
                         activebackground=NAVY, activeforeground="white")

    def mask(self):
        self.entry.configure(show=MASK)
        self.toggle.configure(text="Show")

    def reveal(self):
        if self.entry.cget("show"):
            self.entry.configure(show="")
            self.toggle.configure(text="Hide")
            self.entry.focus_set()
        else:
            self.mask()

    def paste(self, event):
        if not self.busy:
            try:
                value = self.root.clipboard_get().strip()
            except tk.TclError:
                self.error("Copy the key as plain text and try again.")
            else:
                self.mask()
                self.entry.delete(0, "end")
                self.entry.insert(0, value)
                self.notice.configure(text="Pasted. Select Save and Verify." if self.vault else
                                      "Pasted. Using this session only.", fg=TEAL)
        return "break"

    def error(self, message):
        self.notice.configure(text=message, fg="#9c361d")

    def unexpected(self, *_):
        self.mask()
        self.error("Something went wrong. Close this window and open the live launcher again.")

    def restricted(self):
        self.vault = None
        self.primary.configure(text="Verify for this session")
        self.retry.pack_forget()
        self.remove.pack_forget()
        self.error(VAULT_ERROR)

    def use_saved(self):
        if self.busy or self.server:
            return
        try:
            saved = self.vault.read()
        except (OSError, ValueError):
            self.restricted()
            return
        self.has_saved = bool(saved)
        if saved:
            self.retry.pack(side="left")
            self.remove.pack(side="right")
            self.submit(saved)

    def forget(self):
        if not messagebox.askyesno("Forget RailRadar key?", "Remove the saved key from this Windows account?",
                                   parent=self.root):
            return
        try:
            self.vault.forget()
        except OSError:
            self.error("Windows could not remove the key. Check Credential Manager.")
            return
        self.has_saved = False
        self.retry.pack_forget()
        self.remove.pack_forget()
        self.notice.configure(text="Saved key removed.", fg=TEAL)

    def controls(self, busy):
        self.busy = busy
        for control in (self.primary, self.toggle, self.entry, self.retry, self.remove):
            control.configure(state="disabled" if busy else "normal")

    def submit(self, saved=None):
        if self.busy or self.server:
            return
        self.mask()
        token = saved or self.entry.get().strip()
        if not token:
            self.error("Paste a RailRadar API key first.")
            self.entry.focus_set()
            return
        self.controls(True)
        self.notice.configure(text="Checking RailRadar train search…", fg=TEAL)

        def work():
            self.replies.put(verify(token))

        threading.Thread(target=work, daemon=True).start()
        self.root.after(60, self.finish, bool(saved))

    def finish(self, from_vault):
        try:
            message = self.replies.get_nowait()
        except queue.Empty:
            self.root.after(60, self.finish, from_vault)
            return
        self.controls(False)
        if message:
            self.error(message)
            self.entry.focus_set()
            self.entry.selection_range(0, "end")
            return
        if not from_vault and self.vault:
            try:
                self.vault.save(self.entry.get().strip())
                self.has_saved = True
            except OSError:
                local_environment()
                self.restricted()
                return
        self.entry.delete(0, "end")
        try:
            self.server = listen(self.port)
            self.base = f"http://127.0.0.1:{self.server.server_port}"
            threading.Thread(target=self.server.serve_forever, daemon=True).start()
            probe(self.base)
        except Exception:
            self.shutdown()
            self.error("Key verified. Local startup failed. Check the frontend build and reopen the launcher.")
            return
        self.form.pack_forget()
        self.retry.pack_forget()
        self.remove.pack_forget()
        self.head.configure(text="RailRadar connected")
        storage = "Saved in Windows Credential Manager." if self.vault else "Session only. No key saved."
        self.notice.configure(text=f"Train lookup verified. {storage}\n\n{self.base}\n"
                              "Keep this window open. Closing it stops RailSaathi.", fg=TEAL)
        self.primary.configure(text="Open RailSaathi", command=self.open)
        self.stop.pack(side="left")
        if self.open_browser:
            self.open()

    def open(self):
        if not webbrowser.open(self.base):
            self.error("Browser could not open. Visit " + self.base + " and keep this window open.")

    def shutdown(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.server = None
        local_environment()

    def change(self):
        self.shutdown()
        self.stop.pack_forget()
        self.form.pack(fill="x", before=self.notice)
        self.head.configure(text="Change RailRadar key")
        self.notice.configure(text="The local app is stopped.", fg=TEAL)
        self.primary.configure(text="Save and Verify" if self.vault else "Verify for this session",
                               command=self.submit)
        if self.has_saved and self.vault:
            self.retry.pack(side="left")
            self.remove.pack(side="right")
        self.entry.focus_set()

    def close(self):
        self.shutdown()
        self.root.destroy()


def launch(port=8080, open_browser=True):
    root = tk.Tk()
    Setup(root, WindowsVault(), port, open_browser)
    root.update_idletasks()
    w = max(480, root.winfo_reqwidth())
    root.minsize(w, 360)
    root.geometry(f"+{max(0, (root.winfo_screenwidth()-w)//2)}+{max(0, (root.winfo_screenheight()-420)//2)}")
    root.mainloop()
