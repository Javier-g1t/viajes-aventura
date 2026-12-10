#correr en el terminal antes de
#source myenv/bin/activate
#leo qhen problemas con linux 

import getpass
import sys

try:
    import msvcrt          # Windows
except ImportError:
    import termios, tty    # Linux / Mac


from decimal import Decimal, InvalidOperation
from datetime import datetime, date

from configuracion.conexion import Conexion

from modelos.usuario import Usuario
from modelos.rol import Rol
from modelos.permiso import Permiso
from modelos.destino import Destino
from modelos.paquete_turistico import PaqueteTuristico
from modelos.reserva import Reserva


#========================================================================== GESTIÓN ROLES ==========================================================================

# roles que el sistema necesita para funcionar (no se pueden eliminar)
ROLES_BASE = ('Administrador', 'Agente', 'Cliente')

#===============================
#      LISTAR ROLES
#===============================

def listar_roles(db):
    print('\n--- LISTA DE ROLES ---')

    roles = Rol.listar_todos()

    if not roles:
        print('No hay roles registrados.')
        return

    for r in roles:
        permisos = ', '.join(p._nombre_permiso for p in r._permisos) or 'Sin permisos'
        print(f'ID: {r._id_rol} | {r._nombre_rol} | {r._descripcion_rol or "Sin descripción"}')
        print(f'   Permisos: {permisos}')

#===============================
#       ELEGIR ROL
#===============================

def _elegir_rol(db):
    """Pide un nombre y devuelve el objeto Rol, o None si no existe."""
    nombre = pedir_obligatorio(
        'Nombre del rol: ',
        'El nombre del rol es obligatorio.'
    )

    rol = Rol.buscar_por_nombre(nombre)

    if rol is None:
        print('No existe ese rol.')

    return rol

#===============================
#       CREAR ROL
#===============================

def crear_rol(db):
    print('\n--- CREAR ROL ---')

    nombre = pedir_obligatorio(
        'Nombre del nuevo rol: ',
        'El nombre del rol es obligatorio.'
    )

    if Rol.buscar_por_nombre(nombre) is not None:
        print('Ya existe un rol con ese nombre.')
        return None

    descripcion = input('Descripción del rol (opcional): ').strip()

    rol = Rol(None, nombre, descripcion, db=db)

    if rol.crear_rol():
        print(f"Rol '{rol._nombre_rol}' creado con id {rol._id_rol}.")
        return rol

    print('No se pudo crear el rol.')
    return None

#===============================
#       ASIGNAR PERMISO A ROL
#===============================

def asignar_permiso_rol(db):
    print('\n--- ASIGNAR PERMISO A ROL ---')

    rol = _elegir_rol(db)
    if rol is None:
        return

    actuales = ', '.join(p._nombre_permiso for p in rol._permisos) or 'Ninguno'
    print(f'Permisos actuales de {rol._nombre_rol}: {actuales}')

    disponibles = [
        p._nombre_permiso for p in Permiso.listar_todos()
        if all(p._id_permiso != q._id_permiso for q in rol._permisos)
    ]

    if not disponibles:
        print('Este rol ya tiene todos los permisos existentes.')
        return

    print('Permisos que se pueden asignar:')
    for nombre in disponibles:
        print(f'  - {nombre}')

    nombre_permiso = pedir_obligatorio(
        'Nombre del permiso a asignar: ',
        'El nombre del permiso es obligatorio.'
    )

    permiso = Permiso.buscar_por_nombre(nombre_permiso)

    if permiso is None:
        print('No existe ese permiso.')
        return

    if rol.asignar_permiso(permiso):
        print(f"Permiso '{permiso._nombre_permiso}' asignado a '{rol._nombre_rol}'.")
    else:
        print('No se pudo asignar el permiso (¿el rol ya lo tenía?).')

#===============================
#       REVOCAR PERMISO DE ROL
#===============================

def revocar_permiso_rol(db):
    print('\n--- REVOCAR PERMISO DE ROL ---')

    rol = _elegir_rol(db)
    if rol is None:
        return

    if not rol._permisos:
        print('Ese rol no tiene permisos asignados.')
        return

    print(f'Permisos de {rol._nombre_rol}:')
    for p in rol._permisos:
        print(f'  - {p._nombre_permiso}')

    nombre_permiso = pedir_obligatorio(
        'Nombre del permiso a revocar: ',
        'El nombre del permiso es obligatorio.'
    )

    permiso = next(
        (p for p in rol._permisos if p._nombre_permiso == nombre_permiso),
        None
    )

    if permiso is None:
        print('Ese rol no tiene ese permiso.')
        return

    # evita que el sistema se quede sin nadie que pueda administrar roles
    if rol._nombre_rol == 'Administrador' and nombre_permiso in ('rol.gestionar', 'usuario.gestionar'):
        print('No se puede quitar ese permiso al rol Administrador.')
        return

    if rol.revocar_permiso(permiso):
        print(f"Permiso '{nombre_permiso}' revocado de '{rol._nombre_rol}'.")
    else:
        print('No se pudo revocar el permiso.')

#===============================
#       ELIMINAR ROL
#===============================

def eliminar_rol(db):
    print('\n--- ELIMINAR ROL ---')

    rol = _elegir_rol(db)
    if rol is None:
        return

    if rol._nombre_rol in ROLES_BASE:
        print('Los roles base del sistema no se pueden eliminar.')
        return

    if rol._permisos:
        print('Primero debe revocar todos los permisos de este rol.')
        return

    if input(
        f"¿Eliminar el rol '{rol._nombre_rol}'? Esta acción no se puede deshacer (S/N): "
    ).strip().lower() != 's':
        print('Operación cancelada.')
        return

    if rol.eliminar_rol():
        print('Rol eliminado.')
    else:
        print('No se pudo eliminar el rol (¿hay usuarios que lo tienen asignado?).')

#========================================================================== GESTIÓN PERMISOS ==========================================================================

#==============================
#      LISTAR PERMISOS
#==============================

def listar_permisos(db):
    print('\n--- LISTA DE PERMISOS ---')

    permisos = Permiso.listar_todos()

    if not permisos:
        print('No hay permisos registrados.')
        return

    for p in permisos:
        print(f'ID: {p._id_permiso} | {p._nombre_permiso} | {p._descripcion_permiso or "Sin descripción"}')

#===============================
#       CREAR PERMISO
#===============================

def crear_permiso(db):
    print('\n--- CREAR PERMISO ---')

    nombre = pedir_obligatorio(
        'Nombre del nuevo permiso (ej: destino.crear): ',
        'El nombre del permiso es obligatorio.'
    )

    if Permiso.buscar_por_nombre(nombre) is not None:
        print('Ya existe un permiso con ese nombre.')
        return None

    descripcion = input('Descripción del permiso (opcional): ').strip()

    permiso = Permiso(None, nombre, descripcion, db=db)

    if permiso.crear_permiso():
        print(f"Permiso '{permiso._nombre_permiso}' creado con id {permiso._id_permiso}.")
        return permiso

    print('No se pudo crear el permiso.')
    return None

#===============================
#       ELIMINAR PERMISO
#===============================

