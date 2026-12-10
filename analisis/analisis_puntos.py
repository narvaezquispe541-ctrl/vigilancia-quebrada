#!/usr/bin/env python3
"""
Análisis de la Ficha de campo (KoboToolbox) - API6 MADES 2026-II, Grupo 7.

Uso:
    python analisis_puntos.py puntos.csv [usabilidad.csv]

- puntos.csv: exportación CSV (valores XML) del formulario "Ficha de campo - Puntos de acumulación".
- usabilidad.csv (opcional): exportación CSV del formulario "Prueba de usabilidad".

Genera, en la carpeta actual:
- resultados_indicadores.txt : cifras para la tabla de indicadores del informe.
- puntos_registrados.csv      : tabla limpia de los puntos (con coordenadas).
- mapa_puntos.html            : mapa de los puntos (abrir en el navegador; requiere internet para el mapa base).

El script NO inventa nada: solo resume lo que haya en los CSV.
"""
import sys
import html
import json
import re
import pandas as pd


MAPS = json.loads('{"lab": {"SEGURIDAD: registre de día, en parejas y desde la vía pública. No entre al cauce, no confronte a nadie y no fotografíe personas ni placas de vehículos.": "nota_seguridad", "Registrador (solo iniciales)": "registrador", "Tramo o sector recorrido": "sector", "Ubicación del punto (GPS)": "ubicacion_gps", "Ubicación del punto respecto al cauce": "ubicacion_respecto_cauce", "Tipo de residuo observado": "tipo_residuo", "Especifique el otro tipo de residuo": "tipo_otro", "Largo aproximado (m)": "largo_m", "Ancho aproximado (m)": "ancho_m", "Área aproximada calculada (m²): ${area_m2}": "nota_area", "Altura aproximada de la acumulación": "altura", "Vectores observados en el momento": "vectores", "Quema o restos de quema observados": "quema", "¿Se observa relleno u ocupación de la faja o del cauce?": "relleno", "Foto del punto (sin personas ni placas)": "foto", "Observaciones (opcional)": "observaciones", "Participación voluntaria. No registre nombres, DNI ni teléfonos. Solo el perfil general del usuario.": "nota_etica", "¿La persona acepta participar en la prueba?": "consentimiento", "Perfil del usuario": "perfil", "Versión de la ficha probada": "version_probada", "Minutos que tardó en registrar un punto de prueba": "minutos", "¿Completó el registro sin ayuda del equipo?": "sin_ayuda", "Facilidad de uso (1 = muy difícil, 5 = muy fácil)": "facilidad", "Claridad de las preguntas (1 = confusas, 5 = muy claras)": "claridad", "Utilidad para reportar acumulaciones de residuos (1 = nada útil, 5 = muy útil)": "utilidad", "Después de ver el tablero: ¿entendió dónde están los puntos y cuántos hay? (1 = nada, 5 = todo)": "comprension_tablero", "¿Usaría esta ficha para reportar un punto en el futuro?": "usaria", "Incidencias o errores que ocurrieron (opcional)": "incidencias", "¿Qué cambiaría o agregaría a la ficha?": "cambio_sugerido"}, "ch": {"sector": {"El Badén": "el_badan", "Las Ánimas – Francisco de Paula": "animas_fpaula", "Mampuesto": "mampuesto", "Otro sector": "otro"}, "ubicacion_respecto_cauce": {"Dentro del cauce": "dentro_cauce", "En la faja marginal (junto al cauce)": "faja_marginal", "Borde urbano / vía pública cercana": "borde_urbano", "No determinado": "no_determinado"}, "tipo_residuo": {"Desmonte / escombros de construcción": "desmonte", "Residuos domiciliarios": "domiciliario", "Mixto": "mixto", "Voluminosos (muebles, colchones, llantas)": "voluminoso", "Otro": "otro"}, "altura": {"Baja (menos de 0,5 m)": "baja", "Media (0,5 a 1,5 m)": "media", "Alta (más de 1,5 m)": "alta"}, "vectores": {"Ninguno observado": "ninguno", "Moscas": "moscas", "Roedores": "roedores", "Moscas y roedores": "ambos"}, "quema": {"No": "no", "Restos de quema": "vestigios", "Quema activa": "activa"}, "relleno": {"Sí": "si", "No": "no", "No determinado": "no_determinado"}, "consentimiento": {"Sí, acepta": "si", "No acepta": "no"}, "perfil": {"Dirigente vecinal": "dirigente", "Vecino o vecina": "vecino", "Comerciante": "comerciante", "Estudiante u otro usuario no residente": "estudiante"}, "version_probada": {"v1 (original)": "v1", "v1.1 (con ajustes)": "v1_1"}, "sin_ayuda": {"Sí": "si", "No": "no"}, "facilidad": {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5"}, "claridad": {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5"}, "utilidad": {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5"}, "comprension_tablero": {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5"}, "usaria": {"Sí": "si", "No": "no"}}}')


