import queue
import tkinter as tk
from tkinter import ttk
from datetime import datetime

from . import Client_ProyProgV2 as ClienteRed
from clases.pedido import EstadoPedido, FlujoPedido, formatear_historial, tiempo_transcurrido

COLOR_MORADO = "#7422A8"
COLOR_GRIS = "#777777"
COLOR_VERDE = "#1a7f37"
COLOR_ROJO = "#e8283c"
COLOR_LINEA = "#d0d0d0"
MODALIDAD_RETIRO = "Retiro en tienda"
INTERVALO_MS = 3000          # cada cuanto se revisa si el admin cambio el estado de algun pedido

ventana_pedidos = None       # la ventana vive fuera de la funcion para no abrir dos iguales
_estado = {}                 # widgets y datos de la ventana abierta
cola_pedidos = queue.Queue() # puente entre el hilo de red y el hilo de tkinter


def _recibir_pedidos(dato):
    cola_pedidos.put(dato)


ClienteRed.conectar_interfaz_pedidos(_recibir_pedidos)


def _clp(valor):
    return f"${valor:,.0f}".replace(",", ".") if valor is not None else "-"


def _formatear_fecha(fecha_iso):
    try:
        return datetime.fromisoformat(fecha_iso).strftime("%d-%m-%Y %H:%M")
    except (ValueError, TypeError):
        return str(fecha_iso)


def _color_estado(estado):
    if estado == EstadoPedido.CANCELADO:
        return COLOR_ROJO
    if estado == EstadoPedido.ENTREGADO:
        return COLOR_VERDE
    return COLOR_MORADO


def _dibujar_pasos(canvas, estado):
    """Linea de avance de 4 pasos (Pendiente -> Entregado). Un pedido cancelado muestra un aviso."""
    canvas.delete("all")
    ancho = int(canvas.winfo_reqwidth())
    if estado == EstadoPedido.CANCELADO:
        canvas.create_text(ancho // 2, 30, text="Pedido cancelado", fill=COLOR_ROJO,
                           font=("Segoe UI", 11, "bold"))
        return
    pasos = FlujoPedido.ORDEN
    posicion = pasos.index(estado) if estado in pasos else 0
    margen = 50
    separacion = (ancho - 2 * margen) / (len(pasos) - 1)
    for i, _paso in enumerate(pasos):
        x = margen + i * separacion
        if i > 0:
            color_linea = COLOR_MORADO if i <= posicion else COLOR_LINEA
            canvas.create_line(x - separacion, 22, x, 22, fill=color_linea, width=3)
    for i, paso in enumerate(pasos):
        x = margen + i * separacion
        hecho = i <= posicion
        canvas.create_oval(x - 9, 13, x + 9, 31, fill=COLOR_MORADO if hecho else "white",
                           outline=COLOR_MORADO if hecho else COLOR_LINEA, width=2)
        canvas.create_text(x, 47, text=paso, fill="black" if i == posicion else COLOR_GRIS,
                           font=("Segoe UI", 8, "bold" if i == posicion else "normal"))


def _texto_detalle(pedido):
    """Entrega, productos e historial del pedido, en el mismo formato que usa el admin."""
    lineas = []
    despacho = pedido.get("despacho") or {}
    modalidad = despacho.get("modalidad") or MODALIDAD_RETIRO
    lineas.append(f"Entrega: {modalidad}")
    if modalidad != MODALIDAD_RETIRO:
        destino = ", ".join(x for x in (despacho.get("direccion"), despacho.get("comuna"),
                                        despacho.get("region")) if x)
        if destino:
            lineas.append(f"Destino: {destino}")
        if despacho.get("fecha_entrega"):
            lineas.append(f"Entrega estimada: {despacho['fecha_entrega']}")
    lineas.append("")
    lineas.append("Productos:")
    items = pedido.get("items") or []
    if not items:
        lineas.append("  (sin detalle)")
    for item in items:
        lineas.append(f"  {item['cantidad']} x {item['nombre']}  -  {_clp(item['subtotal'])}")
    lineas.append("")
    lineas.append("Historial:")
    lineas.append(formatear_historial(pedido.get("historial") or []))
    return "\n".join(lineas)


def _mostrar_detalle(numero):
    """Rellena el panel de abajo con el pedido seleccionado."""
    pedido = _estado.get("datos", {}).get(numero)
    if pedido is None:
        return
    estado = pedido["estado"]
    fecha = pedido["fecha"]
    _estado["titulo"].config(text=f"Pedido N°{numero}")
    _estado["estado"].config(text=f"{estado}  {FlujoPedido.progreso(estado)}%", fg=_color_estado(estado))
    _dibujar_pasos(_estado["pasos"], estado)
    _estado["descripcion"].config(text=f"{FlujoPedido.descripcion(estado)}  ({tiempo_transcurrido(fecha)})")
    texto = _estado["texto"]
    texto.config(state="normal")
    texto.delete("1.0", "end")
    texto.insert("1.0", _texto_detalle(pedido))
    texto.config(state="disabled")


