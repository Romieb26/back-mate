"""Enumeraciones del dominio (se guardan como VARCHAR + CHECK; ver base.enum_column)."""
import enum


class Role(str, enum.Enum):
    admin = "admin"
    docente = "docente"
    estudiante = "estudiante"


class LabKey(str, enum.Enum):
    logica = "logica"
    conjuntos = "conjuntos"
    relaciones = "relaciones"
    funciones = "funciones"
    grafos = "grafos"
    arboles = "arboles"
    conteo = "conteo"
    recurrencias = "recurrencias"
    booleana = "booleana"


class AttemptStatus(str, enum.Enum):
    en_progreso = "en_progreso"
    enviado = "enviado"


class EventType(str, enum.Enum):
    acceso = "acceso"
    sesion_inicio = "sesion_inicio"
    sesion_fin = "sesion_fin"
    practica_inicio = "practica_inicio"
    practica_fin = "practica_fin"
    ejecucion = "ejecucion"
    operacion = "operacion"
    envio = "envio"
    error = "error"
    asistencia = "asistencia"  # reservado para el componente ONNX


class AssistFeature(str, enum.Enum):
    """Funcionalidades del componente ONNX (protocolo, sección 9.1)."""
    explicacion_error = "explicacion_error"
    pista = "pista"
    reformulacion = "reformulacion"
    interpretacion = "interpretacion"
    identificacion_concepto = "identificacion_concepto"
    ejemplos = "ejemplos"
    consulta = "consulta"
    resumen = "resumen"
