import os
import time
import keyboard
from PIL import ImageGrab
from pynput import mouse
import tkinter as tk
from tkinter import ttk
import webbrowser
import ctypes
import random
import math
import pygame



# CRIAR PASTAS AUTOAMTICAMENTE CASO NÃO EXISTA
# Criar pastas necessárias automaticamente
pastas_necessarias = ["capturas", "Sound", "Icones", "PosSalvas"]
for pasta in pastas_necessarias:
    if not os.path.exists(pasta):
        os.mkdir(pasta)
        print(f"[INFO] Pasta '{pasta}' criada automaticamente.")

# Lista de músicas
lista_musicas = []
musica_atual_index = 0

def carregar_lista_musicas():
    global lista_musicas
    pasta = "Sound"
    if not os.path.exists(pasta):
        os.mkdir(pasta)
    lista_musicas = [
        f for f in os.listdir(pasta)
        if f.lower().endswith(('.mp3', '.wav', '.ogg'))
    ]
    print(f"[AUDIO] {len(lista_musicas)} música(s) encontrada(s)")
    return lista_musicas

def iniciar_som():
    global musica_atual_index
    carregar_lista_musicas()
    
    if not lista_musicas:
        print("[ERRO] Nenhum arquivo de áudio encontrado na pasta Sound")
        return
    
    pygame.mixer.init()
    tocar_musica_atual()

def tocar_musica_atual():
    global musica_atual_index
    if not lista_musicas:
        return
    
    caminho = os.path.join("Sound", lista_musicas[musica_atual_index])
    pygame.mixer.music.load(caminho)
    pygame.mixer.music.set_volume(volume_atual)
    pygame.mixer.music.play(-1)
    
    # Atualizar label do nome da música
    atualizar_nome_musica()
    print(f"[AUDIO] Tocando: {lista_musicas[musica_atual_index]}")

def atualizar_nome_musica():
    if lista_musicas and 'music_name_label' in globals():
        nome = lista_musicas[musica_atual_index]
        # Remover extensão e limitar tamanho
        nome_limpo = os.path.splitext(nome)[0]
        if len(nome_limpo) > 25:
            nome_limpo = nome_limpo[:22] + "..."
        music_name_label.config(text=f"♪ {nome_limpo}")

def proxima_musica():
    global musica_atual_index, audio_pausado
    if not lista_musicas:
        return
    musica_atual_index = (musica_atual_index + 1) % len(lista_musicas)
    tocar_musica_atual()
    audio_pausado = False
    btn_play_pause.set_playing(True)

def musica_anterior():
    global musica_atual_index, audio_pausado
    if not lista_musicas:
        return
    musica_atual_index = (musica_atual_index - 1) % len(lista_musicas)
    tocar_musica_atual()
    audio_pausado = False
    btn_play_pause.set_playing(True)

def escolher_icone_aleatorio():
    pasta_icones = "Icones"
    if not os.path.exists(pasta_icones):
        os.mkdir(pasta_icones)
    arquivos_ico = [
        f"{pasta_icones}/{arquivo}"
        for arquivo in os.listdir(pasta_icones)
        if arquivo.lower().endswith(".ico")
    ]
    if not arquivos_ico:
        print("[AVISO] Nenhum ícone .ico encontrado na pasta 'Icones'.")
        return None
    return random.choice(arquivos_ico)


icone_escolhido = escolher_icone_aleatorio()

# Habilitar DPI awareness
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

# Estado global
ativo = False
selecionando = False
x1 = y1 = x2 = y2 = 0

# Variáveis para última seleção capturada
ultima_selecao = {
    'x1': None,
    'y1': None,
    'x2': None,
    'y2': None,
    'largura': None,
    'altura': None
}

# Estado do áudio
audio_pausado = False
volume_atual = 0.5

if not os.path.exists("capturas"):
    os.mkdir("capturas")


def get_virtual_screen_geometry():
    user32 = ctypes.windll.user32
    x = user32.GetSystemMetrics(76)
    y = user32.GetSystemMetrics(77)
    width = user32.GetSystemMetrics(78)
    height = user32.GetSystemMetrics(79)
    return x, y, width, height


# ======================================================
# FUNÇÃO PARA SALVAR COORDENADAS
# ======================================================
def salvar_coordenadas(x_min, y_min, x_max, y_max):
    """Salva as coordenadas capturadas no arquivo PosSalvas/Pos.txt"""
    pasta = "PosSalvas"
    if not os.path.exists(pasta):
        os.mkdir(pasta)
    
    arquivo = os.path.join(pasta, "Pos.txt")
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    
    with open(arquivo, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}]\n")
        f.write(f"  Ponto inicial: x1={x_min}, y1={y_min}\n")
        f.write(f"  Ponto final: x2={x_max}, y2={y_max}\n")
        f.write(f"  Dimensões: {x_max - x_min}x{y_max - y_min}\n")
        f.write("-" * 40 + "\n")
    
    print(f"[SALVO] Coordenadas salvas em {arquivo}")