def normalizar(df):
    """Acepta exportaciones de Kobo con nombres XML o con etiquetas."""
    out, tipos = {}, None
    for k in df.columns:
        m = re.match(r"^_(.+)_(latitude|longitude|altitude|precision)$", k)
        if m:
            out["_" + MAPS["lab"].get(m[1], m[1]) + "_" + m[2]] = df[k]
            continue
        if "/" in k and MAPS["lab"].get(k.split("/", 1)[0], k.split("/", 1)[0]) == "tipo_residuo":
            opt = k.split("/", 1)[1]
            nombre = MAPS["ch"]["tipo_residuo"].get(opt, opt)
            marca = df[k].fillna("").str.strip().str.lower().isin(["1", "true"])
            col = marca.map(lambda x, n=nombre: n if x else "")
            tipos = col if tipos is None else (tipos + " " + col)
            continue
        name = MAPS["lab"].get(k, k)
        cm = MAPS["ch"].get(name)
        out[name] = df[k].map(lambda v, cm=cm: cm.get(v, v) if isinstance(v, str) else v) if cm else df[k]
    res = pd.DataFrame(out)
    if tipos is not None:
        res["tipo_residuo"] = tipos.str.split().str.join(" ")
    return res


def leer(path):
    return normalizar(pd.read_csv(path, sep=None, engine="python", dtype=str, encoding="utf-8-sig"))


def num(serie):
    return pd.to_numeric(serie.str.replace(",", ".", regex=False), errors="coerce")


def coordenadas(df):
    """Obtiene lat/lon desde las columnas que exporta Kobo."""
    for lat, lon in (("_ubicacion_gps_latitude", "_ubicacion_gps_longitude"),):
        if lat in df.columns and lon in df.columns:
            return num(df[lat]), num(df[lon])
    if "ubicacion_gps" in df.columns:  # "lat lon alt precision"
        partes = df["ubicacion_gps"].fillna("").str.split(" ", expand=True)
        if partes.shape[1] >= 2:
            return pd.to_numeric(partes[0], errors="coerce"), pd.to_numeric(partes[1], errors="coerce")
    raise SystemExit("No encontré las coordenadas. Exporte el CSV con los valores XML y las columnas de GPS.")


ETIQ_UBIC = {"dentro_cauce": "Dentro del cauce", "faja_marginal": "Faja marginal",
             "borde_urbano": "Borde urbano", "no_determinado": "No determinado"}


def analizar_puntos(path):
    df = leer(path)
    lat, lon = coordenadas(df)
    df["lat"], df["lon"] = lat, lon
    df["largo_m"] = num(df["largo_m"])
    df["ancho_m"] = num(df["ancho_m"])
    df["area_m2"] = df["largo_m"] * df["ancho_m"]
    n_total = len(df)
    con_gps = df["lat"].notna() & df["lon"].notna()
    con_foto = df["foto"].fillna("").str.strip() != "" if "foto" in df.columns else pd.Series(False, index=df.index)
    completos = con_gps & con_foto & df["area_m2"].notna()

    out = []
    out.append("=== PUNTOS DE ACUMULACIÓN (resultado observado) ===")
    out.append(f"Registros totales en el CSV: {n_total}")
    out.append(f"Registros completos (GPS + foto + área): {int(completos.sum())}")
    out.append(f"Área total aproximada registrada: {df.loc[completos, 'area_m2'].sum():.1f} m²")
    out.append("")
    out.append("Por ubicación respecto al cauce (n.º de puntos | área m²):")
    for k, g in df[completos].groupby("ubicacion_respecto_cauce"):
        out.append(f"  - {ETIQ_UBIC.get(k, k)}: {len(g)} | {g['area_m2'].sum():.1f}")
    out.append("")
    out.append("Por tipo de residuo (un punto puede tener varios tipos):")
    tipos = df.loc[completos, "tipo_residuo"].fillna("").str.split(" ").explode()
    for k, v in tipos.value_counts().items():
        out.append(f"  - {k}: {v} puntos")
    out.append("")
    for col, nombre in (("vectores", "Vectores observados"), ("quema", "Quema"), ("relleno", "Relleno/ocupación")):
        if col in df.columns:
            out.append(f"{nombre}:")
            for k, v in df.loc[completos, col].value_counts().items():
                out.append(f"  - {k}: {v}")
    out.append("")
    out.append("Nota: son observaciones puntuales de un recorrido; áreas aproximadas (largo x ancho).")
    out.append("Esta cifra es la LÍNEA BASE del recorrido, no un resultado de reducción.")

    limpio = df.loc[completos, ["registrador", "sector", "lat", "lon", "ubicacion_respecto_cauce",
                                "tipo_residuo", "largo_m", "ancho_m", "area_m2", "altura", "vectores",
                                "quema", "relleno", "foto"]].copy()
    limpio.insert(0, "punto", [f"P{i+1}" for i in range(len(limpio))])
    limpio.to_csv("puntos_registrados.csv", index=False, encoding="utf-8-sig")
    mapa(limpio)
    return out, int(completos.sum())


