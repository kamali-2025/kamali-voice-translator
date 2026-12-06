import os, socket, subprocess, sys, time, webbrowser

folder = r"C:\Users\samka\Documents\PyVoiceTranslator"
pyw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")

def is_running(port=5050):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(("127.0.0.1", port)) == 0

if not is_running(5050):
    subprocess.Popen([pyw, os.path.join(folder, "translator_app.py")], cwd=folder, creationflags=0x08000000)
    for _ in range(30):
        if is_running(5050):
            break
        time.sleep(0.2)

url = "https://127.0.0.1:5050"
chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
if os.path.exists(chrome):
    subprocess.Popen([chrome, f"--app={url}"])
elif os.path.exists(edge):
    subprocess.Popen([edge, f"--app={url}"])
else:
    webbrowser.open(url)