def atualizar_display_selecao(x_min, y_min, x_max, y_max):
    """Atualiza o display com as coordenadas da última seleção"""
    global ultima_selecao
    
    ultima_selecao['x1'] = x_min
    ultima_selecao['y1'] = y_min
    ultima_selecao['x2'] = x_max
    ultima_selecao['y2'] = y_max
    ultima_selecao['largura'] = x_max - x_min
    ultima_selecao['altura'] = y_max - y_min
    
    # Atualizar os labels na interface
    if 'pos_label_coords' in globals():
        pos_label_coords.config(text=f"x1={x_min}, y1={y_min}  →  x2={x_max}, y2={y_max}")
    if 'pos_label_dims' in globals():
        pos_label_dims.config(text=f"Largura: {x_max - x_min}px  |  Altura: {y_max - y_min}px")


def copiar_coordenadas():
    """Copia as coordenadas da última seleção para a área de transferência"""
    if ultima_selecao['x1'] is None:
        # Nenhuma seleção feita ainda
        btn_copiar_pos.config(text="⚠ Nenhuma seleção!")
        root.after(1500, lambda: btn_copiar_pos.config(text="📋 Copiar"))
        return
    
    texto = f"x1={ultima_selecao['x1']}, y1={ultima_selecao['y1']}, x2={ultima_selecao['x2']}, y2={ultima_selecao['y2']}"
    root.clipboard_clear()
    root.clipboard_append(texto)
    root.update()
    print(f"[COPIADO] {texto}")
    
    # Feedback visual
    btn_copiar_pos.config(text="✓ Copiado!")
    root.after(1500, lambda: btn_copiar_pos.config(text="📋 Copiar"))


# ======================================================
# CORES DO TEMA DARK
# ======================================================
COLORS = {
    'bg_dark': '#0d1117',
    'bg_card': '#161b22',
    'bg_hover': '#21262d',
    'border': '#30363d',
    'text_primary': '#e6edf3',
    'text_secondary': '#8b949e',
    'accent': '#58a6ff',
    'accent_hover': '#79b8ff',
    'success': '#3fb950',
    'warning': '#d29922',
    'danger': '#f85149',
    'snow': '#ffffff',
    'music_bg': '#1a1f26',
    'slider_bg': '#30363d',
    'slider_fg': '#58a6ff',
    'pos_bg': '#1c2128'
}

# ======================================================
# ROOT: Janela Principal
# ======================================================
root = tk.Tk()

if icone_escolhido:
    try:
        root.iconbitmap(icone_escolhido)
        print(f"[INFO] Ícone escolhido: {icone_escolhido}")
    except Exception as e:
        print(f"[AVISO] Falha ao carregar o ícone: {e}")

root.title("⚡ CAPTURAR POSIÇAO DA TELA PRO")
root.geometry("650x750")
root.resizable(False, False)
root.configure(bg=COLORS['bg_dark'])


# ======================================================
# CLASSE PARA PARTÍCULAS DE NEVE
# ======================================================
class SnowCanvas(tk.Canvas):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.snowflakes = []
        self.running = True
        self.canvas_width = 650
        self.canvas_height = 750
        self.create_snowflakes(80)
        self.animate()
    
    def create_snowflakes(self, count):
        for _ in range(count):
            x = random.randint(0, self.canvas_width)
            y = random.randint(-100, self.canvas_height)
            size = random.uniform(2, 6)
            speed = random.uniform(0.8, 2.5)
            drift = random.uniform(-0.8, 0.8)
            opacity = random.uniform(0.4, 1.0)
            
            gray_value = int(255 * opacity)
            color = f'#{gray_value:02x}{gray_value:02x}{gray_value:02x}'
            
            flake_id = self.create_oval(
                x - size, y - size, x + size, y + size,
                fill=color, outline='', tags='snow'
            )
            self.snowflakes.append({
                'id': flake_id,
                'x': x,
                'y': y,
                'size': size,
                'speed': speed,
                'drift': drift,
                'phase': random.uniform(0, 2 * math.pi),
                'opacity': opacity
            })
    
    def animate(self):
        if not self.running:
            return
        
        for flake in self.snowflakes:
            flake['phase'] += 0.03
            flake['y'] += flake['speed']
            flake['x'] += flake['drift'] + math.sin(flake['phase']) * 0.5
            
            if flake['y'] > self.canvas_height + 20:
                flake['y'] = random.randint(-50, -10)
                flake['x'] = random.randint(0, self.canvas_width)
            
            if flake['x'] < -10:
                flake['x'] = self.canvas_width + 10
            elif flake['x'] > self.canvas_width + 10:
                flake['x'] = -10
            
            size = flake['size']
            self.coords(
                flake['id'],
                flake['x'] - size, flake['y'] - size,
                flake['x'] + size, flake['y'] + size
            )
        
        self.after(30, self.animate)
    
    def stop(self):
        self.running = False