def eliminar_permiso(db):
    print('\n--- ELIMINAR PERMISO ---')

    nombre = pedir_obligatorio(
        'Nombre del permiso a eliminar: ',
        'El nombre del permiso es obligatorio.'
    )

    permiso = Permiso.buscar_por_nombre(nombre)

    if permiso is None:
        print('No existe ese permiso.')
        return

    # un permiso asignado a un rol no se puede borrar (llave foránea)
    roles_con_permiso = [
        r._nombre_rol for r in Rol.listar_todos()
        if any(p._id_permiso == permiso._id_permiso for p in r._permisos)
    ]

    if roles_con_permiso:
        print(
            "Ese permiso está asignado a: "
            f"{', '.join(roles_con_permiso)}. Primero revóquelo de esos roles."
        )
        return

    if input(
        f"¿Eliminar el permiso '{permiso._nombre_permiso}'? (S/N): "
    ).strip().lower() != 's':
        print('Operación cancelada.')
        return

    if permiso.eliminar_permiso():
        print('Permiso eliminado.')
    else:
        print('No se pudo eliminar el permiso.')

#========================================================================== INGRESO PERMISOS Y ROLES ==========================================================================

#======================================
#       INGRESO ROLES Y PERMISOS
#======================================

def ingreso_roles_y_permisos(db):
    nombres_permisos = [
        'destino.crear', 'destino.editar', 'destino.eliminar', 'destino.listar',
        'paquete.crear', 'paquete.editar', 'paquete.eliminar', 'paquete.consultar',
        'reserva.crear', 'reserva.cancelar_propia', 'reserva.cancelar_cualquiera',
        'reserva.modificar_estado', 'reserva.consultar_propia', 'reserva.consultar_todas',
        'usuario.gestionar', 'rol.gestionar'
    ]

    permisos = {}
    for nombre in nombres_permisos:
        permiso = Permiso.buscar_por_nombre(nombre)
        if permiso is None:
            permiso = Permiso(None, nombre, '', db=db)
            permiso.crear_permiso()
        permisos[nombre] = permiso

    #===============================
    #       OBTIENE O CREA ROL
    #===============================

    def obtener_o_crear_rol(nombre, descripcion):
        rol = Rol.buscar_por_nombre(nombre)
        if rol is None:
            rol = Rol(None, nombre, descripcion, db=db)
            rol.crear_rol() 
        return rol

    admin = obtener_o_crear_rol('Administrador', 'Control total del sistema')
    agente = obtener_o_crear_rol('Agente', 'Gestiona catálogo y reservas')
    cliente = obtener_o_crear_rol('Cliente', 'Usuario final que reserva paquetes')

    for nombre in nombres_permisos:
        admin.asignar_permiso(permisos[nombre])

    for nombre in ['destino.crear', 'destino.editar', 'destino.listar',
                'paquete.crear', 'paquete.editar', 'paquete.consultar',
                'reserva.crear', 'reserva.cancelar_cualquiera',
                'reserva.modificar_estado', 'reserva.consultar_todas']:
        agente.asignar_permiso(permisos[nombre])

    for nombre in ['destino.listar', 'paquete.consultar', 'reserva.crear',
                'reserva.cancelar_propia', 'reserva.consultar_propia']:
        cliente.asignar_permiso(permisos[nombre])

    print('Roles y permisos base cargados.')

#========================================================================== CONFIGURACIÓN USUARIO ==========================================================================

#===============================
#       CONFIGURACIÓN
#===============================

MIN__nombre_usuario = 4
MAX__nombre_usuario = 20

MIN__contrasena = 8

#=======================================================
#       LEER TECLA (OCUPADA EN CONTRASENA OCULTA)
#=======================================================

def _leer_tecla():
    if sys.platform == "win32":
        return msvcrt.getwch()

    fd = sys.stdin.fileno()
    config_anterior = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        return sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, config_anterior)

#===============================
#       CONTRASENA OCULTA
#===============================

def pedir__contrasena(mensaje):
    return getpass.getpass(mensaje)

#===============================
#       VALIDACIÓN USUARIO
#===============================

def limpiar__nombre_usuario(_nombre_usuario):
    _nombre_usuario = _nombre_usuario.strip()
    _nombre_usuario = "".join(_nombre_usuario.split())
    return _nombre_usuario


def validar__nombre_usuario(_nombre_usuario):
    if not _nombre_usuario:
        print("El nombre de usuario es obligatorio.")
        return False

    if len(_nombre_usuario) < MIN__nombre_usuario:
        print(
            f"El nombre de usuario debe tener al menos "
            f"{MIN__nombre_usuario} caracteres."
        )
        return False

    if len(_nombre_usuario) > MAX__nombre_usuario:
        print(
            f"El nombre de usuario no puede superar "
            f"{MAX__nombre_usuario} caracteres."
        )
        return False

    return True

def validar__contrasena(_contrasena):
    if len(_contrasena) < MIN__contrasena:
        print(
            f"La contraseña debe tener al menos "
            f"{MIN__contrasena} caracteres."
        )
        return False

    if not any(
        caracter.isupper()
        for caracter in _contrasena
    ):
        print(
            "La contraseña debe contener "
            "al menos una letra mayúscula."
        )
        return False

    if not any(
        caracter.isdigit()
        for caracter in _contrasena
    ):
        print(
            "La contraseña debe contener "
            "al menos un número."
        )
        return False

    return True

#================================
#       REGISTRO DE USUARIO
#================================

def registrar_usuario(usuario):
    print("\n--- REGISTRARSE ---")

    _nombre_usuario = input("Nombre de usuario: ")
    _nombre_usuario = limpiar__nombre_usuario(_nombre_usuario)

    if not validar__nombre_usuario(_nombre_usuario):
        return None

    usuario_existente = (
        Usuario.buscar_por_nombre(
            _nombre_usuario
        )
    )

    if usuario_existente is not None:
        print("Ese nombre de usuario ya existe.")
        return None

    _contrasena = pedir__contrasena("Contraseña: ").strip()

    if not _contrasena:
        print("La contraseña es obligatoria.")
        return None

    if not validar__contrasena(
        _contrasena
    ):
        return None

    confirmar__contrasena = pedir__contrasena(
        "Repita la contraseña: "
    ).strip()

    if _contrasena != confirmar__contrasena:
        print("Las contraseñas no coinciden.")
        return None

    try:
        usuario = Usuario(
            _id_usuario = None,
            _nombre_usuario = _nombre_usuario,
            _contrasena =_contrasena,
        )
    except ValueError as error:
        print(error)
        return None

    if not usuario.crear_usuario():
        print("No fue posible registrar el usuario.")
        return None

    rol_usuario = Rol.buscar_por_nombre("Cliente")  

    if rol_usuario is None:
        print("Usuario creado, pero no se encontró el rol por defecto.")
        return usuario

    if usuario.asignar_rol_por_nombre(rol_usuario._nombre_rol):
        print(f"Rol '{rol_usuario._nombre_rol}' asignado a {usuario._nombre_usuario}.")
    else:
        print("Usuario creado, pero no fue posible asignarle el rol.")

    return usuario

