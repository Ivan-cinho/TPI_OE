
import datetime

# ============================================================================
# DATOS SIMULADOS 
# ============================================================================

# Lista de empleados
EMPLEADOS = [
    {
        "id": 1,
        "nombre": "Ana García",
        "email": "ana@empresa.com",
        "telefono": "123456",
        "antiguedad": 1,       
        "saldo_dias": 15
    },
    {
        "id": 2,
        "nombre": "Carlos Pérez",
        "email": "carlos@empresa.com",
        "telefono": "789012",
        "antiguedad": 3,
        "saldo_dias": 12
    },
    {
        "id": 3,
        "nombre": "María López",
        "email": "maria@empresa.com",
        "telefono": "345678",
        "antiguedad": 6,
        "saldo_dias": 20
    },
    {
        "id": 4,
        "nombre": "Juan Martínez",
        "email": "juan@empresa.com",
        "telefono": "901234",
        "antiguedad": 0,
        "saldo_dias": 10
    }
]

# Solicitudes de vacaciones
SOLICITUDES = [
    {
        "id": 1,
        "empleado_id": 1,
        "fecha_inicio": "10/07/2026",
        "fecha_fin": "12/07/2026",
        "dias": 3,
        "estado": "aprobada",     
        "prioridad": "baja"
    },
    {
        "id": 2,
        "empleado_id": 2,
        "fecha_inicio": "20/08/2026",
        "fecha_fin": "30/08/2026",
        "dias": 10,
        "estado": "pendiente",
        "prioridad": "media"
    },
    {
        "id": 3,
        "empleado_id": 3,
        "fecha_inicio": "01/09/2026",
        "fecha_fin": "20/09/2026",
        "dias": 20,
        "estado": "gerencia",
        "prioridad": "alta"
    }
]

# Períodos de blackout (fechas donde NO se pueden pedir vacaciones)
BLACKOUT = [
    {"inicio": "01/12/2026", "fin": "31/12/2026", "motivo": "Fin de año"},
    {"inicio": "01/01/2027", "fin": "05/01/2027", "motivo": "Año nuevo"}
]

# Contador para IDs de solicitudes
PROXIMO_ID_SOLICITUD = 4

# ============================================================================
# FUNCIONES DE VALIDACIÓN
# ============================================================================

def validar_fecha(fecha_str): # Valida que la fecha tenga formato DD/MM/AAAA y sea una fecha válida, retorna: (bool, datetime) o (False, None)
    try:
        fecha = datetime.datetime.strptime(fecha_str, "%d/%m/%Y")
        return True, fecha
    except ValueError:
        return False, None

def es_fecha_futura(fecha): # Verifica si la fecha es posterior a hoy
    hoy = datetime.datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    return fecha > hoy

def esta_en_blackout(fecha): # Verifica si una fecha está en período de blackout
    for periodo in BLACKOUT:
        fecha_inicio = datetime.datetime.strptime(periodo["inicio"], "%d/%m/%Y")
        fecha_fin = datetime.datetime.strptime(periodo["fin"], "%d/%m/%Y")
        if fecha_inicio <= fecha <= fecha_fin:
            return True, periodo["motivo"]
    return False, None

def calcular_dias(fecha_inicio, fecha_fin): # Calcula la cantidad de días entre dos fechas (inclusive)
    diferencia = fecha_fin - fecha_inicio
    return diferencia.days + 1

# ============================================================================
# FUNCIONES DE BÚSQUEDA DE DATOS
# ============================================================================

def buscar_empleado_por_telefono(telefono): # Busca un empleado por su número de teléfono
    for empleado in EMPLEADOS:
        if empleado["telefono"] == telefono:
            return empleado
    return None

def buscar_solicitudes_por_empleado(empleado_id): # Retorna todas las solicitudes de un empleado
    resultado = []
    for solicitud in SOLICITUDES:
        if solicitud["empleado_id"] == empleado_id:
            resultado.append(solicitud)
    return resultado

def buscar_solicitudes_pendientes(empleado_id): # Retorna solo las solicitudes pendientes de un empleado
    resultado = []
    for solicitud in SOLICITUDES:
        if solicitud["empleado_id"] == empleado_id and solicitud["estado"] == "pendiente":
            resultado.append(solicitud)
    return resultado

def encontrar_solicitud_por_id(solicitud_id): # Busca una solicitud por su ID
    for solicitud in SOLICITUDES:
        if solicitud["id"] == solicitud_id:
            return solicitud
    return None

# ============================================================================
# FUNCIONES DE NEGOCIO
# ============================================================================

def determinar_prioridad(antiguedad): # Determina la prioridad según la antigüedad
    if antiguedad > 5:
        return "alta"
    elif antiguedad >= 2:
        return "media"
    else:
        return "baja"

