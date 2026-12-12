# Guía del repositorio

Prepara y resuelve los dos casos de riesgo de mercado MEFC 2026 con los datos de la asignatura. Comienza en [README.md](README.md) y lee la guía de la carpeta que vayas a utilizar.

| Carpeta | Guía | Foco |
| --- | --- | --- |
| `resources/` | [AGENTS.md](resources/AGENTS.md) | Procedencia, integridad, unidades y uso de ejemplos. |
| `ejercicio/` | [AGENTS.md](ejercicio/AGENTS.md) | Cálculos, validación y entrega. |

- Usa el enunciado y las plantillas para determinar los requisitos. Usa las notas docentes para elegir, explicar o contrastar la metodología. Sigue el [plan vigente](ejercicio/README.md) y registra cambios de criterio e iteraciones en la [bitácora](ejercicio/BITACORA.md).
- Mantén trazabilidad desde cada cifra de la memoria hasta la plantilla y su cálculo de soporte. Identifica el caso, el horizonte, el nivel de confianza, la unidad y la convención de signo.
- Conserva los archivos suministrados bajo `resources/`. Guarda los cálculos y las copias cumplimentadas bajo `ejercicio/` a medida que se elaboren. Mantén fuera de Git las copias locales de material docente y los originales según [`.gitignore`](.gitignore).
- Usa PowerShell y Git para el trabajo con `origin`. Comprueba el estado con `git status --short --branch` antes de editar o preparar un commit. Esta fase contiene documentación y fuentes locales. Los comandos de cálculo y sus dependencias se documentarán al implementar el soporte.
