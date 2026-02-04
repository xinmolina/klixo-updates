import tkinter as tk
import requests
import base64
import io
from PIL import Image, ImageTk

# --- CONFIGURACIÓN ---
IP_PC = "192.168.1.136"
ANCHO_PANTALLA = 1024
ALTO_PANTALLA = 600
COLUMNAS = 10
FILAS = 5
TOTAL_BOTONES = COLUMNAS * FILAS
TAMANO_W = 102
TAMANO_H = 120

# --- COLORES MODERNOS ---
COLOR_FONDO = "#0a0a0a"
COLOR_BOTON = "#1a1a1a"
COLOR_BOTON_HOVER = "#2a2a2a"
COLOR_BORDE = "#0a0a0a"
COLOR_TEXTO = "#ffffff"

URL_CONFIG = f"http://{IP_PC}:5000/obtener_config"
URL_EJEC = f"http://{IP_PC}:5000/ejecutar"
URL_PAGINA = f"http://{IP_PC}:5000/cambiar_pagina"

root = tk.Tk()
root.geometry("1024x600+0+0")
root.overrideredirect(True)
root.configure(bg=COLOR_FONDO)

cache_txt = ""
cache_img = [None] * TOTAL_BOTONES
pagina_actual = "principal"
botones_widgets = []

def enviar(boton_data):
    global pagina_actual
    tipo = boton_data.get("tipo", "ninguno")
    config = boton_data.get("config", {})
    cmd = boton_data.get("cmd", "")
    try:
        if tipo == "carpeta":
            pag_destino = config.get("pagina_destino", "principal")
            requests.get(f"{URL_PAGINA}?pagina={pag_destino}", timeout=0.5)
            pagina_actual = pag_destino
        elif tipo == "abrir_app":
            ruta = config.get("ruta", cmd)
            requests.get(f"{URL_EJEC}?cmd={ruta}&tipo=abrir_app", timeout=0.5)
        elif tipo == "sitio_web":
            url = config.get("url", cmd)
            requests.get(f"{URL_EJEC}?cmd={url}&tipo=sitio_web", timeout=0.5)
        elif tipo == "fivem":
            comando = config.get("on_press", cmd)
            requests.get(f"{URL_EJEC}?cmd={comando}&tipo=fivem", timeout=0.5)
        elif tipo == "atajo":
            teclas = config.get("teclas", cmd)
            requests.get(f"{URL_EJEC}?cmd={teclas}&tipo=atajo", timeout=0.5)
        elif tipo == "multimedia":
            accion = config.get("accion", cmd)
            requests.get(f"{URL_EJEC}?cmd={accion}&tipo=multimedia", timeout=0.5)
        elif cmd:
            requests.get(f"{URL_EJEC}?cmd={cmd}", timeout=0.5)
    except:
        pass

def crear_grid():
    global botones_widgets, cache_img
    for i in range(TOTAL_BOTONES):
        fila = i // COLUMNAS
        col = i % COLUMNAS
        x = col * TAMANO_W
        y = fila * TAMANO_H
        
        # Marco con padding para crear espacio entre botones
        marco = tk.Frame(root, bg=COLOR_FONDO)
        marco.place(x=x, y=y, width=TAMANO_W, height=TAMANO_H)
        
        # Botón interior con bordes redondeados simulados
        btn = tk.Button(marco, text="", bg=COLOR_BOTON, fg=COLOR_TEXTO, 
                       font=("Arial", 10, "bold"), bd=0, relief="flat",
                       activebackground=COLOR_BOTON_HOVER,
                       highlightthickness=0)
        btn.place(x=2, y=2, width=TAMANO_W-4, height=TAMANO_H-4)
        
        botones_widgets.append({"marco": marco, "boton": btn})
        cache_img.append(None)

def actualizar_botones(datos):
    global cache_img
    for i, widget in enumerate(botones_widgets):
        btn = widget["boton"]
        if i < len(datos):
            d = datos[i]
            bg_color = d.get("bg", COLOR_BOTON)
            fg_color = d.get("fg", "#ffffff")
            font_size = d.get("font_size", 10)
            img_scale = d.get("img_scale", 100)
            
            btn.config(bg=bg_color, activebackground=bg_color, fg=fg_color, 
                      font=("Arial", font_size, "bold"))
            
            if d.get("img_data"):
                try:
                    img_bytes = base64.b64decode(d["img_data"])
                    img = Image.open(io.BytesIO(img_bytes))
                    
                    # Aplicar escala
                    scale = img_scale / 100
                    new_w = int((TAMANO_W - 8) * scale)
                    new_h = int((TAMANO_H - 8) * scale)
                    img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
                    
                    img_tk = ImageTk.PhotoImage(img)
                    cache_img[i] = img_tk
                    btn.config(image=img_tk, text="", compound="center")
                except:
                    btn.config(image="", text=d.get("texto", ""))
                    cache_img[i] = None
            else:
                btn.config(image="", text=d.get("texto", ""))
                cache_img[i] = None
            
            btn.config(command=lambda data=d: enviar(data))
        else:
            btn.config(text="", bg=COLOR_BOTON, fg="#ffffff", image="", font=("Arial", 10, "bold"))
            cache_img[i] = None

def actualizar():
    global cache_txt, pagina_actual
    try:
        r = requests.get(f"{URL_CONFIG}?pagina={pagina_actual}", timeout=1)
        if r.text != cache_txt:
            cache_txt = r.text
            respuesta = r.json()
            if isinstance(respuesta, dict) and "botones" in respuesta:
                datos = respuesta["botones"]
                pagina_actual = respuesta.get("pagina", "principal")
            else:
                datos = respuesta
            actualizar_botones(datos)
    except:
        pass
    root.after(500, actualizar)

crear_grid()
actualizar()
root.mainloop()
