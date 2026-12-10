"""Descarga los archivos mensuales de asegurados del IMSS y conserva solo Durango.

Fuente: https://datos.imss.gob.mx (portal CKAN, un conjunto por año: "asg-AAAA").
Cada mes es un recurso "asg-AAAA-MM-DD.csv" (último día del mes) con su propio
id, así que la URL se resuelve con la API de CKAN (package_show) y no se arma
a mano. Cada archivo nacional pesa ~370 MB: se descarga a disco por streaming,
se lee por bloques, se filtra la entidad y se guarda un parquet por mes en
data/raw/imss/.

Formato verificado con asg-2025-12-31.csv (dic. 2026):
- Separador "|", codificación ISO-8859-1 (latin-1), fin de línea CRLF.
- 29 columnas: cve_delegacion, cve_subdelegacion, cve_entidad, cve_municipio,
  sector_economico_1, sector_economico_2, sector_economico_4, tamaño_patron,
  sexo, rango_edad, rango_salarial, rango_uma, asegurados, no_trabajadores,
  ta, teu, tec, tpu, tpc, ta_sal, teu_sal, tec_sal, tpu_sal, tpc_sal,
  masa_sal_ta, masa_sal_teu, masa_sal_tec, masa_sal_tpu, masa_sal_tpc.
- cve_entidad viene sin ceros a la izquierda ("1", "10"); se normaliza a 2 dígitos.
- cve_municipio es clave IMSS alfanumérica (p. ej. "A01"), no la de INEGI: hay
  que construir data/processed/equivalencias_municipios.csv.
"""

from __future__ import annotations

import argparse
import calendar
import sys
import time
from pathlib import Path

import pandas as pd
import requests
from tqdm import tqdm

from durango.config import CVE_ENT_INEGI, RAW

CKAN_API = "https://datos.imss.gob.mx/api/3/action/package_show"
SEP = "|"
ENCODING = "latin-1"
COL_ENTIDAD = "cve_entidad"
CHUNK = 500_000
INTENTOS = 4
ESPERA_S = 30  # se duplica en cada reintento
# Pausa entre archivos: el portal (Imperva) bloqueó la IP tras ~45 GB en un día (8 dic. 2026).
PAUSA_S = 180          # entre archivos
DESCANSO_CADA = 8      # archivos
DESCANSO_S = 20 * 60   # descanso largo

_cache_paquetes: dict[int, dict[str, str]] = {}


class Bloqueado(RuntimeError):
    """El portal respondió 403: la IP está bloqueada. No se reintenta ni se sigue."""


def fin_de_mes(anio: int, mes: int) -> str:
    dia = calendar.monthrange(anio, mes)[1]
    return f"{anio}-{mes:02d}-{dia:02d}"


def meses(desde: str, hasta: str) -> list[tuple[int, int]]:
    rango = pd.period_range(desde, hasta, freq="M")
    return [(p.year, p.month) for p in rango]


def recursos_del_anio(anio: int) -> dict[str, str]:
    """Devuelve {nombre_de_archivo: url} de los recursos del conjunto asg-AAAA."""
    if anio not in _cache_paquetes:
        resp = requests.get(CKAN_API, params={"id": f"asg-{anio}"}, timeout=60)
        if resp.status_code == 404:
            print(f"[imss] asg-{anio}: el conjunto no existe")
            _cache_paquetes[anio] = {}
        elif resp.status_code != 200 or not resp.json().get("success"):
            # 403, 5xx, etc.: el portal no respondió. No es "no publicado"; se reporta
            # como falla para que la corrida termine con error y se reintente después.
            if resp.status_code == 403:
                raise Bloqueado(f"asg-{anio}: HTTP 403 del portal")
            raise requests.HTTPError(f"asg-{anio}: HTTP {resp.status_code} del portal")
        else:
            recursos = resp.json()["result"]["resources"]
            _cache_paquetes[anio] = {
                r["url"].rsplit("/", 1)[-1]: r["url"] for r in recursos
            }
    return _cache_paquetes[anio]


def bajar_con_reintentos(url: str, temporal, fecha: str) -> None:
    """Descarga a disco; el servidor del IMSS a veces corta la conexión a media descarga."""
    for intento in range(1, INTENTOS + 1):
        try:
            with requests.get(url, stream=True, timeout=600) as resp:
                resp.raise_for_status()
                with open(temporal, "wb") as f:
                    for trozo in resp.iter_content(chunk_size=1 << 20):
                        f.write(trozo)
            return
        except requests.RequestException as e:
            if getattr(e.response, "status_code", None) == 403:
                raise Bloqueado(f"{fecha}: HTTP 403 al descargar") from e
            if intento == INTENTOS:
                raise
            espera = ESPERA_S * 2 ** (intento - 1)
            print(f"[imss] {fecha}: intento {intento} falló ({type(e).__name__}); reintento en {espera} s")
            time.sleep(espera)


def descargar_mes(anio: int, mes: int, sobrescribir: bool = False) -> bool:
    """Baja un mes. Devuelve True si descargó un archivo (para contar pausas)."""
    fecha = fin_de_mes(anio, mes)
    destino = RAW / "imss" / f"asg_durango_{fecha}.parquet"
    if destino.exists() and not sobrescribir:
        return False
    destino.parent.mkdir(parents=True, exist_ok=True)

    url = recursos_del_anio(anio).get(f"asg-{fecha}.csv")
    if url is None:
        print(f"[imss] {fecha}: no publicado en datos.imss.gob.mx, se omite")
        return False
    # Solo se descarga por HTTPS y desde el dominio del IMSS.
    url = "https://" + url.split("://", 1)[-1]
    if not url.startswith("https://datos.imss.gob.mx/"):
        raise RuntimeError(f"[imss] {fecha}: URL fuera de datos.imss.gob.mx: {url}")

    temporal = destino.with_suffix(".csv.part")
    try:
        bajar_con_reintentos(url, temporal, fecha)
        filtrar_csv(temporal, fecha, destino)
    finally:
        temporal.unlink(missing_ok=True)
    return True


