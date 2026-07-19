# Simulador de Bolsa de Trabajo con Matching Inteligente

## Setup en macOS

```bash
# 1. Entrar a la carpeta del proyecto
cd bolsa_trabajo_matching

# 2. Crear entorno virtual
python3 -m venv venv

# 3. Activar el entorno virtual
source venv/bin/activate

# 4. (por ahora no hay dependencias externas, todo es librería estándar)

# 5. Probar el modelo de datos
python3 -c "from models import Candidato, Oferta; print(Candidato(1,'Juan','Cordoba',{'python'},2))"
```

## Estructura del proyecto (se va a ir completando)

```
bolsa_trabajo_matching/
├── models.py       # Paso 1: Estructuras de datos (Candidato, Oferta)
├── data_gen.py      # Paso 2: Generadores de datos
├── matching.py      # Paso 3-5: Algoritmo de similitud + memoización + caching
├── main.py          # Orquesta todo
├── tests/           # Paso 10: Tests unitarios
└── README.md
```