#===============================
#      INICIO DE SESIÓN
#===============================

def iniciar_sesion(usuario):
    print("\n--- INICIAR SESIÓN ---")

    _nombre_usuario = input("Nombre de usuario: ")
    _nombre_usuario = limpiar__nombre_usuario(_nombre_usuario)

    _contrasena = pedir__contrasena("Contraseña: ").strip()

    usuario = Usuario.buscar_por_nombre(_nombre_usuario)

    if usuario is None:
        print("Usuario o contraseña incorrectos.")
        return None

    if usuario._bloqueado:
        print("La cuenta está bloqueada. Contacte a un administrador.")
        return None

    autenticado = usuario.autenticar_contrasena(_contrasena)
    # ya no hace falta guardar aparte: autenticar_contrasena() ya llama
    # a guardar_cambios() internamente cada vez que actualiza intentos/bloqueo/acceso

    if autenticado:
        print("             ")
        print(f"Bienvenido, {usuario._nombre_usuario}.")
        return usuario
    

    if usuario._bloqueado:
        print("La cuenta fue bloqueada por demasiados intentos fallidos.")
    else:
        print(
            "Usuario o contraseña incorrectos. "
            f"Intentos fallidos: {usuario._intentos_fallidos}/3"
        )

    return None

#===============================
#       CAMBIAR CONTRASEÑA
#===============================

def cambiar_contrasena_usuario(usuario, nueva_contrasena):
    if usuario.cambiar_contrasena(nueva_contrasena):
        print(
            f"Contraseña de '{usuario._nombre_usuario}' "
            "actualizada correctamente."
        )
        return True

    print("No fue posible cambiar la contraseña.")
    return False

#======================================
#       CAMBIAR CONTRASEÑA MENÚ 
#======================================

def cambiar_contrasena_menu():
    print("\n--- CAMBIAR CONTRASEÑA ---")

    _nombre_usuario = limpiar__nombre_usuario(input("Nombre de usuario: "))
    usuario = Usuario.buscar_por_nombre(_nombre_usuario)

    if usuario is None:
        print("Usuario no encontrado.")
        return False

    if usuario._bloqueado:
        print("La cuenta está bloqueada.")
        return False

    contrasena_actual = pedir__contrasena("Contraseña actual: ").strip()

    # autenticar_contrasena() ya guarda intentos fallidos / bloqueo / acceso
    if not usuario.autenticar_contrasena(contrasena_actual):
        print("La contraseña actual es incorrecta.")
        return False

    nueva_contrasena = pedir__contrasena("Nueva contraseña: ").strip()

    if not validar__contrasena(nueva_contrasena):
        return False

    confirmar = pedir__contrasena("Repita la nueva contraseña: ").strip()

    if nueva_contrasena != confirmar:
        print("Las contraseñas no coinciden.")
        return False

    return cambiar_contrasena_usuario(usuario, nueva_contrasena)

#===============================
#       REQUIERE PERMISO   
#===============================

def requiere_permiso(usuario, nombre_permiso):
    if usuario.tiene_permiso(nombre_permiso):
        return True
    print(
        f'--------------------------------------------'
        f'No tienes permiso para realizar esta acción.'
        f'--------------------------------------------'
    )
    return False

#========================================================================== GESTIÓN USUARIO ==========================================================================

#=======================================
#           LISTAR USUARIOS
#=======================================

def listar_usuarios(db):
    print('\n--- LISTA DE USUARIOS ---')

    usuarios = Usuario.listar_todos()

    if not usuarios:
        print('No hay usuarios registrados.')
        return

    for u in usuarios:
        roles = ', '.join(r._nombre_rol for r in u._roles) or 'Sin roles'
        print(
            f'ID: {u._id_usuario} | {u._nombre_usuario} | '
            f'Bloqueado: {"Sí" if u._bloqueado else "No"} | '
            f'Roles: {roles}'
        )

#=======================================
#       ELEGIR A USUARIO
#=======================================

def _elegir_usuario(db):
    """Pide un nombre y devuelve el objeto Usuario, o None si no existe."""
    nombre = pedir_obligatorio(
        'Nombre de usuario: ',
        'El nombre de usuario es obligatorio.'
    )

    usuario = Usuario.buscar_por_nombre(nombre)

    if usuario is None:
        print('No existe ese usuario.')

    return usuario

#=======================================
#       BUSCAR A USUARIO
#=======================================

def buscar_usuario_admin(db):
    print('\n--- BUSCAR USUARIO ---')

    usuario = _elegir_usuario(db)
    if usuario is None:
        return

    roles = ', '.join(r._nombre_rol for r in usuario._roles) or 'Sin roles'
    print(
        f'\nID: {usuario._id_usuario}\n'
        f'Nombre: {usuario._nombre_usuario}\n'
        f'Bloqueado: {"Sí" if usuario._bloqueado else "No"}\n'
        f'Intentos fallidos: {usuario._intentos_fallidos}\n'
        f'Último acceso: {usuario._ultimo_acceso}\n'
        f'Roles: {roles}'
    )

#======================================= 
#       BLOQUEAR USUARIO 
#=======================================

def bloquear_usuario(db, usuario_sesion):
    print('\n--- BLOQUEAR USUARIO ---')

    usuario = _elegir_usuario(db)
    if usuario is None:
        return

    if usuario._id_usuario == usuario_sesion._id_usuario:
        print("No puedes bloquear tu propia cuenta")
        return

    if usuario._bloqueado:
        print('Ese usuario ya está bloqueado.')
        return

    if input(f"¿Bloquear a '{usuario._nombre_usuario}'? (S/N): ").strip().lower() != 's':
        print('Operación cancelada.')
        return

    if usuario.bloquear_cuenta():
        print('Usuario bloqueado.')
    else:
        print('No se pudo bloquear al usuario.')

#=======================================
#       DESBLOQUEAR USUARIO
#=======================================

def desbloquear_usuario(db):
    print('\n--- DESBLOQUEAR USUARIO ---')

    usuario = _elegir_usuario(db)
    if usuario is None:
        return

    if not usuario._bloqueado:
        print('Ese usuario no está bloqueado.')
        return

    if input(f"¿Desbloquear a '{usuario._nombre_usuario}'? (S/N): ").strip().lower() != 's':
        print('Operación cancelada.')
        return

    if usuario.desbloquear_cuenta():
        print('Usuario desbloqueado. Intentos fallidos reiniciados.')
    else:
        print('No se pudo desbloquear al usuario.')

#=======================================
#       ASIGNAR ROL A USUARIO
#=======================================

def asignar_rol_usuario(db):
    print('\n--- ASIGNAR ROL A USUARIO ---')

    usuario = _elegir_usuario(db)
    if usuario is None:
        return

    roles_actuales = ', '.join(r._nombre_rol for r in usuario._roles) or 'Ninguno'
    print(f'Roles actuales: {roles_actuales}')

    nombre_rol = pedir_obligatorio(
        'Nombre del rol a asignar (Administrador/Agente/Cliente): ',
        'El nombre del rol es obligatorio.'
    )

    if usuario.asignar_rol_por_nombre(nombre_rol):
        print(f"Rol '{nombre_rol}' asignado a '{usuario._nombre_usuario}'.")
    else:
        print('No se pudo asignar el rol (¿ya lo tenía, o el rol no existe?).')

