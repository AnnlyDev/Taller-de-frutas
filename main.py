from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import os

app = FastAPI(title="FrutaMix - Sistema de Selección")
# Configuración CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Servir archivos estáticos
if os.path.exists("frontend"):
    app.mount("/static", StaticFiles(directory="frontend"), name="static")

# Modelos Pydantic
class LoginRequest(BaseModel):
    username: str
    password: str

class SeleccionRequest(BaseModel):
    fruta_id: int

# Catálogo de frutas     
CATALOGO_FRUTAS = [
    {"id": 1, "nombre": "Manzana", "proteina": "0.3g"},
    {"id": 2, "nombre": "Banano", "proteina": "1.1g"},
    {"id": 3, "nombre": "Fresa", "proteina": "0.7g"},
    {"id": 4, "nombre": "Mango", "proteina": "0.8g"},
    {"id": 5, "nombre": "Piña", "proteina": "0.5g"},
    {"id": 6, "nombre": "Naranja", "proteina": "0.9g"},
    {"id": 7, "nombre": "Papaya", "proteina": "0.5g"},
    {"id": 8, "nombre": "Kiwi", "proteina": "1.1g"},
    {"id": 9, "nombre": "Uvas", "proteina": "0.6g"}
]

frutas_seleccionadas = []

@app.post("/login")
def login(req: LoginRequest):
    if not req.username.strip() or not req.password.strip():
        raise HTTPException(status_code=400, detail="Escriba usuario y contraseña.")
    return {
        "mensaje": "Inicio de sesión exitoso",
        "access_token": "token_winxp_demo",
        "usuario": req.username
    }

@app.get("/catalogo")
def obtener_catalogo():
    return CATALOGO_FRUTAS

@app.get("/seleccion")
def obtener_seleccion():
    return frutas_seleccionadas

@app.post("/seleccion")
def agregar_fruta(req: SeleccionRequest):
    if len(frutas_seleccionadas) >= 3:
        raise HTTPException(status_code=400, detail="Solo puede seleccionar un máximo de 3 frutas.")
    
    fruta = next((f for f in CATALOGO_FRUTAS if f["id"] == req.fruta_id), None)
    if not fruta:
        raise HTTPException(status_code=404, detail="Fruta no encontrada.")
    
    if any(f["id"] == req.fruta_id for f in frutas_seleccionadas):
        raise HTTPException(status_code=400, detail="La fruta ya está agregada.")

    frutas_seleccionadas.append(fruta)
    completado = len(frutas_seleccionadas) == 3

    return {
        "mensaje": f"{fruta['nombre']} fue agregada correctamente.",
        "seleccion": frutas_seleccionadas,
        "completado": completado
    }

@app.put("/seleccion/{posicion}")
def cambiar_fruta(posicion: int, req: SeleccionRequest):
    if posicion < 0 or posicion >= len(frutas_seleccionadas):
        raise HTTPException(status_code=404, detail="Posición no válida.")

    fruta_nueva = next((f for f in CATALOGO_FRUTAS if f["id"] == req.fruta_id), None)
    if not fruta_nueva:
        raise HTTPException(status_code=404, detail="Fruta no encontrada.")

    for i, f in enumerate(frutas_seleccionadas):
        if f["id"] == req.fruta_id and i != posicion:
            raise HTTPException(status_code=400, detail="Fruta ya seleccionada en otra casilla.")

    frutas_seleccionadas[posicion] = fruta_nueva
    return {
        "mensaje": "La fruta seleccionada fue actualizada.",
        "seleccion": frutas_seleccionadas
    }

@app.delete("/seleccion/{posicion}")
def eliminar_fruta(posicion: int):
    if posicion < 0 or posicion >= len(frutas_seleccionadas):
        raise HTTPException(status_code=404, detail="Posición no válida.")

    fruta_eliminada = frutas_seleccionadas.pop(posicion)
    return {
        "mensaje": f"{fruta_eliminada['nombre']} fue eliminada de la selección.",
        "seleccion": frutas_seleccionadas
    }
