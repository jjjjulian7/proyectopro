# MaulenMarket - Tienda Online

Sistema de tienda online y gestion de inventario en Python usando tkinter, sqlite3, sockets e hilos (solo librerias estandar de Python).

## Integrantes
- Cristobal Maulen --> CristobalMaulen
- Jose Cofre --> JoseCofreV
- Julian Correa --> jjjjulian7
- Sebastian Leon --> sleon00

## Requisitos
- Python 3 instalado (con `tkinter` y `sqlite3` incluidos).
- No requiere instalar librerias externas (`pip`).

## Configuracion antes de ejecutar

### 1. API Key de Gemini (Asistente IA)
La clave de la API no se sube al repositorio por seguridad (esta bloqueada en `.gitignore`). Se puede configurar de cualquiera de estas dos formas:
- **Archivo `api_key.txt`:** en la carpeta raiz del proyecto (`proyectopro/`), crea `api_key.txt` y pega dentro solo tu API key de Gemini.
- **Variable de entorno:** definir `GEMINI_API_KEY` con tu clave.

*(Si usas `ejecutar.bat` o `ejecutar.sh` y no encuentra la clave, te pedira pegarla antes de abrir el programa).*

### 2. IP de conexion (`HOST`)
Por defecto viene configurado `HOST = "127.0.0.1"` (localhost) en:
- `Server_ProgProyV2.py`
- `interfaz/Client_ProyProgV2.py`

- **En un mismo computador:** funciona directo sin cambiar nada.
- **En dos computadores distintos en la misma red:** revisa la IPv4 del computador servidor (con `ipconfig` en Windows o `ip a` en Linux) y pon esa IP en `HOST` en ambos archivos (puerto `65433`).

## Como ejecutar
Importante: ejecutar siempre desde la carpeta raiz del proyecto (`proyectopro/`) para que carguen bien las imagenes de `imagenes/` y las bases de datos.

### Opcion rapida (ejecutable)
- En Windows: doble clic en `ejecutar.bat`.
- En Linux / Mac / Git Bash:
  ```bash
  chmod +x ejecutar.sh
  ./ejecutar.sh
  ```

### Opcion manual (por separado)
1. Primero ejecuta la ventana de administrador (que levanta automaticamente el servidor):
   ```bash
   python Main_admin.py
   ```
   *(En Windows tambien puedes usar `py Main_admin.py`, o correr `Server_ProgProyV2.py` aparte si quieres ver la consola del servidor sola).*

2. Luego ejecuta la tienda del cliente:
   ```bash
   python Main_interfaz.py
   ```

## Funcionalidades principales
- **Cliente:** catalogo con filtros y busqueda, carrito con temporizador de expiracion y aviso a 1 minuto, cupones de descuento, calculo de despacho por region, lista de deseos/avisos de reposicion y chat con Asistente IA (`ventana_chat.py`) con botones para agregar productos recomendados al carrito.
- **Admin:** gestion de inventario y estadisticas, creacion de cupones, configuracion de tarifas de envio, visualizacion de ventas/carritos y seguimiento de estado de pedidos.
