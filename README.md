# Sistema de vigilancia ciudadana – Quebrada San Ildefonso

Tablero web con los puntos de acumulación de residuos y desmonte registrados en el tramo urbano de la Quebrada San Ildefonso (El Porvenir, Trujillo). Proyecto API6 · Medio Ambiente y Desarrollo Sostenible · UPAO 2026-II · Grupo 7.

## Qué hay en este repositorio

| Carpeta | Contenido |
| --- | --- |
| `index.html` | Abre el tablero |
| `tablero/` | Tablero web: mapa GPS (calles y satélite), galería de fotos, cifras, gráficos y tabla |
| `datos/` | `puntos.csv` (registros de campo), `usabilidad.csv` (prueba con usuarios) y `fotos/` |
| `formularios/` | Fichas XLSForm usadas en KoboToolbox |
| `analisis/` | Programa en Python que calcula los indicadores |

## Cómo actualizar los datos

1. Descargar de KoboToolbox el CSV de cada ficha y las fotos.
2. En GitHub, entrar a `datos/` → **Add file → Upload files** y subir `puntos.csv` y `usabilidad.csv` con esos nombres; las fotos van en `datos/fotos/`.
3. **Commit changes**. La web se actualiza en 1 a 2 minutos.

El tablero acepta CSV de Kobo exportados con nombres o con etiquetas.

## Límites

- Las áreas son estimaciones visuales (largo × ancho).
- La ubicación GPS tiene un margen de hasta 100 m; la posición respecto al cauce la registra quien observa en campo. La delimitación oficial de la faja marginal corresponde a la ANA.
- La prueba con usuarios mide funcionamiento y aceptación, no reducción de la basura.
