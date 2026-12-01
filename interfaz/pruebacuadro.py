import tkinter as tk
from . import FuncionBotones as F
from clases.producto import Producto

#colores de la tarjeta
COLOR_FONDO = "white"
COLOR_FONDO_HOVER = "#F5EEFB"
COLOR_BORDE = "#DDDDDD"
COLOR_BORDE_HOVER = "#7422A8"

ULTIMAS_UNIDADES = 5 


def estado_stock(stock):
    #devuelve el texto y el color de la etiqueta segun el stock
    try:
        unidades = int(stock)
    except (TypeError, ValueError):
        unidades = 0
    if unidades <= 0:
        return "Agotado", "#e8283c"
    if unidades <= ULTIMAS_UNIDADES:
        return "Últimas unidades", "#d97706"
    return "Disponible", "#2a8c4a"


def crear_cuadradito(contenedor_padre, gestor, ruta_imagen, nombre, categoria, precio,stock,id_producto):
    marco = tk.Frame(contenedor_padre, bg=COLOR_FONDO, bd=0, padx=15, pady=15,
                     highlightthickness=2, highlightbackground=COLOR_BORDE, highlightcolor=COLOR_BORDE)
    
    img = gestor.cargar_foto(ruta_imagen)
    lbl_imagen = tk.Label(marco, image=img, bg="white")
    lbl_imagen.image = img
    lbl_imagen.pack(pady=(0, 10))
    
    lbl_nombre = tk.Label(marco, text=nombre, font=("Arial", 12, "bold"), bg="white", fg="#1a1a1a")
    lbl_nombre.pack()
    
    lbl_categoria = tk.Label(marco, text=categoria, font=("Arial", 10), bg="white", fg="#7a7a7a")
    lbl_categoria.pack(pady=(0, 10))
    
    lbl_precio = tk.Label(marco, text=f"${precio:,.0f}".replace(",", "."), font=("Arial", 14, "bold"), bg="white", fg="#4a2a85")
    lbl_precio.pack(pady=(5, 5))
    
    texto_estado, color_estado = estado_stock(stock)
    lbl_stock = tk.Label(marco, text=texto_estado, font=("Arial", 9, "bold"),
                         bg=color_estado, fg="white", padx=10, pady=2)  
    lbl_stock.pack(pady=(0, 15))

    stok = tk.Entry(marco, width=5, justify="center")
    stok.insert(0, "1")#coloca como predeterminado 1 producto en el stock
    stok.pack(pady=(0, 10))

    stock_actual = stock

    def agregar_carrito():
        if not F.validar_sesion():
            return

        cantidad_texto = stok.get()

        if not cantidad_texto.isdigit() or int(cantidad_texto) <= 0:
            tk.messagebox.showerror("Error", "Ingresa una cantidad valida")
            return

        cantidad = int(cantidad_texto)


        if F.agregar_al_carrito_validado(id_producto, nombre, precio, categoria, stock_actual, cantidad):
            #el boton dice agregado por un segundo y vuelve a la normalidad
            boton_agregar.config(text="✔ Agregado", fg="#2a8c4a")
            boton_agregar.after(1000, restaurar_boton)

    def restaurar_boton():
        try:
            boton_agregar.config(text="agregar al carrito", fg="#4a2a85")
        except tk.TclError:
            pass #la tarjeta ya no existe

    acciones = tk.Frame(marco, bg="white")
    acciones.pack(fill="x", padx=10)

    boton_agregar = tk.Button(acciones, text="agregar al carrito", font=("Arial", 10, "bold"), 
                        bg="white", fg="#4a2a85", bd=1, relief="solid", cursor="hand2",
                        command=agregar_carrito)
    boton_agregar.pack(side="left", fill="x", expand=True)

    boton_deseo = tk.Button(acciones, text="★", font=("Arial", 12), 
                        bg="white", fg="#4a2a85", bd=1, relief="solid", cursor="hand2",
                        command=lambda: F.agregar_a_deseos(id_producto, precio))
    boton_deseo.pack(side="left", padx=(5, 0))

    boton_aviso = tk.Button(acciones, text="🔔", font=("Arial", 12), 
                        bg="white", fg="#4a2a85", bd=1, relief="solid", cursor="hand2",
                        command=lambda: F.avisar_reposicion(id_producto, stock_actual))
    boton_aviso.pack(side="left", padx=(5, 0))

    #efecto hover
    widgets_con_fondo = [marco, lbl_imagen, lbl_nombre, lbl_categoria, lbl_precio, acciones]

    def aplicar_hover(activo):
        try:
            fondo = COLOR_FONDO_HOVER if activo else COLOR_FONDO
            borde = COLOR_BORDE_HOVER if activo else COLOR_BORDE
            for w in widgets_con_fondo:
                w.config(bg=fondo)
            marco.config(highlightbackground=borde, highlightcolor=borde)
        except tk.TclError:
            pass #la tarjeta ya no existe

    def al_entrar(event):
        aplicar_hover(True)

    def al_salir(event):
        #leave tambien salta al pasar a un hijo, asi que se revisa que el mouse salio de verdad
        try:
            x, y = marco.winfo_pointerxy()
            dentro = (marco.winfo_rootx() <= x < marco.winfo_rootx() + marco.winfo_width()
                      and marco.winfo_rooty() <= y < marco.winfo_rooty() + marco.winfo_height())
        except tk.TclError:
            return
        if not dentro:
            aplicar_hover(False)

    def enlazar_hover(widget):
        widget.bind("<Enter>", al_entrar, add="+")
        widget.bind("<Leave>", al_salir, add="+")
        for hijo in widget.winfo_children():
            enlazar_hover(hijo)

    enlazar_hover(marco)

    return marco