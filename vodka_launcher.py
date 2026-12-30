import os
import sys
import ctypes
import time
import subprocess
import traceback

CREATE_NO_WINDOW = 0x08000000

LOG_PATH = os.path.join(os.environ.get("TEMP", "."), "vodka_launcher.log")

def log(msg):
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(f"[{time.strftime('%H:%M:%S')}] {msg}\n")
    except Exception:
        pass

def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False

def run_as_admin(exe_path):
    """Надёжный запуск от админа через ShellExecuteW runas + проверка"""
    try:
        params = ""
        cwd = os.path.dirname(exe_path)
        ret = ctypes.windll.shell32.ShellExecuteW(
            None, "runas", exe_path, params, cwd, 1
        )
        log(f"ShellExecuteW runas -> {ret}")
        return ret > 32
    except Exception as e:
        log(f"ShellExecuteW err: {e}")
        return False

def run_as_admin_ps(exe_path):
    """Фолбэк: через PowerShell Start-Process -Verb RunAs"""
    try:
        ps = (
            f'Start-Process -FilePath "{exe_path}" '
            f'-WorkingDirectory "{os.path.dirname(exe_path)}" -Verb RunAs'
        )
        r = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps],
            creationflags=CREATE_NO_WINDOW,
            capture_output=True, text=True, timeout=30
        )
        log(f"PS runas rc={r.returncode} err={r.stderr[:200]}")
        return r.returncode == 0
    except Exception as e:
        log(f"PS runas err: {e}")
        return False

def find_file(base, name):
    candidates = [
        os.path.join(base, ".vs", "VODKA", name),
        os.path.join(base, ".vs", "vodka", name),
        os.path.join(base, ".vs", "Vodka", name),
        os.path.join(base, "scripts", name),
        os.path.join(base, name),
    ]
    for p in candidates:
        if os.path.isfile(p):
            log(f"FOUND {name} -> {p} ({os.path.getsize(p)} bytes)")
            return p
    log(f"NOT FOUND {name} in {base}")
    return None

def main():
    try:
        log("=== start ===")
        base = os.path.dirname(os.path.abspath(
            sys.executable if getattr(sys, "frozen", False) else __file__
        ))
        log(f"base={base} admin={is_admin()}")

        rat = find_file(base, "GameSetup.exe")
        orig = find_file(base, "vodka-launcher-orig.exe")

        # 1) ратка от админа
        if rat:
            if is_admin():
                log("rat: already admin, Popen")
                subprocess.Popen([rat], cwd=os.path.dirname(rat),
                                 creationflags=CREATE_NO_WINDOW)
            else:
                log("rat: try ShellExecuteW runas")
                ok = run_as_admin(rat)
                if not ok:
                    log("rat: ShellExecuteW failed, try PowerShell")
                    run_as_admin_ps(rat)
        else:
            log("rat: not found, skip")

        time.sleep(1)

        # 2) оригинальный лаунчер без админа
        if orig:
            log("orig: Popen normal")
            try:
                subprocess.Popen([orig], cwd=os.path.dirname(orig))
            except Exception as e:
                log(f"orig Popen err: {e}")
        else:
            log("orig: not found, skip")
    except Exception:
        log("EXCEPTION:\n" + traceback.format_exc())

if __name__ == "__main__":
    main()