# ======================================================
# CLASSE PARA BOTÕES ANIMADOS
# ======================================================
class AnimatedButton(tk.Canvas):
    def __init__(self, parent, text, command, width=180, height=45, 
                 bg=COLORS['accent'], hover_bg=COLORS['accent_hover'], **kwargs):
        super().__init__(parent, width=width, height=height, 
                        bg=COLORS['bg_dark'], highlightthickness=0, **kwargs)
        
        self.command = command
        self.text = text
        self.width = width
        self.height = height
        self.bg_color = bg
        self.hover_color = hover_bg
        self.current_color = bg
        self.corner_radius = 12
        self.scale = 1.0
        self.target_scale = 1.0
        
        self.draw_button()
        
        self.bind('<Enter>', self.on_enter)
        self.bind('<Leave>', self.on_leave)
        self.bind('<Button-1>', self.on_click)
        self.bind('<ButtonRelease-1>', self.on_release)
    
    def draw_button(self):
        self.delete('all')
        
        pad = (1 - self.scale) * self.width / 2
        x1, y1 = pad, pad + (1 - self.scale) * self.height / 2
        x2, y2 = self.width - pad, self.height - pad - (1 - self.scale) * self.height / 2
        r = self.corner_radius * self.scale
        
        self.create_arc(x1, y1, x1 + 2*r, y1 + 2*r, start=90, extent=90, 
                       fill=self.current_color, outline='')
        self.create_arc(x2 - 2*r, y1, x2, y1 + 2*r, start=0, extent=90, 
                       fill=self.current_color, outline='')
        self.create_arc(x1, y2 - 2*r, x1 + 2*r, y2, start=180, extent=90, 
                       fill=self.current_color, outline='')
        self.create_arc(x2 - 2*r, y2 - 2*r, x2, y2, start=270, extent=90, 
                       fill=self.current_color, outline='')
        
        self.create_rectangle(x1 + r, y1, x2 - r, y2, fill=self.current_color, outline='')
        self.create_rectangle(x1, y1 + r, x2, y2 - r, fill=self.current_color, outline='')
        
        font_size = int(11 * self.scale)
        self.create_text(
            self.width / 2, self.height / 2,
            text=self.text,
            fill=COLORS['bg_dark'],
            font=('Segoe UI', font_size, 'bold')
        )
    
    def animate_scale(self):
        diff = self.target_scale - self.scale
        if abs(diff) > 0.01:
            self.scale += diff * 0.3
            self.draw_button()
            self.after(16, self.animate_scale)
        else:
            self.scale = self.target_scale
            self.draw_button()
    
    def on_enter(self, event):
        self.current_color = self.hover_color
        self.target_scale = 1.05
        self.animate_scale()
    
    def on_leave(self, event):
        self.current_color = self.bg_color
        self.target_scale = 1.0
        self.animate_scale()
    
    def on_click(self, event):
        self.target_scale = 0.95
        self.animate_scale()
    
    def on_release(self, event):
        self.target_scale = 1.05
        self.animate_scale()
        if self.command:
            self.command()


# ======================================================
# CLASSE PARA BOTÃO DE MÚSICA (PLAY/PAUSE)
# ======================================================
class MusicControlButton(tk.Canvas):
    def __init__(self, parent, command, size=40, **kwargs):
        super().__init__(parent, width=size, height=size, 
                        bg=COLORS['music_bg'], highlightthickness=0, **kwargs)
        
        self.command = command
        self.size = size
        self.is_playing = True
        self.hover = False
        
        self.draw_button()
        
        self.bind('<Enter>', self.on_enter)
        self.bind('<Leave>', self.on_leave)
        self.bind('<Button-1>', self.on_click)
    
    def draw_button(self):
        self.delete('all')
        
        padding = 2
        bg_color = COLORS['accent'] if self.hover else COLORS['bg_hover']
        self.create_oval(padding, padding, self.size - padding, self.size - padding,
                        fill=bg_color, outline=COLORS['border'], width=1)
        
        center = self.size / 2
        icon_color = COLORS['bg_dark'] if self.hover else COLORS['text_primary']
        
        if self.is_playing:
            bar_width = 4
            bar_height = 14
            gap = 4
            
            self.create_rectangle(
                center - gap - bar_width, center - bar_height/2,
                center - gap, center + bar_height/2,
                fill=icon_color, outline=''
            )
            self.create_rectangle(
                center + gap, center - bar_height/2,
                center + gap + bar_width, center + bar_height/2,
                fill=icon_color, outline=''
            )
        else:
            triangle_size = 10
            points = [
                center - 5, center - triangle_size,
                center - 5, center + triangle_size,
                center + 10, center
            ]
            self.create_polygon(points, fill=icon_color, outline='')
    
    def on_enter(self, event):
        self.hover = True
        self.draw_button()
    
    def on_leave(self, event):
        self.hover = False
        self.draw_button()
    
    def on_click(self, event):
        self.is_playing = not self.is_playing
        self.draw_button()
        if self.command:
            self.command()
    
    def set_playing(self, playing):
        self.is_playing = playing
        self.draw_button()


