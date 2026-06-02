# -*- coding: utf-8 -*-
"""LINE 訊息備份系統 - 授權驗證模組"""
import os
import re

LICENSE_FILE = "license.dat"
CORRECT_PASSWORD = "yuang093"


def get_hw_fingerprint() -> str:
    """取本機硬體指紋（CPU + 主機板序號，SHA256 取前 32 字元）"""
    import hashlib, subprocess
    def run(cmd):
        try:
            return subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL, text=True).strip()
        except Exception:
            return ""
    cpu = run("wmic cpu get ProcessorId").split("\n")[-1]
    board = run("wmic baseboard get SerialNumber").split("\n")[-1]
    raw = f"{cpu}-{board}"
    return hashlib.sha256(raw.encode("utf-8", errors="ignore")).hexdigest()[:32]


def verify_license() -> bool:
    """授權驗證流程"""
    if os.path.exists(LICENSE_FILE):
        stored = ""
        with open(LICENSE_FILE, encoding="utf-8") as f:
            for line in f:
                if line.startswith("FINGERPRINT="):
                    stored = line.split("=", 1)[1].strip()
        if stored and stored == get_hw_fingerprint():
            return True
        return False
    return _ask_password()


def _ask_password() -> bool:
    """
    密碼驗證對話框（無法以正常方式關閉）。
    使用 CTkToplevel + 獨立的隱藏 root 執行 _want_close 迴圈，
    直到 submit() 成功後才退出。
    """
    import tkinter as tk
    import tkinter.font as tkfont
    import customtkinter as ctk
    from customtkinter import CTkLabel, CTkFrame, CTkButton, CTkToplevel

    result = [False]
    _want_close = [True]  # True = 不准關閉

    def try_close():
        """嘗試關閉：若已認證則關閉，否則無效"""
        if result[0]:
            _want_close[0] = False
            root.quit()

    def submit():
        pw = entry_var.get().strip()
        filtered = re.sub(r"[^a-zA-Z0-9]", "", pw)
        entry_var.set(filtered)
        if filtered == CORRECT_PASSWORD:
            fp = get_hw_fingerprint()
            with open(LICENSE_FILE, "w", encoding="utf-8") as f:
                f.write(f"FINGERPRINT={fp}\n")
            print(f"[License] 授權成功，指紋：{fp[:16]}")
            result[0] = True
            error_lbl.configure(text="✅ 驗證成功，請稍候...", text_color="#27ae60")
            win.after(300, lambda: root.quit())
        else:
            print(f"[License] 密碼錯誤")
            error_lbl.configure(text="密碼錯誤，請再試一次", text_color="#c0392b")

    # 隱藏 root（掌管訊息迴圈 + 阻擋所有關閉）
    root = tk.Tk()
    root.withdraw()
    root.protocol("WM_DELETE_WINDOW", lambda: None)
    root.attributes("-topmost", True)

    # CTk 對話框
    win = CTkToplevel(root)
    win.title("LINE 訊息備份系統 - 授權驗證")
    win.geometry("420x260")
    win.resizable(False, False)
    win.grab_set()
    win.protocol("WM_DELETE_WINDOW", lambda: None)
    win.attributes("-topmost", True)
    win.transient(root)

    CTkLabel(win, text="LINE 訊息備份系統",
             font=ctk.CTkFont(size=22, weight="bold")).pack(pady=(24, 8))
    CTkLabel(win, text="請輸入授權密碼啟動系統",
             font=ctk.CTkFont(size=12)).pack(pady=(0, 16))

    # Entry（只允許英數，show=*）
    entry_var = tk.StringVar(root)
    f = CTkFrame(win, fg_color="transparent")
    f.pack(pady=8)
    entry = tk.Entry(
        f, textvariable=entry_var,
        width=30, font=tkfont.Font(family="Courier", size=14),
        show="*", bd=2, relief="solid",
        highlightcolor="#27ae60",
        insertbackground="white",
    )
    entry.pack(ipady=6)
    # validatecommand：所有進入的字元都先過濾，拒絕非英數
    allow_cmd = (root.register(lambda P: re.sub(r"[^a-zA-Z0-9]", "", P) if P else ""), "%P")
    entry.config(validate="key", validatecommand=allow_cmd)
    entry.bind("<Return>", lambda e: submit())
    entry.focus_force()

    error_lbl = CTkLabel(win, text="", font=ctk.CTkFont(size=11))
    error_lbl.pack(pady=6)

    btn_frame = CTkFrame(win, fg_color="transparent")
    btn_frame.pack(pady=12)
    CTkButton(btn_frame, text="啟動", command=submit,
              width=160, height=36, fg_color=("#27ae60")).pack(side="left", padx=8)

    win.lift()
    root.mainloop()   # 這裡會 block，直到 root.quit() 才往下執行

    try:
        root.destroy()
    except Exception:
        pass

    return result[0]