def _limpiar_detalle():
    _estado["titulo"].config(text="")
    _estado["estado"].config(text="")
    _estado["pasos"].delete("all")
    _estado["descripcion"].config(text="")
    _estado["texto"].config(state="normal")
    _estado["texto"].delete("1.0", "end")
    _estado["texto"].config(state="disabled")


def _numero_seleccionado():
    seleccion = _estado["tabla"].selection()
    return int(seleccion[0]) if seleccion else None


def _renderizar(pedidos, forzar=False):
    """Dibuja la tabla de pedidos recibida desde el servidor."""
    if not _ventana_abierta():
        return
    if not forzar and pedidos == _estado.get("ultimo"):
        return
    _estado["ultimo"] = pedidos
    _estado["datos"] = {p["numero"]: p for p in pedidos}

    tabla = _estado["tabla"]
    seleccionado = _numero_seleccionado()
    tabla.delete(*tabla.get_children())
    for i, pedido in enumerate(pedidos):
        numero = pedido["numero"]
        estado = pedido["estado"]
        fecha = pedido["fecha"]
        total = pedido.get("total")
        etiquetas = ["par" if i % 2 == 0 else "impar"]
        if estado == EstadoPedido.CANCELADO:
            etiquetas.append("cancelado")
        elif estado == EstadoPedido.ENTREGADO:
            etiquetas.append("entregado")
        tabla.insert("", "end", iid=str(numero),
                     values=(f"N°{numero}", _formatear_fecha(fecha), estado, _clp(total)),
                     tags=tuple(etiquetas))

    en_curso = sum(1 for p in pedidos if not FlujoPedido.es_final(p["estado"]))
    _estado["resumen"].config(text=f"{len(pedidos)} pedido(s)  |  En curso: {en_curso}" if pedidos else "")
    _estado["vacio"].config(text="" if pedidos else "Todavía no has realizado pedidos.")

    if not pedidos:
        _limpiar_detalle()
        return
    # se mantiene el pedido que el cliente estaba mirando; si no hay ninguno se muestra el mas reciente
    elegido = str(seleccionado) if seleccionado is not None and tabla.exists(str(seleccionado)) else str(pedidos[0]["numero"])
    tabla.selection_set(elegido)
    _mostrar_detalle(int(elegido))


def refrescar(forzar=True):
    """Solicita al servidor los pedidos del cliente por socket."""
    if not _ventana_abierta():
        return
    if ClienteRed.conexion is None:
        if forzar and not _estado.get("datos"):
            _estado["vacio"].config(text="Sin conexión con el servidor.")
        return
    if _estado.get("pendiente") and not forzar:
        return
    _estado["pendiente"] = True
    _estado["forzar"] = _estado.get("forzar", False) or forzar
    try:
        ClienteRed.dato_envia({'type': 'mis_pedidos', 'cliente': _estado["usuario"]})
    except OSError:
        _estado["pendiente"] = False


def _ventana_abierta():
    return ventana_pedidos is not None and ventana_pedidos.winfo_exists()


def _revisar_cola():
    try:
        while True:
            dato = cola_pedidos.get_nowait()
            _estado["pendiente"] = False
            forzar = _estado.pop("forzar", False)
            if dato.get("ok"):
                _renderizar(dato.get("pedidos", []), forzar=forzar)
            elif forzar and _ventana_abierta():
                _estado["vacio"].config(text=dato.get("mensaje") or "No se pudieron consultar tus pedidos.")
    except queue.Empty:
        pass
    if _ventana_abierta():
        ventana_pedidos.after(150, _revisar_cola)


def _auto_refrescar():
    # el admin cambia estados mientras el cliente tiene la ventana abierta: cada 3 s se revisa si hay cambios
    try:
        if not _ventana_abierta():
            return
        refrescar(forzar=False)
        ventana_pedidos.after(INTERVALO_MS, _auto_refrescar)
    except tk.TclError:
        pass


def _aplicar_estilo(widget):
    estilo = ttk.Style(widget)
    estilo.theme_use("clam")
    estilo.configure("MisPedidos.Treeview", font=("Segoe UI", 9), rowheight=26,
                     background="#ffffff", fieldbackground="#ffffff", borderwidth=0)
    estilo.configure("MisPedidos.Treeview.Heading", font=("Segoe UI", 9, "bold"),
                     background=COLOR_MORADO, foreground="white", relief="flat", padding=(6, 5))
    estilo.map("MisPedidos.Treeview.Heading", background=[("active", COLOR_MORADO)])
    estilo.map("MisPedidos.Treeview", background=[("selected", "#e7f5ff")],
               foreground=[("selected", "black")])


