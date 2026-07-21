# Simulador de Bolsa de Trabajo con Matching Inteligente

## Setup en macOS

```bash
# 1. Entrar a la carpeta del proyecto
cd bolsa_trabajo_matching

# 2. Crear entorno virtual
python3 -m venv venv

# 3. Activar el entorno virtual
source venv/bin/activate


run UI: streamlit run app.py

python -m cProfile -o resultado_paralelo.prof profiling_optimizado.py
snakeviz resultado_paralelo.prof
snakeviz resultado_sin_optimizar.prof

tests:

python -m pytest tests/ -v
python -m pytest tests/ --cov=batching --cov=indices --cov=matching --cov=paralelismo --cov-report=term-missing
```