#=======================================
#       REVOCAR ROL A USUARIO
#=======================================

def revocar_rol_usuario(db):
    print('\n--- REVOCAR ROL A USUARIO ---')

    usuario = _elegir_usuario(db)
    if usuario is None:
        return

    if not usuario._roles:
        print('Ese usuario no tiene roles asignados.')
        return

    print('Roles actuales:')
    for r in usuario._roles:
        print(f'  - {r._nombre_rol}')

    nombre_rol = pedir_obligatorio(
        'Nombre del rol a revocar: ',
        'El nombre del rol es obligatorio.'
    )

    if usuario.revocar_rol_por_nombre(nombre_rol):
        print(f"Rol '{nombre_rol}' revocado de '{usuario._nombre_usuario}'.")
    else:
        print('El usuario no tenía ese rol.')

#========================================================================== GESTIÓN DESTINOS ==========================================================================

#===============================
#       PEDIR OBLIGATORIO
#===============================

def pedir_obligatorio(mensaje, error):
    while True:
        valor = input(mensaje).strip()

        if valor:
            return valor
        print(error)

#===============================
#       PEDIR COSTO
#===============================

def pedir_costo():
    while True:
        costo = input('Costo del destino: ').strip().replace(',', '.')

        try:
            costo = Decimal(costo)
        except InvalidOperation:
            print('El costo debe ser un número.')
            continue

        if not costo.is_finite() or costo < 0:
            print('El costo debe ser un número mayor o igual a cero.')
            continue
        return costo

#===============================
#       AGREGA DESTINO
#===============================

def agregar_destino(db):
    print('\n--- REGISTRAR DESTINO ---')

    nombre = pedir_obligatorio(
        'Nombre del destino: ',
        'El nombre del destino es obligatorio.'
    )
    costo = pedir_costo()
    pais = pedir_obligatorio(
        'País del destino: ',
        'El país es obligatorio.'
    )
    ciudad = pedir_obligatorio(
        'Ciudad del destino: ',
        'La ciudad es obligatoria.'
    )
    descripcion = pedir_obligatorio(
        'Descripción del destino: ',
        'La descripción es obligatoria.'
    )

    while True:
        estado = input('Estado del destino (S/N): ').strip().lower()

        if estado in ('s', 'n'):
            break

        print('Ingrese S o N.')
    estado = estado == 's'

    destino = Destino(
        _id_destino=None,
        _nombre_destino=nombre,
        _costo_destino=costo,
        _pais_destino=pais,
        _ciudad_destino=ciudad,
        _descripcion_destino=descripcion,
        _estado_destino=estado,
        db=db
    )

    if destino.registrar_destino():
        print(
            f"Destino '{destino._nombre_destino}' registrado "
            f"con id {destino._id_destino}."
        )
        return destino

    print('No se pudo registrar el destino.')
    return None

#===============================
#       BUSCAR DESTINO
#===============================

def buscar_destino_disponible(db):
    print(
        "\n--- BUSCANDO... ---"
    )

    # Mostramos los destinos disponibles.
    destinos = (
        Destino.listar_destinos(db)
    )

    if not destinos:

        print(
            "No hay destinos disponibles."
        )

        return

    print("\n--- DESTINOS DISPONIBLES ---")

    for destino in destinos:

        print(
            f'ID: {destino._id_destino} | ' 
            f'Nombre: {destino._nombre_destino} | '
            f'Costo: {destino._costo_destino} | '
            f'Pais: {destino._pais_destino} | '
            f'Ciudad: {destino._ciudad_destino} | '
            f'Descripción: {destino._descripcion_destino} |'
        )

#=========================================
#       BUSCAR DESTINO A MODIFICAR
#=========================================

def elegir_destino(db, solo_activos = False):
    estado = True if solo_activos else None
    destinos = Destino.listar_destinos(db, estado)
    if not destinos:
        print('No hay destinos disponibles.')
        return None

    for destino in destinos:
        print(
            f'ID: {destino._id_destino} | '
            f'Nombre: {destino._nombre_destino} | '
            f'Costo actual: {destino._costo_destino} | '
            f'Estado: {"Activo" if destino._estado_destino else "Inactivo"}'
        )

    try:        id_elegido = int(input('\nId del destino: '))
    except ValueError:
        print('El id debe ser un número.')
        return None

    for destino in destinos:
        if destino._id_destino == id_elegido:
            return destino

    print('Ese destino no está en la lista.')
    return None

#===============================
#       MODIFICAR COSTO 
#===============================

def modificar_costo_destino(db):
    print('\n--- MODIFICAR COSTO DE DESTINO ---')

    destino = elegir_destino(db)
    if destino is None:
        return False

    print(
        f"\nCosto actual de '{destino._nombre_destino}': "
        f"{destino._costo_destino}"
    )
    nuevo_costo = pedir_costo()

    if nuevo_costo == destino._costo_destino:
        print('El nuevo costo es igual al actual. No hay cambios.')
        return False

    if destino.modificar_costo_destino(nuevo_costo):
        print(f"Costo actualizado correctamente: {nuevo_costo}")
        return True

    print('No se pudo actualizar el costo.')
    return False

#======================================
#       PEDIR ESTADO OBLIGATORIO
#======================================

def pedir_estado():
    while True:
        estado = input(
            'Nuevo estado del destino (S = activo / N = inactivo): '
        ).strip().lower()

        if estado in ('s', 'n'):
            return estado == 's'
        print('Ingrese S o N.')

#===============================
#       MODIFICAR ESTADO
#===============================

def modificar_estado_destino(db):
    print('\n--- MODIFICAR ESTADO DE DESTINO ---')
    # se listan activos e inactivos, para poder reactivar uno desactivado
    destino = elegir_destino(db, solo_activos=False)

    if destino is None:
        return False
    nuevo_estado = pedir_estado()

    if nuevo_estado == bool(destino._estado_destino):
        print('El destino ya tiene ese estado. No hay cambios.')
        return False

    if destino.modificar_estado_destino(nuevo_estado):
        texto = 'activo' if nuevo_estado else 'inactivo'
        print(f"El destino '{destino._nombre_destino}' ahora está {texto}.")
        return True

    print('No se pudo actualizar el estado.')
    return False

#===============================
#       REMOVER DESTINO
#===============================

def remover_destino(db):
    print("=== REMOVER DESTINO ===") 
    destinos = Destino.listar_destinos(db)

    if not destinos:
        print("No hay destinos disponibles.")
        return False

    for destino in destinos:
        print(
            f"{destino._id_destino} - {destino._nombre_destino} "
            f"({destino._ciudad_destino}, {destino._pais_destino})"
        )

    try:
        id_elegido = int(input("\nId del destino a remover: "))
    except ValueError:
        print("El id debe ser un número.")
        return False

    elegido = next(
        (d for d in destinos if d._id_destino == id_elegido),
        None
    )

    if elegido is None:
        print("Ese destino no está en la lista.")
        return False

    print("\n--ADVERTENCIA--")
    print(f"Se eliminará el destino '{elegido._nombre_destino}'.")
    print("Esta acción no se puede deshacer.")

    opcion = input("¿Desea continuar? (S/N): ").strip().lower()
    if opcion != 's':
        print("Operación cancelada.")
        return False

    if elegido.remover_destino():
        print("Destino eliminado correctamente.")
        return True
    
    print(
        "No se pudo eliminar el destino "
        "(puede estar asignado a un paquete)."
    )
    return False