def filtrar_csv(csv: Path, fecha: str, destino: Path) -> None:
    """Lee un CSV nacional por bloques y guarda solo Durango en destino."""
    partes = []
    lector = pd.read_csv(csv, sep=SEP, encoding=ENCODING, dtype=str, chunksize=CHUNK)
    for bloque in lector:
        bloque.columns = [c.strip().lower() for c in bloque.columns]
        ent = bloque[COL_ENTIDAD].str.strip().str.zfill(2)
        partes.append(bloque[ent == CVE_ENT_INEGI])

    df = pd.concat(partes, ignore_index=True)
    if df.empty:
        raise RuntimeError(f"[imss] {fecha}: el filtro cve_entidad={CVE_ENT_INEGI} dejó 0 filas")
    df["fecha"] = fecha
    df.to_parquet(destino, index=False)
    print(f"[imss] {fecha}: {len(df):,} filas de Durango", flush=True)


def procesar_locales(carpeta: Path, sobrescribir: bool = False) -> None:
    """Procesa CSV bajados a mano desde el navegador (asg-AAAA-MM-DD.csv).

    Para cuando el portal bloquea al script: los archivos se bajan en el navegador y
    aquí solo se filtran. No se borran ni se mueven los CSV originales.
    """
    archivos = sorted(carpeta.glob("asg-[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]*.csv"))
    if not archivos:
        sys.exit(f"[imss] no hay archivos asg-AAAA-MM-DD.csv en {carpeta}")
    for csv in archivos:
        fecha = csv.name[4:14]  # tolera "asg-2026-01-31 (1).csv"
        destino = RAW / "imss" / f"asg_durango_{fecha}.parquet"
        if destino.exists() and not sobrescribir:
            print(f"[imss] {fecha}: ya existe, se omite")
            continue
        destino.parent.mkdir(parents=True, exist_ok=True)
        filtrar_csv(csv, fecha, destino)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--desde", default="2015-01")
    p.add_argument("--hasta", default="2026-12")
    p.add_argument("--sobrescribir", action="store_true")
    p.add_argument("--max-archivos", type=int, default=None,
                   help="descarga a lo más N archivos nuevos y termina (lotes diarios)")
    p.add_argument("--pausa-min", type=float, default=PAUSA_S / 60,
                   help="minutos de pausa después de cada archivo bajado")
    p.add_argument("--esperar-bloqueo-h", type=float, default=0,
                   help="si el portal da 403, espera estas horas y reintenta en vez de terminar")
    p.add_argument("--max-bloqueos", type=int, default=12,
                   help="con --esperar-bloqueo-h: se rinde tras N bloqueos seguidos")
    p.add_argument("--locales", type=Path, default=None,
                   help="carpeta con CSV bajados a mano; no se conecta al portal")
    args = p.parse_args()
    if args.locales:
        procesar_locales(args.locales.expanduser(), args.sobrescribir)
        return
    fallidos = []
    bajados = 0
    bloqueos_seguidos = 0
    for anio, mes in tqdm(meses(args.desde, args.hasta)):
        try:
            while True:
                try:
                    bajo = descargar_mes(anio, mes, args.sobrescribir)
                    bloqueos_seguidos = 0
                    break
                except Bloqueado as e:
                    bloqueos_seguidos += 1
                    if not args.esperar_bloqueo_h or bloqueos_seguidos > args.max_bloqueos:
                        raise
                    print(f"[imss] {time.strftime('%H:%M')} 403 ({e}); bloqueo {bloqueos_seguidos} "
                          f"de {args.max_bloqueos}, espera {args.esperar_bloqueo_h:g} h", flush=True)
                    _cache_paquetes.clear()
                    time.sleep(args.esperar_bloqueo_h * 3600)
            if bajo:
                bajados += 1
                if args.max_archivos and bajados >= args.max_archivos:
                    print(f"[imss] lote de {bajados} archivos listo; sigue mañana con el mismo comando")
                    break
                print(f"[imss] {time.strftime('%H:%M')} pausa de {args.pausa_min:g} min", flush=True)
                time.sleep(args.pausa_min * 60)
                if bajados % DESCANSO_CADA == 0:
                    print(f"[imss] descanso de {DESCANSO_S // 60} min tras {bajados} archivos")
                    time.sleep(DESCANSO_S)
        except Bloqueado as e:
            sys.exit(f"[imss] el portal bloqueó la IP ({e}). Se detiene sin reintentar; "
                     "esperar a que datos.imss.gob.mx cargue en el navegador y volver a correr.")
        except requests.RequestException as e:
            # Un mes caído no detiene los demás; al volver a correr se reintenta.
            print(f"[imss] {fin_de_mes(anio, mes)}: falló tras {INTENTOS} intentos: {e}")
            fallidos.append(fin_de_mes(anio, mes))
    if fallidos:
        sys.exit(f"[imss] meses sin descargar ({len(fallidos)}): {', '.join(fallidos)}. Vuelve a correr make imss.")


if __name__ == "__main__":
    main()