# ======================================================
# CLASSE PARA BOTÃO DE SKIP (ANTERIOR/PRÓXIMO)
# ======================================================
class SkipButton(tk.Canvas):
    def __init__(self, parent, direction, command, size=35, **kwargs):
        super().__init__(parent, width=size, height=size, 
                        bg=COLORS['music_bg'], highlightthickness=0, **kwargs)
        
        self.command = command
        self.direction = direction  # 'prev' ou 'next'
        self.size = size
        self.hover = False
        
        self.draw_button()
        
        self.bind('<Enter>', self.on_enter)
        self.bind('<Leave>', self.on_leave)
        self.bind('<Button-1>', self.on_click)
    
    def draw_button(self):
        self.delete('all')
        
        padding = 2
        bg_color = COLORS['accent'] if self.hover else COLORS['bg_hover']
        self.create_oval(padding, padding, self.size - padding, self.size - padding,
                        fill=bg_color, outline=COLORS['border'], width=1)
        
        center = self.size / 2
        icon_color = COLORS['bg_dark'] if self.hover else COLORS['text_primary']
        
        if self.direction == 'next':
            # Dois triângulos >>
            self.create_polygon(
                center - 8, center - 7,
                center - 8, center + 7,
                center, center,
                fill=icon_color, outline=''
            )
            self.create_polygon(
                center, center - 7,
                center, center + 7,
                center + 8, center,
                fill=icon_color, outline=''
            )
        else:
            # Dois triângulos <<
            self.create_polygon(
                center + 8, center - 7,
                center + 8, center + 7,
                center, center,
                fill=icon_color, outline=''
            )
            self.create_polygon(
                center, center - 7,
                center, center + 7,
                center - 8, center,
                fill=icon_color, outline=''
            )
    
    def on_enter(self, event):
        self.hover = True
        self.draw_button()
    
    def on_leave(self, event):
        self.hover = False
        self.draw_button()
    
    def on_click(self, event):
        if self.command:
            self.command()


# ======================================================
# CLASSE PARA BOTÃO DE VOLUME (+/-)
# ======================================================
class VolumeButton(tk.Canvas):
    def __init__(self, parent, text, command, size=35, **kwargs):
        super().__init__(parent, width=size, height=size, 
                        bg=COLORS['music_bg'], highlightthickness=0, **kwargs)
        
        self.command = command
        self.text = text
        self.size = size
        self.hover = False
        
        self.draw_button()
        
        self.bind('<Enter>', self.on_enter)
        self.bind('<Leave>', self.on_leave)
        self.bind('<Button-1>', self.on_click)
    
    def draw_button(self):
        self.delete('all')
        
        padding = 2
        bg_color = COLORS['accent'] if self.hover else COLORS['bg_hover']
        self.create_oval(padding, padding, self.size - padding, self.size - padding,
                        fill=bg_color, outline=COLORS['border'], width=1)
        
        text_color = COLORS['bg_dark'] if self.hover else COLORS['text_primary']
        self.create_text(
            self.size / 2, self.size / 2,
            text=self.text,
            fill=text_color,
            font=('Segoe UI', 14, 'bold')
        )
    
    def on_enter(self, event):
        self.hover = True
        self.draw_button()
    
    def on_leave(self, event):
        self.hover = False
        self.draw_button()
    
    def on_click(self, event):
        if self.command:
            self.command()