def mapa(df):
    pts = []
    for _, r in df.iterrows():
        txt = (f"<b>{html.escape(r['punto'])}</b><br>{html.escape(ETIQ_UBIC.get(r['ubicacion_respecto_cauce'], str(r['ubicacion_respecto_cauce'])))}"
               f"<br>Tipo: {html.escape(str(r['tipo_residuo']))}<br>Área aprox.: {r['area_m2']:.1f} m²")
        pts.append({"lat": float(r["lat"]), "lon": float(r["lon"]), "txt": txt})
    pagina = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<title>Mapa de puntos de acumulación - Quebrada San Ildefonso</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.js"></script>
<style>html,body,#m{{height:100%;margin:0}}</style></head><body><div id="m"></div>
<script>
const pts={json.dumps(pts, ensure_ascii=False)};
const m=L.map('m');
L.tileLayer('https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png',{{attribution:'© OpenStreetMap'}}).addTo(m);
const b=[];
pts.forEach(p=>{{L.marker([p.lat,p.lon]).addTo(m).bindPopup(p.txt);b.push([p.lat,p.lon]);}});
if(b.length){{m.fitBounds(b,{{padding:[30,30]}});}}else{{m.setView([-8.08,-79.0],13);}}
</script></body></html>"""
    with open("mapa_puntos.html", "w", encoding="utf-8") as f:
        f.write(pagina)


def analizar_usabilidad(path):
    df = leer(path)
    if "consentimiento" in df.columns:
        df = df[df["consentimiento"] == "si"]
    n = len(df)
    out = ["", "=== PRUEBA DE USABILIDAD (funcionamiento y aceptación preliminar) ===",
           f"Usuarios que aceptaron participar y probaron la ficha: {n}"]
    if n == 0:
        return out
    if "perfil" in df.columns:
        out.append("Perfiles: " + ", ".join(f"{k}: {v}" for k, v in df["perfil"].value_counts().items()))
    if "sin_ayuda" in df.columns:
        s = int((df["sin_ayuda"] == "si").sum())
        out.append(f"Completaron sin ayuda: {s} de {n} ({100*s/n:.0f} %)")
    for col, nombre in (("facilidad", "Facilidad de uso"), ("claridad", "Claridad"), ("utilidad", "Utilidad"), ("comprension_tablero", "Comprensión del tablero")):
        if col in df.columns:
            v = num(df[col])
            out.append(f"{nombre} (1-5): promedio {v.mean():.1f}, mínimo {v.min():.0f}, máximo {v.max():.0f}")
    if "minutos" in df.columns:
        v = num(df["minutos"])
        out.append(f"Tiempo por registro (min): mediana {v.median():.1f}, máximo {v.max():.0f}")
    if "usaria" in df.columns:
        s = int((df["usaria"] == "si").sum())
        out.append(f"Usarían la ficha en el futuro: {s} de {n}")
    for col, nombre in (("incidencias", "Incidencias"), ("cambio_sugerido", "Cambios sugeridos")):
        if col in df.columns:
            textos = [t for t in df[col].dropna().tolist() if str(t).strip()]
            if textos:
                out.append(f"{nombre} (textuales, para citar tal cual en el informe):")
                out += [f"  - {t}" for t in textos]
    out.append("")
    out.append("Interpretación permitida: funcionamiento y aceptación preliminar con una muestra pequeña.")
    out.append("NO demuestra por sí sola una reducción del impacto ambiental.")
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    salida, _ = analizar_puntos(sys.argv[1])
    if len(sys.argv) > 2:
        salida += analizar_usabilidad(sys.argv[2])
    texto = "\n".join(salida)
    with open("resultados_indicadores.txt", "w", encoding="utf-8") as f:
        f.write(texto + "\n")
    print(texto)