def procesar_solicitud_vacaciones(empleado, fecha_inicio_str, fecha_fin_str): # Procesa una solicitud de vacaciones validando todas las reglas de negcio
    # 1. Validar formato de fechas
    valido, fecha_inicio = validar_fecha(fecha_inicio_str)
    if not valido:
        return "Formato de fecha incorrecto. Usa DD/MM/AAAA (ej: 15/07/2026)", False
    valido, fecha_fin = validar_fecha(fecha_fin_str)
    if not valido:
        return "Formato de fecha incorrecto. Usa DD/MM/AAAA (ej: 20/07/2026)", False
    # 2. Verificar que las fechas sean futuras
    if not es_fecha_futura(fecha_inicio):
        return "La fecha de inicio debe ser futura", False
    if not es_fecha_futura(fecha_fin):
        return "La fecha de fin debe ser futura", False
    # 3. Verificar que fecha_fin sea posterior a fecha_inicio
    if fecha_fin < fecha_inicio:
        return "La fecha de fin debe ser posterior a la fecha de inicio", False
    # 4. Calcular días solicitados
    dias = calcular_dias(fecha_inicio, fecha_fin)
    # 5. Verificar que tenga saldo suficiente
    if empleado["saldo_dias"] < dias:
        return f"Saldo insuficiente. Tienes {empleado['saldo_dias']} días disponibles", False
    # 6. Verificar blackout
    en_blackout, motivo = esta_en_blackout(fecha_inicio)
    if en_blackout:
        return f"Fecha en período de blackout: {motivo}. No se pueden solicitar vacaciones", False
    en_blackout, motivo = esta_en_blackout(fecha_fin)
    if en_blackout:
        return f"Fecha en período de blackout: {motivo}. No se pueden solicitar vacaciones", False
    # 7. Determinar prioridad
    prioridad = determinar_prioridad(empleado["antiguedad"])
    # 8. Determinar estado según cantidad de días
    global PROXIMO_ID_SOLICITUD
    if dias > 15:
        estado = "gerencia"  # Requiere aprobación de gerencia
    else:
        estado = "aprobada"  # Aprobación automática
        # Actualizar saldo
        empleado["saldo_dias"] = empleado["saldo_dias"] - dias
    # 9. Crear la solicitud
    nueva_solicitud = {
        "id": PROXIMO_ID_SOLICITUD,
        "empleado_id": empleado["id"],
        "fecha_inicio": fecha_inicio_str,
        "fecha_fin": fecha_fin_str,
        "dias": dias,
        "estado": estado,
        "prioridad": prioridad
    }
    SOLICITUDES.append(nueva_solicitud)
    PROXIMO_ID_SOLICITUD += 1
    # 10. Mensaje de respuesta
    mensaje = f"Solicitud registrada exitosamente\n"
    mensaje += f"{dias} días ({fecha_inicio_str} - {fecha_fin_str})\n"
    mensaje += f"Prioridad: {prioridad.upper()}\n"
    mensaje += f"ID de solicitud: {nueva_solicitud['id']}\n"
    if estado == "gerencia":
        mensaje += f"Enviada a GERENCIA para aprobación"
    elif estado == "aprobada":
        mensaje += f"Aprobada automáticamente"
        mensaje += f"\nSaldo restante: {empleado['saldo_dias']} días"
    return mensaje, True

# ============================================================================
# FUNCIONES DE INTERACCIÓN CON EL USUARIO (SIMULACIÓN)
# ============================================================================

def mostrar_menu():
    """Muestra el menú principal"""
    print("\n" + "="*50)
    print("      SISTEMA DE GESTIÓN DE VACACIONES")
    print("="*50)
    print("\n ¿Qué deseas hacer?\n")
    print("1- Consultar saldo de días disponibles")
    print("2- Solicitar vacaciones")
    print("3- Consultar estado de solicitud")
    print("4- Cancelar solicitud")
    print("0- Salir")
    print("\n" + "-"*50)

def opcion_consultar_saldo(telefono): # Opción 1: Consultar saldo
    empleado = buscar_empleado_por_telefono(telefono)  
    if empleado is None:
        print("\nNo se encontró tu información. Contacta a RR.HH.")
        return    
    print("\n" + "="*50)
    print("           CONSULTA DE SALDO")
    print("="*50)
    print(f"\n{empleado['nombre']}")
    print(f"{empleado['email']}")
    print(f"Antigüedad: {empleado['antiguedad']} años")
    print(f"Días disponibles: {empleado['saldo_dias']}")
    print(f"Prioridad: {determinar_prioridad(empleado['antiguedad']).upper()}")
    print("\n" + "="*50)

def opcion_solicitar_vacaciones(telefono): # Opción 2: Solicitar vacaciones
    empleado = buscar_empleado_por_telefono(telefono)    
    if empleado is None:
        print("\nNo se encontró tu información. Contacta a RR.HH.")
        return    
    print("\n" + "="*50)
    print("          SOLICITAR VACACIONES")
    print("="*50)
    print(f"\n{empleado['nombre']}")
    print(f"Días disponibles: {empleado['saldo_dias']}")
    print("\n" + "-"*50)    
    # Solicitar fecha de inicio
    fecha_inicio = input("Ingresa fecha de inicio (DD/MM/AAAA): ").strip()    
    # Solicitar fecha de fin
    fecha_fin = input("Ingresa fecha de fin (DD/MM/AAAA): ").strip()    
    print("\nProcesando solicitud...")
    print("-"*50)    
    # Procesar la solicitud
    mensaje, exito = procesar_solicitud_vacaciones(empleado, fecha_inicio, fecha_fin)
    print(f"\n{mensaje}")
    if not exito:
        print("No se pudo procesar la solicitud.")
    print("\n" + "="*50)