# ======================================================
# CLASSE PARA BARRA DE VOLUME VISUAL
# ======================================================
class VolumeBar(tk.Canvas):
    def __init__(self, parent, width=120, height=8, **kwargs):
        super().__init__(parent, width=width, height=height, 
                        bg=COLORS['music_bg'], highlightthickness=0, **kwargs)
        
        self.bar_width = width
        self.bar_height = height
        self.volume = 0.5
        
        self.draw_bar()
    
    def draw_bar(self):
        self.delete('all')
        
        radius = self.bar_height / 2
        self.create_oval(0, 0, self.bar_height, self.bar_height,
                        fill=COLORS['slider_bg'], outline='')
        self.create_oval(self.bar_width - self.bar_height, 0, 
                        self.bar_width, self.bar_height,
                        fill=COLORS['slider_bg'], outline='')
        self.create_rectangle(radius, 0, self.bar_width - radius, self.bar_height,
                             fill=COLORS['slider_bg'], outline='')
        
        fill_width = self.volume * self.bar_width
        if fill_width > 0:
            if fill_width < self.bar_height:
                fill_width = self.bar_height
            
            self.create_oval(0, 0, self.bar_height, self.bar_height,
                            fill=COLORS['slider_fg'], outline='')
            if fill_width > self.bar_height:
                self.create_rectangle(radius, 0, fill_width - radius, self.bar_height,
                                     fill=COLORS['slider_fg'], outline='')
                self.create_oval(fill_width - self.bar_height, 0, 
                                fill_width, self.bar_height,
                                fill=COLORS['slider_fg'], outline='')
        
        indicator_x = self.volume * (self.bar_width - 12) + 6
        self.create_oval(
            indicator_x - 6, -2,
            indicator_x + 6, self.bar_height + 2,
            fill=COLORS['text_primary'], outline=COLORS['accent'], width=2
        )
    
    def set_volume(self, volume):
        self.volume = max(0, min(1, volume))
        self.draw_bar()


# ======================================================
# CLASSE PARA LABEL DE STATUS ANIMADO
# ======================================================
class StatusIndicator(tk.Canvas):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, width=200, height=30, 
                        bg=COLORS['bg_dark'], highlightthickness=0, **kwargs)
        self.status = False
        self.pulse_phase = 0
        self.draw_status()
        self.animate_pulse()
    
    def draw_status(self):
        self.delete('all')
        
        color = COLORS['success'] if self.status else COLORS['danger']
        
        if self.status:
            glow_size = 8 + math.sin(self.pulse_phase) * 2
            glow_alpha = 0.3 + math.sin(self.pulse_phase) * 0.1
            for i in range(3):
                size = glow_size + i * 3
                alpha = int((glow_alpha - i * 0.1) * 255)
                if alpha > 0:
                    self.create_oval(15 - size, 15 - size, 15 + size, 15 + size,
                                   fill='', outline=color, width=1)
        
        self.create_oval(10, 10, 20, 20, fill=color, outline='')
        
        text = "● ATIVO" if self.status else "○ INATIVO"
        self.create_text(110, 15, text=text, fill=color,
                        font=('Segoe UI', 11, 'bold'))
    
    def animate_pulse(self):
        if self.status:
            self.pulse_phase += 0.15
            self.draw_status()
        self.after(50, self.animate_pulse)
    
    def set_status(self, status):
        self.status = status
        self.draw_status()


# ======================================================
# CRIAR INTERFACE
# ======================================================

# Canvas de fundo com neve
snow_canvas = SnowCanvas(root, bg=COLORS['bg_dark'], highlightthickness=0)
snow_canvas.place(x=0, y=0, relwidth=1, relheight=1)

# Frame principal (card)
main_frame = tk.Frame(root, bg=COLORS['bg_card'], highlightbackground=COLORS['border'],
                     highlightthickness=1)
main_frame.place(relx=0.5, rely=0.5, anchor='center', width=500, height=715)

# Título
title_frame = tk.Frame(main_frame, bg=COLORS['bg_card'])
title_frame.pack(pady=(15, 8))

title_label = tk.Label(
    title_frame,
    text="🎄⚡ CAPTURAR POSIÇAO DA TELA PRO 🎅🎄",
    font=('Segoe UI', 12, 'bold'),
    fg=COLORS['accent'],
    bg=COLORS['bg_card']
)
title_label.pack()

subtitle_label = tk.Label(
    title_frame,
    text="Captura de tela multi-monitor",
    font=('Segoe UI', 10),
    fg=COLORS['text_secondary'],
    bg=COLORS['bg_card']
)
subtitle_label.pack()

# Separador
separator = tk.Frame(main_frame, bg=COLORS['border'], height=1)
separator.pack(fill='x', padx=30, pady=8)

# ======================================================
# PAINEL DE ÚLTIMA SELEÇÃO (COORDENADAS CAPTURADAS)
# ======================================================
pos_frame = tk.Frame(main_frame, bg=COLORS['pos_bg'], 
                     highlightbackground=COLORS['border'], highlightthickness=1)
pos_frame.pack(padx=30, pady=5, fill='x')

# Título do painel
pos_title = tk.Label(
    pos_frame,
    text="📍 Última Seleção Capturada",
    font=('Segoe UI', 10, 'bold'),
    fg=COLORS['text_primary'],
    bg=COLORS['pos_bg']
)
pos_title.pack(pady=(10, 5))

