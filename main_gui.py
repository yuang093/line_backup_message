# -*- coding: utf-8 -*-
"""
LINE Notification Monitor - 桌面應用程式
使用 CustomTkinter 建構一站式管理介面
"""
import os
import sys
import webbrowser
import threading
import subprocess
from datetime import datetime
from dotenv import load_dotenv

import customtkinter as ctk
from customtkinter import CTk, CTkButton, CTkLabel, CTkFrame, CTkToplevel, CTkScrollableFrame
from customtkinter import CTkSwitch, CTkTextbox

import database
import listener
import telegram_notifier
import _license

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

# ====== 全域狀態 ====== #
_debug_mode = False
_showing_activity_log = False  # 預設為關閉，節省畫面空間
_activity_log_lines = []
_activity_lock = threading.Lock()


def add_to_activity_log(sender: str, content: str):
    """新的 LINE 訊息到达时 Callback"""
    global _showing_activity_log, _activity_log_lines
    ts = datetime.now().strftime("%H:%M:%S")
    with _activity_lock:
        _activity_log_lines.append((ts, sender, content))
        if len(_activity_log_lines) > 50:
            _activity_log_lines.pop(0)
    if hasattr(add_to_activity_log, '_callback'):
        try:
            add_to_activity_log._callback()
        except Exception:
            pass


