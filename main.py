from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional
import asyncio

app = FastAPI(
    title="Sistema de Gestión Académica Avanzado",
    description="Ejemplo completo con múltiples clases, funciones síncronas y asíncronas.",
    version="2.0.0"
)

# =====================================================================
# 1. MODELOS DE DATOS (PILAR 1: CLASES DE PYDANTIC)
# =====================================================================

# Clase Base para las Notas
class GradeItem(BaseModel):
    activity_name: str = Field(..., example="Parcial 1")
    score: float = Field(..., ge=0.0, le=5.0, description="Nota de 0 a 5")

# Clase para crear un Estudiante (Lo que envía el cliente)
class StudentCreate(BaseModel):
    id: int = Field(..., description="Cédula o ID único del estudiante")
    name: str = Field(..., min_length=3, example="Juan Pérez")
    email: str = Field(..., example="juan@universidad.edu")

# Clase Completa de Estudiante (Lo que guardamos y retornamos)
class Student(BaseModel):
    id: int
    name: str
    email: str
    is_active: bool = True
    grades: List[GradeItem] = []

# Clase para las Estadísticas Finales (Modelo anidado complejo)
class PerformanceSummary(BaseModel):
    student_id: int
    student_name: str
    final_average: float
    academic_status: str  # "Aprobado", "Reprobado" o "En Alerta"


# =====================================================================
# BASE DE DATOS EN MEMORIA
# =====================================================================
db_estudiantes: List[Student] = [
    Student(id=101, name="Carlos Aristizábal", email="carlos@edu.co", grades=[
        GradeItem(activity_name="Taller Linux", score=4.5),
        GradeItem(activity_name="Quiz Docker", score=3.2)
    ]),
    Student(id=102, name="Mariana Gómez", email="mariana@edu.co", grades=[
        GradeItem(activity_name="Taller Linux", score=5.0),
        GradeItem(activity_name="Quiz Docker", score=4.8)
    ])
]


# =====================================================================
# 2. FUNCIONES DE LÓGICA AUXILIAR (DIFERENCIA ENTRE DEF Y ASYNC DEF)
# =====================================================================

# FUNCIÓN NORMAL (def): Operación de CPU Bound. 
# No interactúa con redes ni discos; solo procesa números en memoria de forma inmediata.
def calcular_estado_academico(notas: List[GradeItem]) -> tuple[float, str]:
    if not notas:
        return 0.0, "Sin Notas"
    
    # Operación matemática pura en CPU
    suma = sum(nota.score for nota in notas)
    promedio = round(suma / len(notas), 2)
    
    if promedio >= 3.5:
        status = "Aprobado"
    elif 3.0 <= promedio < 3.5:
        status = "En Alerta"
    else:
        status = "Reprobado"
        
    return promedio, status


# FUNCIÓN ASÍNCRONA (async def): Simulación de I/O Bound.
# Imagina que esto consulta un servidor externo de la universidad o un bucket S3.
async def simular_auditoria_externa(student_id: int):
    # 'await asyncio.sleep' libera el hilo de FastAPI para atender a otros usuarios 
    # mientras este proceso "espera" a que el servidor externo responda.
    await asyncio.sleep(1.5) 
    print(self_id := f"[AUDITORÍA] Estudiante {student_id} verificado con éxito en el Registro Central.")


# =====================================================================
# 3. ENDPOINTS DE LA API (CRUD Y PROCESAMIENTO)
# =====================================================================

# CREATE -> POST (Asíncrono porque dispara una auditoría externa)
@app.post("/students/", response_model=Student, status_code=201, tags=["Estudiantes"])
async def registrar_estudiante(student_data: StudentCreate):
    # Validar si ya existe
    for est in db_estudiantes:
        if est.id == student_data.id:
            raise HTTPException(status_code=400, detail="El ID del estudiante ya está registrado.")
    
    # Crear la estructura completa
    nuevo_estudiante = Student(
        id=student_data.id,
        name=student_data.name,
        email=student_data.email
    )
    
    # Disparamos la tarea asíncrona sin bloquear el servidor
    await simular_auditoria_externa(nuevo_estudiante.id)
    
    db_estudiantes.append(nuevo_estudiante)
    return nuevo_estudiante


# READ ALL -> GET (Síncrono normal, solo lee una lista en memoria)
@app.get("/students/", response_model=List[Student], tags=["Estudiantes"])
def listar_estudiantes(active_only: bool = Query(False, description="Filtrar solo estudiantes activos")):
    if active_only:
        return [e for e in db_estudiantes if e.is_active]
    return db_estudiantes


# UPDATE -> POST (Añadir notas a un estudiante - Mixto)
@app.post("/students/{student_id}/grades/", response_model=Student, tags=["Académico"])
async def agregar_nota(student_id: int, nueva_nota: GradeItem):
    for est in db_estudiantes:
        if est.id == student_id:
            # Operación asíncrona: simulamos guardar log en la nube
            await asyncio.sleep(0.5) 
            
            est.grades.append(nueva_nota)
            return est
            
    raise HTTPException(status_code=404, detail="Estudiante no encontrado.")


# PROCESAMIENTO COMPLEJO -> GET (Usa lógica normal y asíncrona combinada)
@app.get("/students/{student_id}/summary/", response_model=PerformanceSummary, tags=["Académico"])
async def obtener_resumen_academico(student_id: int):
    # 1. Buscar estudiante (I/O simulado corto)
    estudiante_encontrado = None
    for est in db_estudiantes:
        if est.id == student_id:
            estudiante_encontrado = est
            break
            
    if not estudiante_encontrado:
        raise HTTPException(status_code=404, detail="Estudiante no encontrado.")
    
    # 2. Llamamos a la función síncrona pasándole los datos extraídos
    # Notar que NO lleva 'await' porque es una función 'def' estándar de CPU.
    promedio, condicion = calcular_estado_academico(estudiante_encontrado.grades)
    
    # 3. Retornamos el esquema de Pydantic anidado
    return PerformanceSummary(
        student_id=estudiante_encontrado.id,
        student_name=estudiante_encontrado.name,
        final_average=promedio,
        academic_status=condicion
    )


# DELETE -> DELETE (Síncrono)
@app.delete("/students/{student_id}", tags=["Estudiantes"])
def dar_de_baja_estudiante(student_id: int):
    for est in db_estudiantes:
        if est.id == student_id:
            est.is_active = False  # Borrado lógico por seguridad
            return {"detail": f"Estudiante {student_id} inactivado correctamente del sistema"}
            
    raise HTTPException(status_code=404, detail="Estudiante no registrado.")

    # recordar hacer el entorno virtual python3 -m venv venv, source venv/bin/activate

    # recordar hacer pip install fastapi uvicorn pydantic para correr este código
    
    # y para correrlo hacer uvicorn main:app --reload, configurar el service o correr el contenedor de docker