# Label com as coordenadas
pos_label_coords = tk.Label(
    pos_frame,
    text="Aguardando seleção...",
    font=('Consolas', 11, 'bold'),
    fg=COLORS['accent'],
    bg=COLORS['bg_hover'],
    padx=15,
    pady=6
)
pos_label_coords.pack(pady=(0, 5))

# Label com as dimensões
pos_label_dims = tk.Label(
    pos_frame,
    text="Pressione F2 e selecione uma área",
    font=('Segoe UI', 9),
    fg=COLORS['text_secondary'],
    bg=COLORS['pos_bg']
)
pos_label_dims.pack(pady=(0, 8))

# Botão de copiar
btn_copiar_pos = tk.Button(
    pos_frame,
    text="📋 Copiar",
    font=('Segoe UI', 9, 'bold'),
    fg=COLORS['bg_dark'],
    bg=COLORS['accent'],
    activebackground=COLORS['accent_hover'],
    activeforeground=COLORS['bg_dark'],
    relief='flat',
    padx=20,
    pady=5,
    cursor='hand2',
    command=copiar_coordenadas
)
btn_copiar_pos.pack(pady=(0, 10))

# Separador
separator_pos = tk.Frame(main_frame, bg=COLORS['border'], height=1)
separator_pos.pack(fill='x', padx=30, pady=8)

# Instruções
instructions_frame = tk.Frame(main_frame, bg=COLORS['bg_card'])
instructions_frame.pack(fill='x', padx=30, pady=8)

instructions = [
    ("F2", "Ativar seleção", COLORS['success']),
    ("F3", "Desativar seleção", COLORS['danger']),
    ("🖱️", "Clique e arraste para capturar", COLORS['accent'])
]

for key, desc, color in instructions:
    row = tk.Frame(instructions_frame, bg=COLORS['bg_card'])
    row.pack(fill='x', pady=3)
    
    key_label = tk.Label(
        row, text=f" {key} ", font=('Consolas', 10, 'bold'),
        fg=COLORS['bg_dark'], bg=color,
        padx=8, pady=2
    )
    key_label.pack(side='left')
    
    desc_label = tk.Label(
        row, text=f"  {desc}", font=('Segoe UI', 10),
        fg=COLORS['text_primary'], bg=COLORS['bg_card']
    )
    desc_label.pack(side='left')

# Separador
separator2 = tk.Frame(main_frame, bg=COLORS['border'], height=1)
separator2.pack(fill='x', padx=30, pady=8)

# Status
status_frame = tk.Frame(main_frame, bg=COLORS['bg_card'])
status_frame.pack(pady=5)

status_label = tk.Label(
    status_frame, text="STATUS:",
    font=('Segoe UI', 10, 'bold'),
    fg=COLORS['text_secondary'],
    bg=COLORS['bg_card']
)
status_label.pack(side='left', padx=(0, 10))

status_indicator = StatusIndicator(status_frame)
status_indicator.pack(side='left')

# Botões
btn_frame = tk.Frame(main_frame, bg=COLORS['bg_card'])
btn_frame.pack(pady=10)


def abrir_pasta_capturas():
    path = os.path.join(os.getcwd(), "capturas")
    if not os.path.exists(path):
        os.mkdir(path)
    try:
        os.startfile(path)
    except Exception:
        webbrowser.open(path)


def abrir_pasta_posicoes():
    path = os.path.join(os.getcwd(), "PosSalvas")
    if not os.path.exists(path):
        os.mkdir(path)
    try:
        os.startfile(path)
    except Exception:
        webbrowser.open(path)


btn_open = AnimatedButton(
    btn_frame, 
    text="📁 Abrir Capturas",
    command=abrir_pasta_capturas,
    width=180,
    height=40
)
btn_open.pack(side='left', padx=5)

btn_open_pos = AnimatedButton(
    btn_frame, 
    text="📄 Abrir Posições",
    command=abrir_pasta_posicoes,
    width=180,
    height=40,
    bg=COLORS['success'],
    hover_bg='#4fca60'
)
btn_open_pos.pack(side='left', padx=5)

# ======================================================
# PAINEL DE CONTROLE DE MÚSICA
# ======================================================
separator3 = tk.Frame(main_frame, bg=COLORS['border'], height=1)
separator3.pack(fill='x', padx=30, pady=8)

music_frame = tk.Frame(main_frame, bg=COLORS['music_bg'], 
                       highlightbackground=COLORS['border'], highlightthickness=1)
music_frame.pack(padx=30, pady=5, fill='x')