#========================================================================== GESTIÓN PAQ ==========================================================================

#===============================
#      PEDIR FECHA CORRECTA
#===============================

def pedir_fecha(mensaje):
    while True:
        texto = input(mensaje).strip()
        try:
            return datetime.strptime(texto, '%d-%m-%Y').date()
        except ValueError:
            print('Fecha inválida. Use el formato DD-MM-AAAA (ej: 25-12-2026).')

#===============================
#       AGREGAR PAQUETE
#===============================

def agregar_paquete(db):
    print('\n--- REGISTRAR PAQUETE TURISTICO ---')

    nombre = pedir_obligatorio(
        'Nombre del paquete: ',
        'El nombre del paquete es obligatorio.'
    )
    fecha_inicio = pedir_fecha('Fecha de inicio (DD-MM-AAAA): ')

    while True:
        fecha_fin = pedir_fecha('Fecha de termino (DD-MM-AAAA): ')
        if fecha_fin >= fecha_inicio:
            break
        print('La fecha de termino no puede ser anterior a la de inicio.')

    while True:
        disponibilidad = input('Disponibilidad del paquete (S/N): ').strip().lower()

        if disponibilidad in ('s', 'n'):
            break

        print('Ingrese S o N.')
    disponibilidad = disponibilidad == 's'

    # Confirmación antes de guardar
    print('\nResumen:')
    print(f'  Nombre:       {nombre}')
    print(f'  Inicio:       {fecha_inicio.strftime("%d-%m-%Y")}')
    print(f'  Termino:      {fecha_fin.strftime("%d-%m-%Y")}')
    print(f'  Disponible:   {"Sí" if disponibilidad else "No"}')

    if input('¿Guardar? (S/N): ').strip().lower() != 's':
        print('Registro cancelado.')
        return None

    _paquete = PaqueteTuristico(
        _id_paquete = None,
        _nombre_paquete = nombre,
        _fecha_inicio = fecha_inicio,
        _fecha_fin = fecha_fin,
        _disponibilidad = disponibilidad,
        db=db
    )

    if _paquete.crear_paquete():
        print(
            f"Paquete '{_paquete._nombre_paquete}' registrado "
            f"con id {_paquete._id_paquete}."
        )
        return _paquete

    print('No se pudo registrar el paquete.')
    return None

#===============================
#       BUSCAR PAQUETE
#===============================

def buscar_paquetes_disponible(db):
    print(
        "\n--- BUSCANDO... ---"
    )

    # Mostramos los paquetes disponibles.
    paquetes = PaqueteTuristico.listar_disponibles(db)
    
    if not paquetes:

        print(
            "No hay paquetes disponibles."
        )

        return

    print("\n--- PAQUETES DISPONIBLES ---")

    for paquete in paquetes:

        print(
            f'ID: {paquete._id_paquete} | ' 
            f'Nombre: {paquete._nombre_paquete} | '
            f'Fecha Inicio: {paquete._fecha_inicio} | '
            f'Fecha Termino: {paquete._fecha_fin} | '
            f'Disponibilidad: {paquete._disponibilidad} | '
        )

        destinos = paquete.buscar_destinos_por_id_paquete()

        if destinos:
            print('   Destinos:')
            for destino in destinos:
                print(
                    f'   - {destino._nombre_destino} '
                    f'({destino._ciudad_destino}, {destino._pais_destino}) | '
                    f'Costo: {destino._costo_destino}'
                )
        else:
            print('   Sin destinos asignados.')

        print()

#===============================
#       PIDE NUMERO ENTERO
#===============================

def pedir_entero(mensaje, error='Ingrese un número válido.'):
    while True:
        texto = input(mensaje).strip()
        if texto.isascii() and texto.isdigit():
            return int(texto)
        print(error)

#=======================================
#       ASIGNAR DESTINO A PAQUETE
#=======================================

def asignar_destino(db):
    print('\n--- ASIGNAR DESTINO A PAQUETE ---')

    # 1. Mostrar los paquetes para elegir uno
    paquetes = PaqueteTuristico.listar_disponibles(db)

    if not paquetes:
        print('No hay paquetes disponibles.')
        return

    for p in paquetes:
        print(f'ID: {p._id_paquete} | {p._nombre_paquete}')

    id_paquete = pedir_entero('\nID del paquete: ')

    # 2. Buscar el paquete elegido dentro de la lista
    paquete = next(
        (p for p in paquetes if p._id_paquete == id_paquete),
        None
    )

    if paquete is None:
        print('Ese ID no corresponde a un paquete disponible.')
        return

    # 3. Cargar los destinos que ya tiene (para evitar duplicados)
    paquete.buscar_destinos_por_id_paquete()

    id_destino = pedir_entero('ID del destino a asignar: ')

    if any(d._id_destino == id_destino for d in paquete._destinos):
        print('Ese destino ya está asignado al paquete.')
        return

    destino = Destino(
        _id_destino=id_destino,
        _nombre_destino=None,
        _costo_destino=None,
        _pais_destino=None,
        _ciudad_destino=None,
        _descripcion_destino=None,
        db=db
    )

    # 4. Asignar
    if paquete.asignar_destino_a_paquete(destino):
        print(
            f"Destino {id_destino} asignado al paquete "
            f"'{paquete._nombre_paquete}'."
        )
    else:
        print('No se pudo asignar el destino (¿existe ese ID de destino?).')

#========================================
#       REMOVER DESTINO DE PAQUETE
#========================================

def remover_destino_paquete(db):
    print('\n--- REMOVER DESTINO DE PAQUETE ---')

    paquetes = PaqueteTuristico.listar_disponibles(db)

    if not paquetes:
        print('No hay paquetes disponibles.')
        return

    for p in paquetes:
        print(f'ID: {p._id_paquete} | {p._nombre_paquete}')

    id_paquete = pedir_entero('\nID del paquete: ')

    paquete = next(
        (p for p in paquetes if p._id_paquete == id_paquete),
        None
    )

    if paquete is None:
        print('Ese ID no corresponde a un paquete disponible.')
        return

    destinos = paquete.buscar_destinos_por_id_paquete()

    if not destinos:
        print('Este paquete no tiene destinos asignados.')
        return

    print(f"\nDestinos de '{paquete._nombre_paquete}':")
    for d in destinos:
        print(
            f'ID: {d._id_destino} | {d._nombre_destino} '
            f'({d._ciudad_destino}, {d._pais_destino})'
        )

    id_destino = pedir_entero('\nID del destino a remover: ')

    destino = next(
        (d for d in destinos if d._id_destino == id_destino),
        None
    )

    if destino is None:
        print('Ese destino no está asignado a este paquete.')
        return

    if input(
        f"¿Remover '{destino._nombre_destino}' del paquete? (S/N): "
    ).strip().lower() != 's':
        print('Operación cancelada.')
        return

    if paquete.eliminar_destino_de_paquete(destino):
        print('Destino removido del paquete.')
    else:
        print('No se pudo remover el destino.')

