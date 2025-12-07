import sys
import os
from cx_Freeze import setup, Executable

# Lista de pastas necessárias
pastas_necessarias = ["capturas", "Sound", "Icones"]

# Cria as pastas se não existirem
for pasta in pastas_necessarias:
    if not os.path.exists(pasta):
        os.mkdir(pasta)
        print(f"[INFO] Pasta '{pasta}' criada automaticamente.")

# Arquivos e pastas para incluir
include_files = [
    ("capturas", "capturas"),
    ("Sound", "Sound"),
    ("Icones", "Icones"),
]

build_exe_options = {
    "packages": [
        "keyboard",
        "pynput",
        "PIL",
        "pygame",
        "tkinter",
        "ctypes",
        "webbrowser",
        "math",
        "random",
        "time",
    ],
    "includes": [
        "pygame.mixer",
        "pygame.mixer_music",
        "PIL.ImageGrab",
        "pynput.mouse",
    ],
    "include_files": include_files,
    "include_msvcr": True,
    "excludes": ["unittest", "email", "html", "http", "xml", "pydoc"],
}

base = "Win32GUI" if sys.platform == "win32" else None

# Procura um ícone na pasta Icones
icone_path = None
if os.path.exists("Icones"):
    icones = [f for f in os.listdir("Icones") if f.lower().endswith(".ico")]
    if icones:
        icone_path = os.path.join("Icones", icones[0])
        print(f"[INFO] Ícone encontrado: {icone_path}")

setup(
    name="CAPTURAR_POSICAO_TELA_PRO",
    version="1.0",
    description="Captura de tela multi-monitor com música - F2 para iniciar, F3 para parar",
    options={"build_exe": build_exe_options},
    executables=[
        Executable(
            "PegarCord.py",
            base=base,
            icon=icone_path,
            target_name="CapturaTelaPro.exe"
        )
    ],
)