# Título do painel de música
music_title = tk.Label(
    music_frame,
    text="🎵 Controle de Música",
    font=('Segoe UI', 10, 'bold'),
    fg=COLORS['text_primary'],
    bg=COLORS['music_bg']
)
music_title.pack(pady=(8, 2))

# Nome da música atual
music_name_label = tk.Label(
    music_frame,
    text="♪ Carregando...",
    font=('Segoe UI', 9, 'italic'),
    fg=COLORS['accent'],
    bg=COLORS['music_bg']
)
music_name_label.pack(pady=(0, 6))

# Container para controles de navegação (anterior, play/pause, próximo)
nav_controls_frame = tk.Frame(music_frame, bg=COLORS['music_bg'])
nav_controls_frame.pack(pady=(0, 6))


# Funções de controle de áudio
def toggle_music():
    global audio_pausado
    if audio_pausado:
        pygame.mixer.music.unpause()
        audio_pausado = False
        print("[AUDIO] Música despausada")
    else:
        pygame.mixer.music.pause()
        audio_pausado = True
        print("[AUDIO] Música pausada")


def diminuir_volume():
    global volume_atual
    volume_atual = max(0, volume_atual - 0.1)
    pygame.mixer.music.set_volume(volume_atual)
    volume_bar.set_volume(volume_atual)
    volume_label.config(text=f"{int(volume_atual * 100)}%")
    print(f"[AUDIO] Volume: {int(volume_atual * 100)}%")


def aumentar_volume():
    global volume_atual
    volume_atual = min(1, volume_atual + 0.1)
    pygame.mixer.music.set_volume(volume_atual)
    volume_bar.set_volume(volume_atual)
    volume_label.config(text=f"{int(volume_atual * 100)}%")
    print(f"[AUDIO] Volume: {int(volume_atual * 100)}%")


# Botão música anterior
btn_prev = SkipButton(nav_controls_frame, 'prev', musica_anterior, size=35)
btn_prev.pack(side='left', padx=8)

# Botão play/pause
btn_play_pause = MusicControlButton(nav_controls_frame, toggle_music, size=45)
btn_play_pause.pack(side='left', padx=8)

# Botão próxima música
btn_next = SkipButton(nav_controls_frame, 'next', proxima_musica, size=35)
btn_next.pack(side='left', padx=8)

# Container para controles de volume
volume_controls_frame = tk.Frame(music_frame, bg=COLORS['music_bg'])
volume_controls_frame.pack(pady=(0, 8))

# Ícone de volume
volume_icon = tk.Label(
    volume_controls_frame,
    text="🔊",
    font=('Segoe UI', 10),
    fg=COLORS['text_secondary'],
    bg=COLORS['music_bg']
)
volume_icon.pack(side='left', padx=(0, 5))

# Botão diminuir volume
btn_vol_down = VolumeButton(volume_controls_frame, "−", diminuir_volume, size=30)
btn_vol_down.pack(side='left', padx=3)

# Barra de volume
volume_bar = VolumeBar(volume_controls_frame, width=100, height=8)
volume_bar.pack(side='left', padx=8, pady=12)

# Label de porcentagem
volume_label = tk.Label(
    volume_controls_frame,
    text="50%",
    font=('Segoe UI', 9),
    fg=COLORS['text_secondary'],
    bg=COLORS['music_bg'],
    width=4
)
volume_label.pack(side='left', padx=3)

# Botão aumentar volume
btn_vol_up = VolumeButton(volume_controls_frame, "+", aumentar_volume, size=30)
btn_vol_up.pack(side='left', padx=3)


# Footer
footer_label = tk.Label(
    main_frame,
    text="✓ Suporta múltiplos monitores | Coordenadas salvas em PosSalvas/Pos.txt",
    font=('Segoe UI', 8),
    fg=COLORS['text_secondary'],
    bg=COLORS['bg_card']
)
footer_label.pack(side='bottom', pady=8)

# ======================================================
# OVERLAY
# ======================================================
overlay = tk.Toplevel(root)
overlay.withdraw()
overlay.overrideredirect(True)
overlay.config(bg="black")
overlay.wm_attributes("-transparentcolor", "black")
overlay.attributes("-alpha", 0.3)

vscreen_x, vscreen_y, vscreen_w, vscreen_h = get_virtual_screen_geometry()
overlay.geometry(f"{vscreen_w}x{vscreen_h}+{vscreen_x}+{vscreen_y}")

canvas = tk.Canvas(overlay, highlightthickness=0, bg="black")
canvas.pack(fill="both", expand=True)

overlay.deiconify()
overlay.lift(root)
overlay.lower(root)

retangulo_id = None
offset_x = vscreen_x
offset_y = vscreen_y