#==============================================
#       ACTUALIZAR FECHA FIN DE PAQUETE
#==============================================

def actualizar_fecha_fin(db):
    print('\n--- ACTUALIZAR FECHA DE TERMINO ---')

    paquetes = PaqueteTuristico.listar_todos(db)

    if not paquetes:
        print('No hay paquetes registrados.')
        return

    for p in sorted(paquetes, key=lambda p: p._id_paquete):
        print(
            f'ID: {p._id_paquete} | {p._nombre_paquete} | '
            f'Termino: {p._fecha_fin} | '
            f'Disponible: {"Sí" if p._disponibilidad else "No"}'
        )

    id_paquete = pedir_entero('\nID del paquete: ')

    paquete = next(
        (p for p in paquetes if p._id_paquete == id_paquete),
        None
    )

    if paquete is None:
        print('Ese ID no corresponde a un paquete.')
        return

    while True:
        nueva_fecha = pedir_fecha('Nueva fecha de termino (DD-MM-AAAA): ')

        if paquete._fecha_inicio and nueva_fecha < paquete._fecha_inicio:
            print('La fecha de termino no puede ser anterior a la de inicio.')
        elif nueva_fecha < date.today():
            print('La fecha de termino no puede estar en el pasado.')
        else:
            break

    if nueva_fecha == paquete._fecha_fin and paquete._disponibilidad:
        print('La fecha es la misma y el paquete ya está disponible. Sin cambios.')
        return

    print(
        f"\n'{paquete._nombre_paquete}': "
        f"{paquete._fecha_fin} -> {nueva_fecha}. "
        f"El paquete quedará disponible."
    )

    if input('¿Confirmar? (S/N): ').strip().lower() != 's':
        print('Operación cancelada.')
        return

    if paquete.actualizar_fecha_fin(nueva_fecha):
        print('Fecha actualizada y paquete disponible.')
    else:
        print('No se pudo actualizar la fecha.')

#=======================================
#       CONSULTAR COSTO PAQUETE
#=======================================

def consultar_costo_paquete(db):
    print('\n--- CONSULTAR COSTO DE PAQUETE ---')

    paquetes = PaqueteTuristico.listar_todos(db)   # o listar_disponibles, según tengas

    if not paquetes:
        print('No hay paquetes registrados.')
        return

    for p in paquetes:
        print(f'ID: {p._id_paquete} | {p._nombre_paquete}')

    id_paquete = pedir_entero('\nID del paquete: ')

    paquete = next((p for p in paquetes if p._id_paquete == id_paquete), None)

    if paquete is None:
        print('Ese ID no corresponde a un paquete.')
        return

    costo_total = paquete.calcular_costo_total()

    if not paquete._destinos:
        print('Este paquete no tiene destinos asignados.')
        return

    print(f"\nDestinos de '{paquete._nombre_paquete}':")
    for d in paquete._destinos:
        print(f'  - {d._nombre_destino}: {d._costo_destino}')

    print(f'\nCosto total del paquete (por persona): {costo_total}')

#===============================
#       ELIMINAR PAQUETE
#===============================

def remover_paquete(db):
    print('\n--- REMOVER PAQUETE TURISTICO ---')

    paquetes = PaqueteTuristico.listar_todos(db)

    if not paquetes:
        print('No hay paquetes registrados.')
        return

    for p in paquetes:
        print(
            f'ID: {p._id_paquete} | {p._nombre_paquete} | '
            f'Inicio: {p._fecha_inicio} | Termino: {p._fecha_fin} | '
            f'Disponible: {"Sí" if p._disponibilidad else "No"}'
        )

    id_paquete = pedir_entero('\nID del paquete a remover: ')

    paquete = next(
        (p for p in paquetes if p._id_paquete == id_paquete),
        None
    )

    if paquete is None:
        print('Ese ID no corresponde a un paquete.')
        return

    if input(
        f"¿Eliminar '{paquete._nombre_paquete}'? "
        f"Esta acción no se puede deshacer (S/N): "
    ).strip().lower() != 's':
        print('Operación cancelada.')
        return

    if paquete.eliminar_paquete_turistico():
        print('Paquete eliminado.')
    else:
        print('No se pudo eliminar el paquete.')

#========================================================================== GESTIÓN RESERVA ==========================================================================

#===============================
#       CREAR RESERVA
#===============================

def crear_reserva(usuario, db):
    print('\n--- REGISTRAR RESERVA ---')

    paquetes = PaqueteTuristico.listar_disponibles(db)

    if not paquetes:
        print('No hay paquetes disponibles.')
        return None

    for p in paquetes:
        print(f'ID: {p._id_paquete} | {p._nombre_paquete}')

    id_paquete = pedir_entero('\nID del paquete: ')

    paquete = next(
        (p for p in paquetes if p._id_paquete == id_paquete),
        None
    )

    if paquete is None:
        print('Ese ID no corresponde a un paquete disponible.')
        return None

    fecha_reserva = pedir_fecha('Fecha reserva (DD-MM-AAAA): ')

    # Toda reserva nueva parte como 'Activo'; solo un Agente puede cambiarla.
    estado_reserva = 'Activo'

    cantidad_personas = pedir_entero(
        'Cantidad de personas que van a asistir: ',
        'La cantidad de personas debe ser un número.'
    )

    # Confirmación antes de guardar
    print('\nResumen:')
    print(f'  Paquete:                {paquete._nombre_paquete}')
    print(f'  Fecha de reserva:       {fecha_reserva.strftime("%d-%m-%Y")}')
    print(f'  Cantidad de personas:   {cantidad_personas}')
    print(f'  Estado:                 {estado_reserva}')

    if input('¿Guardar? (S/N): ').strip().lower() != 's':
        print('Registro cancelado.')
        return None

    _reserva = Reserva(
        _id_reserva = None,
        _fecha_reserva = fecha_reserva,
        _usuario = usuario,
        _paquete = paquete,
        _estado_reserva = estado_reserva,
        _cantidad_personas = cantidad_personas,
        db=db
    )

    try:
        if _reserva.crear_reserva():
            print(
                f"Reserva del {_reserva._fecha_reserva} registrada "
                f"con id {_reserva._id_reserva}."
            )
            return _reserva
    except ValueError as error:
        print(error)
        return None

    print('No se pudo registrar la reserva.')
    return None

#===============================
#       ELEGIR RESERVAS
#===============================