def abrir(usuario):
    """Abre (o trae al frente) la ventana de pedidos del usuario que inicio sesion."""
    global ventana_pedidos
    if _ventana_abierta():
        _estado["usuario"] = usuario
        ventana_pedidos.lift()
        refrescar()
        return

    while not cola_pedidos.empty():
        cola_pedidos.get_nowait()

    v = tk.Toplevel()
    ventana_pedidos = v
    v.title("Mis pedidos")
    v.geometry("480x600")
    v.minsize(440, 560)
    v.configure(bg="white")
    _estado.clear()
    _estado["usuario"] = usuario
    _estado["datos"] = {}
    _estado["pendiente"] = False

    tk.Label(v, text="Mis pedidos", font=("Arial", 14, "bold"), bg="white").pack(pady=(12, 0))
    _estado["resumen"] = tk.Label(v, text="", bg="white", fg=COLOR_GRIS, font=("Segoe UI", 9))
    _estado["resumen"].pack()
    _estado["vacio"] = tk.Label(v, text="", bg="white", fg=COLOR_GRIS, font=("Segoe UI", 10))
    _estado["vacio"].pack()

    # lista de pedidos del cliente
    marco = tk.Frame(v, bg="white")
    marco.pack(fill="x", padx=16, pady=(8, 0))
    _aplicar_estilo(marco)
    columnas = (("pedido", "PEDIDO", 60, "center"), ("fecha", "FECHA", 120, "center"),
                ("estado", "ESTADO", 110, "w"), ("total", "TOTAL", 80, "e"))
    tabla = ttk.Treeview(marco, columns=[c[0] for c in columnas], show="headings", height=4,
                         selectmode="browse", style="MisPedidos.Treeview")
    for clave, texto, ancho, ancla in columnas:
        tabla.heading(clave, text=texto)
        tabla.column(clave, width=ancho, anchor=ancla)
    tabla.tag_configure("par", background="#ffffff")
    tabla.tag_configure("impar", background="#e0e0e0")
    tabla.tag_configure("cancelado", foreground=COLOR_ROJO)
    tabla.tag_configure("entregado", foreground=COLOR_VERDE)
    scroll = ttk.Scrollbar(marco, orient="vertical", command=tabla.yview)
    tabla.configure(yscrollcommand=scroll.set)
    scroll.pack(side="right", fill="y")
    tabla.pack(side="left", fill="x", expand=True)
    _estado["tabla"] = tabla

    # detalle del pedido seleccionado
    tk.Frame(v, bg=COLOR_LINEA, height=1).pack(fill="x", padx=16, pady=(12, 8))
    encabezado = tk.Frame(v, bg="white")
    encabezado.pack(fill="x", padx=16)
    _estado["titulo"] = tk.Label(encabezado, text="", bg="white", font=("Segoe UI", 11, "bold"))
    _estado["titulo"].pack(side="left")
    _estado["estado"] = tk.Label(encabezado, text="", bg="white", font=("Segoe UI", 11, "bold"))
    _estado["estado"].pack(side="right")

    pasos = tk.Canvas(v, width=440, height=58, bg="white", highlightthickness=0)
    pasos.pack(padx=16, pady=(6, 0))
    _estado["pasos"] = pasos

    _estado["descripcion"] = tk.Label(v, text="", bg="white", fg=COLOR_GRIS, font=("Segoe UI", 9),
                                      wraplength=430, justify="left", anchor="w")
    _estado["descripcion"].pack(fill="x", padx=16, pady=(0, 6))

    # botones abajo
    botones = tk.Frame(v, bg="white")
    botones.pack(side="bottom", fill="x", padx=16, pady=(0, 12))
    tk.Button(botones, text="Cerrar", command=v.destroy, bg="#6c757d", fg="white",
              activebackground="#6c757d", activeforeground="white", relief="flat", bd=0,
              font=("Segoe UI", 10), padx=10, pady=5, cursor="hand2").pack(side="right")
    tk.Button(botones, text="Actualizar", command=refrescar, bg=COLOR_MORADO, fg="white",
              activebackground="#5a1a85", activeforeground="white", relief="flat", bd=0,
              font=("Segoe UI", 10), padx=10, pady=5, cursor="hand2").pack(side="right", padx=(0, 6))

    texto = tk.Text(v, height=10, font=("Segoe UI", 9), bg="#F7F7F7", relief="flat", wrap="word",
                    state="disabled", padx=8, pady=6)
    texto.pack(fill="both", expand=True, padx=16, pady=(0, 10))
    _estado["texto"] = texto

    tabla.bind("<<TreeviewSelect>>", lambda e: _al_seleccionar())

    refrescar()
    v.after(150, _revisar_cola)
    v.after(INTERVALO_MS, _auto_refrescar)
    v.lift()
    v.focus_force()


def _al_seleccionar():
    numero = _numero_seleccionado()
    if numero is not None:
        _mostrar_detalle(numero)