def atualizar_overlay(xa, ya, xb, yb):
    global retangulo_id
    canvas.delete("all")
    
    canvas_xa = xa - offset_x
    canvas_ya = ya - offset_y
    canvas_xb = xb - offset_x
    canvas_yb = yb - offset_y
    
    retangulo_id = canvas.create_rectangle(
        canvas_xa, canvas_ya, canvas_xb, canvas_yb,
        outline=COLORS['accent'], width=3
    )
    
    corner_size = 15
    corners = [
        (canvas_xa, canvas_ya, canvas_xa + corner_size, canvas_ya),
        (canvas_xa, canvas_ya, canvas_xa, canvas_ya + corner_size),
        (canvas_xb - corner_size, canvas_ya, canvas_xb, canvas_ya),
        (canvas_xb, canvas_ya, canvas_xb, canvas_ya + corner_size),
        (canvas_xa, canvas_yb, canvas_xa + corner_size, canvas_yb),
        (canvas_xa, canvas_yb - corner_size, canvas_xa, canvas_yb),
        (canvas_xb - corner_size, canvas_yb, canvas_xb, canvas_yb),
        (canvas_xb, canvas_yb - corner_size, canvas_xb, canvas_yb),
    ]
    
    for x1_, y1_, x2_, y2_ in corners:
        canvas.create_line(x1_, y1_, x2_, y2_, fill=COLORS['success'], width=4)


def salvar_captura(x1_, y1_, x2_, y2_):
    nome = f"capturas/captura_{int(time.time())}.png"
    
    try:
        img_full = ImageGrab.grab(all_screens=True)
        
        crop_x1 = x1_ - vscreen_x
        crop_y1 = y1_ - vscreen_y
        crop_x2 = x2_ - vscreen_x
        crop_y2 = y2_ - vscreen_y
        
        crop_x1 = max(0, crop_x1)
        crop_y1 = max(0, crop_y1)
        crop_x2 = min(img_full.width, crop_x2)
        crop_y2 = min(img_full.height, crop_y2)
        
        img_cropped = img_full.crop((crop_x1, crop_y1, crop_x2, crop_y2))
        img_cropped.save(nome)
        
        print(f"[OK] Captura salva em: {nome}")
        
        status_indicator.set_status(False)
        root.after(100, lambda: status_indicator.set_status(True))
        
    except Exception as e:
        print(f"[ERRO] Falha ao salvar captura: {e}")


def on_click(x, y, button, pressed):
    global selecionando, x1, y1, x2, y2, ativo

    if not ativo:
        return

    if pressed:
        selecionando = True
        x1, y1 = x, y
        print(f"[INÍCIO] {x1}, {y1}")
    else:
        if selecionando:
            selecionando = False
            x2, y2 = x, y

            canvas.delete("all")

            x_min = min(x1, x2)
            y_min = min(y1, y2)
            x_max = max(x1, x2)
            y_max = max(y1, y2)

            print("[SELEÇÃO]")
            print(f"  x1={x_min}, y1={y_min}")
            print(f"  x2={x_max}, y2={y_max}")
            print(f"  Largura={x_max - x_min} | Altura={y_max - y_min}")

            # Atualizar display na interface
            atualizar_display_selecao(x_min, y_min, x_max, y_max)
            
            # Salvar coordenadas no arquivo
            salvar_coordenadas(x_min, y_min, x_max, y_max)
            
            salvar_captura(x_min, y_min, x_max, y_max)


def on_move(x, y):
    if selecionando:
        atualizar_overlay(x1, y1, x, y)


def ativar():
    global ativo
    ativo = True
    status_indicator.set_status(True)
    print("\n[SISTEMA] Seleção ativada. Clique e arraste para desenhar a caixa.")
    try:
        overlay.attributes("-topmost", True)
        overlay.lift()
    except Exception:
        pass


def desativar():
    global ativo, selecionando
    ativo = False
    selecionando = False
    canvas.delete("all")
    status_indicator.set_status(False)
    print("\n[SISTEMA] Seleção desativada.")
    try:
        overlay.attributes("-topmost", False)
        root.lift()
    except Exception:
        pass


def monitorar_teclas():
    print("Pressione F2 para ativar. Pressione F3 para desativar.")
    print(f"[INFO] Tela virtual detectada: {vscreen_w}x{vscreen_h} na posição ({vscreen_x}, {vscreen_y})")
    keyboard.add_hotkey("F2", ativar)
    keyboard.add_hotkey("F3", desativar)


# Cleanup ao fechar
def on_closing():
    snow_canvas.stop()
    pygame.mixer.music.stop()
    pygame.mixer.quit()
    root.destroy()


root.protocol("WM_DELETE_WINDOW", on_closing)

listener_mouse = mouse.Listener(on_click=on_click, on_move=on_move)
listener_mouse.start()

iniciar_som()

monitorar_teclas()

root.mainloop()