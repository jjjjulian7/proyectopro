import socket
import json
import threading
import time
from tkinter import messagebox
HOST = "127.0.0.1"
PORT = 65433

conexion=None
c=False
# conexiones hacia el servidor, se hace en un hilo para que no se congele la interfaz
conexion_reserva=None
conexion_reponer=None
conexion_vaciar=None
conexion_venta=None
conexion_deseos=None   
conexion_lista=None   
conexion_ia=None  
conexion_aviso=None    
conexion_pedidos=None
conexion_cupon=None
identificador=None     

def conectar_interfaz_reserva(conexion):
    global conexion_reserva
    conexion_reserva = conexion

def conectar_interfaz_reponer(conexion):
    global conexion_reponer
    conexion_reponer = conexion

def conectar_interfaz_vaciar(conexion):
    global conexion_vaciar
    conexion_vaciar = conexion

def conectar_interfaz_deseos(conexion):
    global conexion_deseos
    conexion_deseos = conexion

def conectar_interfaz_lista(conexion):
    global conexion_lista
    conexion_lista = conexion

def conectar_interfaz_aviso(conexion):
    global conexion_aviso
    conexion_aviso = conexion

def conectar_interfaz_ia(conexion):
    global conexion_ia
    conexion_ia = conexion

def identificarse(id_usuario):
    
    global identificador
    identificador = id_usuario
    if conexion is not None:
        try:
            enviar({'type':'identificarse','rut':identificador})
        except OSError:
            pass

def conectar_interfaz_venta(conexion):
    global conexion_venta
    conexion_venta = conexion

def conectar_interfaz_envios(conexion):
    global conexion_envios
    conexion_envios = conexion

def conectar_interfaz_pedidos(conexion):
    global conexion_pedidos
    conexion_pedidos = conexion

def conectar_interfaz_cupon(conexion):
    global conexion_cupon
    conexion_cupon = conexion
    
def conectar():
    
    global conexion , c #se ocupa variables globales porque despues se ocupara el socket conexion para mandar la info
    while not c:
        intento=socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            intento.settimeout(5)
            intento.connect((HOST,PORT))
            intento.settimeout(None)
            print ("se conecto correctamente")
            conexion=intento
            c=True
            if identificador is not None:   
                try:
                    enviar({'type':'identificarse','rut':identificador})
                except OSError:
                    pass
            hilo_recibir=threading.Thread(target=recibir,args=(intento,),daemon=True)
            hilo_recibir.start()
            # pide las tarifas apenas se conecta al servidor
            enviar({'type': 'obtener_envios'})
        except OSError:
            intento.close()
            time.sleep(3)
            print("no se pudo conectar con el administrador")

def enviar(dato):
    if conexion is None:
        messagebox.showwarning("no se puede mandar al server", "no conexion con servidor")
        return False
    mensaje_transformado=json.dumps(dato)
    mensaje_transformado+='\n'
    conexion.sendall(mensaje_transformado.encode('utf-8'))
    return True