def elegir_reservas(
        db, 
        usuario_sesion, 
        ver_todas, 
        estado_reserva = None
    ):
    # Solo quien tiene permiso sobre todas las reservas puede elegir otro usuario.
    # El Cliente trabaja únicamente con sus propias reservas.
    if ver_todas:
        nombre = pedir_obligatorio(
            'Nombre de usuario: ',
            'El nombre de usuario es obligatorio.'
        )
        usuario = Usuario.buscar_por_nombre(nombre)

        if usuario is None:
            print('No existe ese usuario.')
            return None
    else:
        usuario = usuario_sesion

    reservas = Reserva.buscar_reservas(usuario._id_usuario, estado_reserva)

    if not reservas:
        print('Ese usuario no tiene reservas.')
        return None

    print(f'\n Reservas de {usuario._nombre_usuario} :')
    for r in reservas:
        print(
            f'ID: {r._id_reserva} | Paquete: {r._paquete._id_paquete} | '
            f'Fecha: {r._fecha_reserva} | Estado: {r._estado_reserva} | '
            f'Personas: {r._cantidad_personas} | Monto: {r._monto_total}'
        )

    id_reserva = pedir_entero('\nID de la reserva: ')

    reserva = next(
        (r for r in reservas if r._id_reserva == id_reserva),
        None
    )

    if reserva is None:
        print('Ese ID no corresponde a una reserva de este usuario.')
    return reserva

#===============================
#      BUSCAR RESERVA
#===============================

def buscar_reservas(db, usuario):
    print('\n --- BUSCAR RESERVAS ---')
    ver_todas = usuario.tiene_permiso('reserva.consultar_todas')
    elegir_reservas(db, usuario, ver_todas)

#===============================
#      CANCELAR RESERVA
#===============================
def cancelar_reserva(db, usuario):
    print('\n--- CANCELAR RESERVA ---')

    ver_todas = usuario.tiene_permiso('reserva.cancelar_cualquiera')
    reserva = elegir_reservas(db, usuario, ver_todas)
    if reserva is None:
        return

    if reserva._estado_reserva in ('Cancelada', 'Completada'):
        print(f'La reserva ya está {reserva._estado_reserva.lower()}. No se puede cancelar.')
        return

    if input(
        f'¿Cancelar la reserva {reserva._id_reserva}? (S/N): '
    ).strip().lower() != 's' :
        print('Operación cancelada.')
        return

    if reserva.cancelar_reserva():
        print('Reserva Cancelada.')
    else:
        print('No se pudo cancelar la reserva.')

#===============================
#      MODIFICAR ESTADO
#===============================

def modificar_estado_reserva(db, usuario):
    print('\n--- MODIFICAR RESERVA ---')
    ESTADOS_VALIDOS = ('Activo', 'Confirmada', 'Cancelada', 'Completada')

    # Solo llegan aquí Agente y Administrador, que pueden ver todas las reservas.
    reserva = elegir_reservas(db, usuario, ver_todas = True)
    if reserva is None:
        return

    if reserva._estado_reserva in ('Cancelada', 'Completada'):
        print('Una reserva cancelada o completada no se puede modificar.')
        return

    print(f'\nEstado actual: {reserva._estado_reserva}')
    print('Estados disponibles:', ', '.join(ESTADOS_VALIDOS))

    while True:
        nuevo_estado = input('Nuevo estado: ').strip().capitalize()

        if nuevo_estado in ESTADOS_VALIDOS:
            break
        print('Estado invalido. Escriba uno de la lista.')

    if nuevo_estado == reserva._estado_reserva:
        print('Es el mismo estado. Sin cambios.')
        return

    if input(
        f'¿Cambiar de {reserva._estado_reserva} a {nuevo_estado}? (S/N): '
    ).strip().lower() != 's':
        print('Operación cancelada.')
        return

    estado_anterior = reserva._estado_reserva
    reserva._estado_reserva = nuevo_estado

    if reserva.actualizar_estado():
        print('Estado actualizado.')
    else:
        reserva._estado_reserva = estado_anterior
        print('No se pudo actualizar estado.')

#====================================================================================================================================================
#========================================================================== MENÚS ===================================================================
#====================================================================================================================================================

#===============================
#       MENÚ PRINCIPAL
#===============================

SALIR = 'salir'

def elegir_opcion(titulo, opciones, texto_salida = 'Volver al Menú Principal'):
    # Muestra solo las opciones recibidas, numeradas de forma correlativa (1, 2, 3...).
    # Devuelve la acción elegida, SALIR si se elige 0, o None si la opción es inválida.
    print(f"=== {titulo} ===")
    for numero, (texto, _) in enumerate(opciones, start = 1):
        print(f"{numero}. {texto}")
    print(f"0. {texto_salida}")
    print("============================")

    opcion = input('Seleccione una opción: ').strip()
    print("             ")
    if opcion == '0':
        print("             ")
        return SALIR
    if opcion.isdigit() and 1 <= int(opcion) <= len(opciones):
        return opciones[int(opcion) - 1][1]
    

    print("Opción inválida.")
    return None

def menu_principal(usuario, db):
    # Las opciones de administración solo se agregan si el usuario tiene permiso
    opciones = []
    if usuario.tiene_permiso('usuario.gestionar'):
        opciones.append(("Gestionar Usuarios", lambda: gestionar_usuarios(usuario, db)))
    if usuario.tiene_permiso('rol.gestionar'):
        opciones.append(("Gestionar Roles", lambda: gestionar_roles(usuario, db)))
        opciones.append(("Gestionar Permisos", lambda: gestionar_permisos(usuario, db)))
    opciones.append(("Gestionar Destinos", lambda: gestionar_destinos(usuario, db)))
    opciones.append(("Gestionar Reservas", lambda: gestionar_reservas(usuario, db)))
    opciones.append(("Gestionar Paquetes Turísticos", lambda: gestionar_paquetes_turisticos(usuario, db)))

    return elegir_opcion(
        f"Menú Principal | ({usuario._nombre_usuario})",
        opciones,
        texto_salida = 'Cerrar sesión'
    )

#===============================
#       MENU DE ACCESO
#===============================

def menu_acceso(usuario):
    print("\n=============================")
    print("========VIAJES AVENTURA========")
    print("===============================")
    print("1. Iniciar Sesión")
    print("2. Registrar Usuario")
    print("3. Cambiar Contraseña")
    print("0. Salir")
    print("===============================")

    opcion = input('Seleccione una opción: ').strip()

    if opcion == '1':
        _usuario = iniciar_sesion(usuario)
        if _usuario is not None:
            return _usuario

    elif opcion == "2":
        _usuario = registrar_usuario(usuario)
        if _usuario is not None:
            return _usuario
            
    elif opcion == "3":
        cambiar_contrasena_menu()
        return None

    elif opcion == "0":
        return None

    else:
        print("Opción inválida.")

#===============================
#       GESTION DE USUARIOS
#===============================