def opcion_consultar_estado(telefono): # Opción 3: Consultar estado de solicitudes
    empleado = buscar_empleado_por_telefono(telefono)    
    if empleado is None:
        print("\nNo se encontró tu información. Contacta a RR.HH.")
        return    
    solicitudes = buscar_solicitudes_por_empleado(empleado["id"])    
    print("\n" + "="*50)
    print("          ESTADO DE SOLICITUDES")
    print("="*50)
    print(f"\n{empleado['nombre']}")
    print("-"*50)    
    if not solicitudes:
        print("\nNo tienes solicitudes registradas.")
    else:
        for sol in solicitudes:
            estado = {
                "pendiente": "PENDIENTE",
                "aprobada": "APROBADA",
                "rechazada": "RECHAZADA",
                "gerencia": "EN GERENCIA",
                "cancelada": "CANCELADA"
            }.get(sol["estado"], "DESCONOCIDO")            
            print(f"\n Solicitud #{sol['id']}")
            print(f" {sol['fecha_inicio']} → {sol['fecha_fin']}")
            print(f" Días: {sol['dias']} | Prioridad: {sol['prioridad'].upper()}")
            print(f" Estado: {estado} {sol['estado'].upper()}")
            print("-"*30)
    
    print("\n" + "="*50)

def opcion_cancelar_solicitud(telefono): # Opción 4: Cancelar solicitud pendiente
    empleado = buscar_empleado_por_telefono(telefono)    
    if empleado is None:
        print("\nNo se encontró tu información. Contacta a RR.HH.")
        return    
    pendientes = buscar_solicitudes_pendientes(empleado["id"])    
    print("\n" + "="*50)
    print("          CANCELAR SOLICITUD")
    print("="*50)
    print(f"\n {empleado['nombre']}")
    print("-"*50)
    if not pendientes:
        print("\nNo tienes solicitudes pendientes para cancelar.")
        print("\n" + "="*50)
        return    
    print("\nSolicitudes pendientes:\n")
    for sol in pendientes:
        print(f"  {sol['id']} - {sol['fecha_inicio']} → {sol['fecha_fin']} ({sol['dias']} días)")    
    print("\n" + "-"*50)    
    try:
        id_seleccionado = int(input("\nIngresa el ID de la solicitud a cancelar: "))
    except ValueError:
        print("\nDebes ingresar un número válido.")
        print("\n" + "="*50)
        return    
    solicitud = encontrar_solicitud_por_id(id_seleccionado)    
    if solicitud is None:
        print("\nNo se encontró una solicitud con ese ID.")
        print("\n" + "="*50)
        return    
    if solicitud["empleado_id"] != empleado["id"]:
        print("\nEsta solicitud no te pertenece.")
        print("\n" + "="*50)
        return    
    if solicitud["estado"] != "pendiente":
        print(f"\nEsta solicitud ya está {solicitud['estado']}. No se puede cancelar.")
        print("\n" + "="*50)
        return    
    # Confirmar cancelación
    confirmar = input(f"\n¿Cancelar solicitud #{id_seleccionado}? (s/n): ").lower()    
    if confirmar == "s":
        solicitud["estado"] = "cancelada"
        print(f"\nSolicitud #{id_seleccionado} cancelada exitosamente.")
    else:
        print("\nCancelación abortada.")    
    print("\n" + "="*50)

# ============================================================================
# FUNCIÓN PRINCIPAL
# ============================================================================

def main(): # Función principal del bot
    print("\n" + "="*50)
    print("BIENVENIDO AL SISTEMA DE GESTIÓN DE VACACIONES")
    print("="*50)    
    # Simular autenticación del usuario
    print("\nPara continuar, necesitamos identificarte.")
    print("(Simulación: usa el número de teléfono registrado)\n")    
    telefono = input("Ingresa tu número de teléfono: ").strip()    
    empleado = buscar_empleado_por_telefono(telefono)    
    if empleado is None:
        print("\nNo se encontró un empleado con ese número.")
        print("Contacta a RR.HH. para registrar tu información.")
        return    
    print(f"\n¡Bienvenido {empleado['nombre']}!")    
    # Bucle principal
    while True:
        mostrar_menu()
        opcion = input("\nIngresa tu opción: ").strip()        
        if opcion == "0":
            print("\n¡Hasta luego! Gracias por usar el sistema.")
            break
        elif opcion == "1":
            opcion_consultar_saldo(telefono)
        elif opcion == "2":
            opcion_solicitar_vacaciones(telefono)
        elif opcion == "3":
            opcion_consultar_estado(telefono)
        elif opcion == "4":
            opcion_cancelar_solicitud(telefono)
        else:
            print("\nOpción no válida. Ingresa 1, 2, 3, 4 o 0.")
        
        input("\nPresiona Enter para continuar...")
        

# ============================================================================
# EJECUCIÓN DEL PROGRAMA
# ============================================================================


main()