def recibir(socket_conexion):
    bufer=''
    while True:
        mensaje=socket_conexion.recv(4096)
        if not mensaje:
            break
        bufer+=mensaje.decode('utf-8')
        while '\n' in bufer:
            mensaje_completo,bufer=bufer.split('\n',1)
            if not mensaje_completo.strip():
                continue
            try:
                dato=json.loads(mensaje_completo)
            except json.JSONDecodeError:
                continue
            tipo=dato.get('type')
            if tipo=='reservar_stock':
                ok=dato.get('ok')
                mensaje=dato.get('mensaje')
                id_producto=dato.get('id_producto')
                cantidad=dato.get('cantidad')
                nombre=dato.get('nombre')
                precio=dato.get('precio')
                if conexion_reserva is not None:
                    conexion_reserva(ok,mensaje,id_producto,cantidad,nombre,precio)
            elif tipo=='reponer_stock':
                ok=dato.get('ok')
                id_producto=dato.get('id_producto')
                cantidad=dato.get('cantidad')
                mensaje=dato.get('mensaje')
                if conexion_reponer is not None:
                    conexion_reponer(ok, id_producto, cantidad, mensaje)
            elif tipo=='vaciar_carrito':
                ok=dato.get('ok')
                mensaje=dato.get('mensaje')
                if conexion_vaciar is not None:
                    conexion_vaciar(ok, mensaje)
            elif tipo=='registrar_venta':
                ok=dato.get('ok')
                mensaje=dato.get('mensaje')
                recibo_id=dato.get('recibo_id')
                if conexion_venta is not None:
                    conexion_venta(ok, mensaje, recibo_id)
            elif tipo=='obtener_envios':
                if conexion_envios is not None:
                    conexion_envios(dato)
            elif tipo in ('agregar_deseo','suscribir_reposicion'):
                if conexion_deseos is not None:
                    conexion_deseos(tipo, dato.get('ok'), dato.get('mensaje'))
            elif tipo=='mi_lista':
                if conexion_lista is not None:
                    conexion_lista(dato)
            elif tipo=='aviso':
                if conexion_aviso is not None:
                    conexion_aviso(dato)
            elif tipo=='consulta_ia':
                ok=dato.get('ok')
                respuesta=dato.get('respuesta')
                recomendados=dato.get('recomendados', [])
                print("Respuesta recibida del asistente IA:", respuesta)
                if conexion_ia is not None:
                    conexion_ia(ok, respuesta, recomendados)
            elif tipo=='mis_pedidos':
                if conexion_pedidos is not None:
                    conexion_pedidos(dato)
            elif tipo=='validar_cupon':
                if conexion_cupon is not None:
                    conexion_cupon(dato.get('ok'), dato.get('resultado'))
                

def dato_envia(dato):
    tipo=dato.get('type')
    nombre_u=dato.get('nombre_u')
    if tipo == 'reservar_stock':
        id_producto=dato.get('id_producto')
        cantidad=dato.get('cantidad')
        nombre=dato.get('nombre')
        enviar({'type':'reservar_stock',
            'id_producto':id_producto,
                    'cantidad':cantidad,
                    'nombre':nombre,
                    'nombre_u':nombre_u})
    elif tipo =='reponer_stock':
        id_producto=dato.get('id_producto')
        cantidad=dato.get('cantidad')
        enviar({'type':'reponer_stock',
            'id_producto':id_producto,
                'cantidad':cantidad,
                'nombre_u':nombre_u})
    elif tipo == 'vaciar_carrito':
        productos=dato.get('productos', [])
        enviar({'type':'vaciar_carrito', 'productos':productos,'nombre_u':nombre_u})
    elif tipo == 'registrar_venta':
        enviar({'type':'registrar_venta',
                'cliente':dato.get('cliente'),
                'fecha':dato.get('fecha'),
                'items':dato.get('items'),
                'total':dato.get('total'),
                'despacho':dato.get('despacho'),
                'codigo_cupon':dato.get('codigo_cupon'),
                'nombre_u':nombre_u})
    elif tipo == 'obtener_envios':
        enviar({'type': 'obtener_envios'})
    elif tipo == 'consulta_ia':
        enviar({'type': 'consulta_ia',
                'pregunta': dato.get('pregunta'),
                'nombre_u': nombre_u})
    elif tipo in ('agregar_deseo','suscribir_reposicion'):
        enviar({'type': tipo,
                'rut': dato.get('rut'),
                'id_producto': dato.get('id_producto')})
    elif tipo == 'mi_lista':
        enviar({'type': 'mi_lista', 'rut': dato.get('rut')})
    elif tipo == 'quitar_deseo':
        enviar({'type': 'quitar_deseo',
                'rut': dato.get('rut'),
                'id_producto': dato.get('id_producto')})
    elif tipo == 'mis_pedidos':
        enviar({'type': 'mis_pedidos', 'cliente': dato.get('cliente')})
    elif tipo == 'validar_cupon':
        enviar({'type': 'validar_cupon', 'codigo': dato.get('codigo')})