def gestionar_usuarios(usuario, db):
    print("=== Gestión de Usuarios ===")
    print("1. Listar Usuarios")
    print("2. Buscar Usuario")
    print("3. Bloquear Usuario")
    print("4. Desbloquear Usuario")
    print("5. Asignar Rol a Usuario")
    print("6. Revocar Rol a Usuario")
    print("0. Volver al Menú Principal")
    print("============================")

    opcion = input('Seleccione una opción: ').strip()

    if opcion == '1':
        if requiere_permiso(usuario, 'usuario.gestionar'):
            listar_usuarios(db)

    elif opcion == '2':
        if requiere_permiso(usuario, 'usuario.gestionar'):
            buscar_usuario_admin(db)

    elif opcion == '3':
        if requiere_permiso(usuario, 'usuario.gestionar'):
            bloquear_usuario(db, usuario)

    elif opcion == '4':
        if requiere_permiso(usuario, 'usuario.gestionar'):
            desbloquear_usuario(db)

    elif opcion == '5':
        if requiere_permiso(usuario, 'rol.gestionar'):
            asignar_rol_usuario(db)

    elif opcion == '6':
        if requiere_permiso(usuario, 'rol.gestionar'):
            revocar_rol_usuario(db)

    elif opcion == '0':
        return None

    else:
        print('Opción inválida.')

#===============================
#      GESTIÓN DE ROLES
#===============================

def gestionar_roles(usuario, db):
    print("=== Gestión de Roles ===")
    print("1. Listar Roles")
    print("2. Crear Rol")
    print("3. Asignar Permiso a Rol")
    print("4. Revocar Permiso de Rol")
    print("5. Eliminar Rol")
    print("0. Volver al Menú Principal")
    print("=========================")

    opcion = input('Seleccione una opción: ').strip()

    if opcion == '1':
        if requiere_permiso(usuario, 'rol.gestionar'):
            listar_roles(db)

    elif opcion == '2':
        if requiere_permiso(usuario, 'rol.gestionar'):
            crear_rol(db)

    elif opcion == '3':
        if requiere_permiso(usuario, 'rol.gestionar'):
            asignar_permiso_rol(db)

    elif opcion == '4':
        if requiere_permiso(usuario, 'rol.gestionar'):
            revocar_permiso_rol(db)

    elif opcion == '5':
        if requiere_permiso(usuario, 'rol.gestionar'):
            eliminar_rol(db)

    elif opcion == '0':
        print("             ")
        return None

    else:
        print('Opción inválida.')

#===============================
#       GESTION DE PERMISOS
#===============================

def gestionar_permisos(usuario, db):
    print("=== Gestión de Permisos ===")
    print("1. Listar Permisos")
    print("2. Crear Permiso")
    print("3. Eliminar Permiso")
    print("0. Volver al Menú Principal")
    print("===========================")

    opcion = input('Seleccione una opción: ').strip()

    if opcion == '1':
        if requiere_permiso(usuario, 'rol.gestionar'):
            listar_permisos(db)

    elif opcion == '2':
        if requiere_permiso(usuario, 'rol.gestionar'):
            crear_permiso(db)

    elif opcion == '3':
        if requiere_permiso(usuario, 'rol.gestionar'):
            eliminar_permiso(db)

    elif opcion == '0':
        print("             ")
        return None

    else:
        print('Opción inválida.')

#===============================
#       GESTION DE DESTINOS
#===============================

def gestionar_destinos(usuario, db):
    # Solo se agregan las opciones que el usuario tiene permitidas
    opciones = []
    if usuario.tiene_permiso('destino.crear'):
        opciones.append(("Agregar Destino", lambda: agregar_destino(db)))
    if usuario.tiene_permiso('destino.listar'):
        opciones.append(("Buscar Destino Disponible", lambda: buscar_destino_disponible(db)))
    if usuario.tiene_permiso('destino.editar'):
        # se toma que costo y estado es lo unico que se puede modificar coherentemente. -leo
        opciones.append(("Modificar Costo de Destino", lambda: modificar_costo_destino(db)))
        opciones.append(("Modificar Estado de Destino", lambda: modificar_estado_destino(db)))
    if usuario.tiene_permiso('destino.eliminar'):
        opciones.append(("Remover Destino", lambda: remover_destino(db)))

    accion = elegir_opcion("Gestión de Destinos", opciones)
    if callable(accion):
        accion()

#==========================================
#       GESTION DE PAQUETES TURISTICOS
#==========================================

def gestionar_paquetes_turisticos(usuario, db):
    # Solo se agregan las opciones que el usuario tiene permitidas
    opciones = []
    if usuario.tiene_permiso('paquete.crear'):
        opciones.append(("Crear Paquete Turistico", lambda: agregar_paquete(db)))
    if usuario.tiene_permiso('paquete.consultar'):
        opciones.append(("Buscar Paquete Turistico", lambda: buscar_paquetes_disponible(db)))
    if usuario.tiene_permiso('paquete.crear'):
        opciones.append(("Asignar Destino a Paquete Turistico", lambda: asignar_destino(db)))
        opciones.append(("Remover Destino de Paquete Turistico", lambda: remover_destino_paquete(db)))
    if usuario.tiene_permiso('paquete.editar'):
        opciones.append(("Actualizar Fecha de Termino de Paquete Turistico", lambda: actualizar_fecha_fin(db)))
    if usuario.tiene_permiso('paquete.consultar'):
        opciones.append(("Consultar Monto Paquete Turistico", lambda: consultar_costo_paquete(db)))
    if usuario.tiene_permiso('paquete.eliminar'):
        opciones.append(("Eliminar Paquete Turistico", lambda: remover_paquete(db)))

    accion = elegir_opcion("Gestión de Paquetes Turísticos", opciones)
    if callable(accion):
        accion()

#===============================
#      GESTIÓN DE RESERVAS
#===============================

def gestionar_reservas(usuario, db):
    # Solo se agregan las opciones que el usuario tiene permitidas
    opciones = []
    if usuario.tiene_permiso('reserva.crear'):
        opciones.append(("Crear Reserva", lambda: crear_reserva(usuario, db)))
    if (usuario.tiene_permiso('reserva.cancelar_propia')
            or usuario.tiene_permiso('reserva.cancelar_cualquiera')):
        opciones.append(("Cancelar Reserva", lambda: cancelar_reserva(db, usuario)))
    if (usuario.tiene_permiso('reserva.consultar_propia')
            or usuario.tiene_permiso('reserva.consultar_todas')):
        opciones.append(("Buscar Reserva", lambda: buscar_reservas(db, usuario)))
    if usuario.tiene_permiso('reserva.modificar_estado'):
        opciones.append(("Modificar Estado", lambda: modificar_estado_reserva(db, usuario)))

    accion = elegir_opcion("Gestión de Reservas", opciones)
    if callable(accion):
        accion()

#===============================
#           PRINCIPAL
#===============================

def main():
    db = Conexion() 
    #SOLO PRIMERA VEZ DESPUES COMENTAR 
    #ingreso_roles_y_permisos(db) #<<<<<<<<<<<<<<<<< 
    desactivados = PaqueteTuristico.desactivar_vencidos(db)
    if desactivados:
        print(f"Se desactivaron {desactivados} paquete(s) vencido(s).") 

    usuario = None
    while usuario is None:
        usuario = menu_acceso(db)       
        if usuario is None:
            print('Sesión no iniciada.')
            if input('¿Salir del programa? (S/N): ').strip().lower() == 's' :
                return

    while True:
        accion = menu_principal(usuario, db)
        if accion == SALIR:
            print('Sesión cerrada.')
            break
        if accion is not None:
                accion()

#===============================
#       SE INICIA PROGRAMA :D
#===============================

if __name__ == "__main__":
    main()