# ====== 上半部框架（固定顯示）====== #
class LINEBackupApp(CTk):
    def __init__(self):
        super().__init__()

        self.title("LINE 訊息備份系統")
        self.geometry("760x580")
        self.minsize(760, 400)
        self.resizable(True, True)

        self._monitor_running = False
        self._flask_port = int(os.getenv("FLASK_PORT", "3333"))
        self._db_path = database.get_db_path()
        self._db_dir = os.path.dirname(self._db_path)
        self._refresh_after = None

        self._build_ui()
        self._switch_show_log.deselect()  # 預設為關閉

    def _build_ui(self):
        def center(parent):
            f = CTkFrame(parent)
            f.pack(anchor="center", pady=4)
            return f

        hdr = CTkFrame(self, fg_color=("#1a3a5c"), corner_radius=0)
        hdr.pack(fill="x")
        CTkLabel(hdr, text="LINE 訊息備份系統",
                 font=ctk.CTkFont(size=16, weight="bold"),
                 text_color="white").pack(padx=20, pady=(10, 2))
        CTkLabel(hdr, text="Notifications · SQLite · Telegram Forward",
                 font=ctk.CTkFont(size=8),
                 text_color=("#aaa")).pack(padx=20, pady=(0, 8))

        row1 = center(self)
        for label, key in [("監控", "status"), ("今日", "today_msg"),
                           ("總計", "total_msg"), ("最後", "last_msg"),
                           ("TG", "tg")]:
            cell = CTkFrame(row1, fg_color=("#1a3a5c"), corner_radius=6, width=100, height=70)
            cell.pack(side="left", padx=6, pady=4)
            cell.pack_propagate(False)
            CTkLabel(cell, text=label, font=ctk.CTkFont(size=14, weight="bold"),
                     text_color=("#ddd")).pack(pady=(8, 0))
            lbl = CTkLabel(cell, text="-", font=ctk.CTkFont(size=22, weight="bold"),
                           text_color=("#ffffff"))
            lbl.pack(pady=(0, 8))
            setattr(self, f"_{key}", lbl)

        def center_row(parent):
            """將子元件水平置中"""
            f = CTkFrame(parent)
            f.pack(anchor="center", pady=4)
            return f

        btn_row = center(self)
        self._btn_start = CTkButton(btn_row, text="▶ 開始監控",
            command=self._on_start, width=140, height=36,
            fg_color=("#27ae60"), hover_color=("#219a52"),
            font=ctk.CTkFont(size=13))
        self._btn_start.pack(side="left", padx=6)
        self._btn_stop = CTkButton(btn_row, text="■ 停止監控",
            command=self._on_stop, width=140, height=36,
            fg_color=("#c0392b"), hover_color=("#a93226"),
            font=ctk.CTkFont(size=13), state="disabled")
        self._btn_stop.pack(side="left", padx=6)

        btn_row2 = center(self)
        CTkButton(btn_row2, text="🌐 開啟網頁",
            command=self._on_web, width=140, height=36,
            fg_color=("#1a3a5c"), font=ctk.CTkFont(size=13)).pack(side="left", padx=6)
        CTkButton(btn_row2, text="📱 測試 Telegram",
            command=self._on_test_tg, width=140, height=36,
            fg_color=("#27ae60"), hover_color=("#219a52"),
            font=ctk.CTkFont(size=13)).pack(side="left", padx=6)
        CTkButton(btn_row2, text="✕ 結束程式",
            command=self._on_close, width=130, height=36,
            fg_color=("#888"), font=ctk.CTkFont(size=13)).pack(side="left", padx=6)

        sw_row = center(self)
        self._switch_show_log = CTkSwitch(sw_row, text="顯示 Activity Log",
            command=self._on_toggle_log, onvalue="1", offvalue="0")
        self._switch_show_log.pack(anchor="center")

        self._log_frame = CTkFrame(self, corner_radius=8)
        self._log_scroll = CTkScrollableFrame(self._log_frame, corner_radius=8,
            fg_color=("#f8f9fa"))
        self._log_scroll.pack(fill="both", expand=True, padx=10, pady=10)
        self._log_text = CTkTextbox(self._log_scroll, corner_radius=0,
            font=ctk.CTkFont(size=11), text_color=("#222"),
            fg_color=("#fafafa"), state="disabled")
        self._log_text.pack(fill="both", expand=True)
        self._log_frame.pack_forget()  # 預設隱藏，開關打開才顯示

    def _on_toggle_log(self):
        global _showing_activity_log
        if self._switch_show_log.get() == "1":
            _showing_activity_log = True
            self._log_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10), ipady=4)
        else:
            _showing_activity_log = False
            self._log_frame.pack_forget()

    def _update_activity_log(self):
        if not self.winfo_exists():
            return
        with _activity_lock:
            lines = list(_activity_log_lines)
        self._log_text.configure(state="normal")
        self._log_text.delete("1.0", "end")
        for ts, sender, content in lines:
            self._log_text.insert("end", f"[{ts}] {sender}：{content[:60]}\n")
        self._log_text.see("end")
        self._log_text.configure(state="disabled")

    def _refresh(self):
        if not self.winfo_exists():
            return
        try:
            today = database.get_today_count()
            total = database.get_message_count()
            last = database.get_last_message()

            status_txt = "執行中" if self._monitor_running else "已停止"
            self._status.configure(text=status_txt)
            self._status.configure(text_color=("#27ae60" if self._monitor_running else "#c0392b"))
            self._today_msg.configure(text=str(today))
            self._total_msg.configure(text=str(total))
            self._tg.configure(text="正常" if telegram_notifier.is_configured() else "未設定")

            if last and last.get("timestamp"):
                ts_str = str(last["timestamp"])
                time_part = ts_str.split(" ")[1] if " " in ts_str else ts_str
                self._last_msg.configure(text=time_part)
                print(f"[UI] _refresh OK: 今日={today} 總計={total} time={time_part}")
            else:
                self._last_msg.configure(text="--")
                print(f"[UI] _refresh: last=None")
        except Exception as e:
            print(f"[UI] _refresh 錯誤：{e}")
            import traceback; traceback.print_exc()

        if _showing_activity_log:
            self._update_activity_log()

        self._refresh_after = self.after(2000, self._refresh)

    def _on_start(self):
        if self._monitor_running:
            return
        self._monitor_running = True

        def on_msg(sender, content, timestamp):
            add_to_activity_log(sender, content)

        def on_debug(msg):
            print(msg)

        listener.start(debug=_debug_mode, callback=on_msg, debug_callback=on_debug)
        self._btn_start.configure(state="disabled")
        self._btn_stop.configure(state="normal")

    def _on_stop(self):
        if not self._monitor_running:
            return
        listener.stop()
        self._monitor_running = False
        self._btn_start.configure(state="normal")
        self._btn_stop.configure(state="disabled")
        d = CTkToplevel(self)
        d.title("監控已停止")
        d.geometry("320x100")
        d.transient(self)
        CTkLabel(d, text="監控已停止", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=16)
        CTkLabel(d, text="若要恢復，請再按一次「開始監控」", text_color=("#888")).pack()
        CTkButton(d, text="確定", command=d.destroy, width=120).pack(pady=8)
        d.lift()

    def _on_web(self):
        webbrowser.open(f"http://127.0.0.1:{self._flask_port}")

    def _on_test_tg(self):
        success, msg = telegram_notifier.test_and_report()
        color = "#27ae60" if success else "#c0392b"
        self._tg.configure(text=msg[:20], text_color=color)
        self._log_text.configure(state="normal")
        tag = "✅ " if success else "❌ "
        self._log_text.insert("end", f"[{datetime.now().strftime('%H:%M:%S')}] {tag}{msg}\n")
        self._log_text.see("end")
        self._log_text.configure(state="disabled")

    def _on_close(self):
        if self._monitor_running:
            listener.stop()
        if hasattr(self, '_refresh_after'):
            self.after_cancel(self._refresh_after)
        self.destroy()
        sys.exit(0)

    def start_refresh(self):
        self._refresh()


def main():
    load_dotenv()

    # 授權驗證（失敗直接結束）
    if not _license.verify_license():
        err = CTkToplevel()
        err.title("授權驗證失敗")
        err.geometry("360x130")
        err.resizable(False, False)
        CTkLabel(err, text="授權驗證失敗",
                 font=ctk.CTkFont(size=14, weight="bold")).pack(pady=18)
        CTkLabel(err,
                 text="此裝置未經授權，或程式已被複製至其他電腦。\n請聯絡開發者取得授權。",
                 font=ctk.CTkFont(size=11)).pack()
        err.lift()
        err.wait_window()
        sys.exit(0)

    database.init_database()
    app = LINEBackupApp()

    def gui_refresh():
        try:
            if app.winfo_exists():
                app._update_activity_log()
        except Exception:
            pass
    add_to_activity_log._callback = gui_refresh

    app.start_refresh()
    app.mainloop()


if __name__ == "__main__":
    main()
