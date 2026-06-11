"""
Conector con Google Sheets — Induu Stars ⭐
Lee la hoja 'Ventas' y calcula métricas de ingresos
"""

import os
import gspread
import pandas as pd
from datetime import datetime, timedelta
from google.oauth2.service_account import Credentials
from config import SPREADSHEET_ID, CREDENTIALS_FILE

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets.readonly",
    "https://www.googleapis.com/auth/drive.readonly",
]

HOJA_VENTAS = "Ventas"

COL_FECHA    = "FECHA"
COL_PRODUCTO = "DESCRIPCIÓN PRODUCTO"
COL_CANTIDAD = "CANTIDAD"
COL_PRECIO   = "PRECIO UNITARIO ($)"
COL_TOTAL    = "TOTAL VENTA ($)"
COL_COSTO    = "COSTO PRODUCTO ($)"
COL_GANANCIA = "GANANCIA BRUTA ($)"


def _parsear_numero(val) -> float:
    """
    Google Sheets devuelve formato INGLÉS: "4,500.00" (coma=miles, punto=decimal)
    Ejemplos:
      "4,500.00"  → 4500.0
      "12,000.00" → 12000.0
      "4500"      → 4500.0
    """
    val = str(val).replace("$", "").replace(" ", "").strip()
    if val in ("", "-"):
        return 0.0
    val = val.replace(",", "")  # elimina separador de miles inglés
    try:
        return float(val)
    except ValueError:
        return 0.0


class SheetsInduuStars:

    def __init__(self):
        carpeta_actual = os.path.dirname(os.path.abspath(__file__))
        ruta_json = os.path.join(carpeta_actual, "credentials.json")
        creds = Credentials.from_service_account_file(ruta_json, scopes=SCOPES)
        cliente = gspread.authorize(creds)
        self.sheet = cliente.open_by_key(SPREADSHEET_ID)

    def _get_df(self) -> pd.DataFrame:
        hoja = self.sheet.worksheet(HOJA_VENTAS)
        raw  = hoja.get_all_values()

        if len(raw) < 3:
            return pd.DataFrame()

        # Fila 0 = título, Fila 1 = headers, Fila 2+ = datos
        headers = [h.replace("\n", " ").strip() for h in raw[1]]
        df = pd.DataFrame(raw[2:], columns=headers)

        # Filtrar filas vacías y fila TOTALES
        df = df[df[COL_FECHA].astype(str).str.strip() != ""].copy()
        df = df[df[COL_PRODUCTO].astype(str).str.strip() != ""].copy()
        df = df[~df[COL_FECHA].astype(str).str.upper().str.contains("TOTAL", na=False)].copy()

        if df.empty:
            return df

        # Parsear FECHA
        def parsear_fecha(val):
            val = str(val).strip()
            for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%d/%m/%y"):
                try:
                    return datetime.strptime(val, fmt)
                except ValueError:
                    continue
            try:
                n = float(val)
                return pd.Timestamp("1899-12-30") + pd.Timedelta(days=n)
            except ValueError:
                return pd.NaT

        df[COL_FECHA] = df[COL_FECHA].apply(parsear_fecha)
        df = df[df[COL_FECHA].notna()].copy()

        # Parsear números con formato inglés "4,500.00"
        for col in [COL_CANTIDAD, COL_PRECIO, COL_TOTAL, COL_COSTO, COL_GANANCIA]:
            df[col] = df[col].apply(_parsear_numero)

        # Calcular TOTAL y GANANCIA si vienen en 0
        mask_sin_total = df[COL_TOTAL] == 0
        df.loc[mask_sin_total, COL_TOTAL] = (
            df.loc[mask_sin_total, COL_CANTIDAD] * df.loc[mask_sin_total, COL_PRECIO]
        )
        mask_sin_gan = df[COL_GANANCIA] == 0
        df.loc[mask_sin_gan, COL_GANANCIA] = (
            df.loc[mask_sin_gan, COL_TOTAL] - df.loc[mask_sin_gan, COL_COSTO]
        )

        return df

    def _filtrar_rango(self, df: pd.DataFrame, desde: datetime, hasta: datetime) -> pd.DataFrame:
        return df[
            (df[COL_FECHA].dt.date >= desde.date()) &
            (df[COL_FECHA].dt.date <= hasta.date())
        ].copy()

    def _resumen_filas(self, df: pd.DataFrame) -> list:
        return [
            {
                "producto":        str(row[COL_PRODUCTO]),
                "cantidad":        int(row[COL_CANTIDAD]),
                "precio_unitario": float(row[COL_PRECIO]),
                "total_venta":     float(row[COL_TOTAL]),
                "costo":           float(row[COL_COSTO]),
                "ganancia":        float(row[COL_GANANCIA]),
            }
            for _, row in df.iterrows()
        ]

    def _metricas(self, df: pd.DataFrame) -> dict:
        total_ventas   = float(df[COL_TOTAL].sum())
        total_costo    = float(df[COL_COSTO].sum())
        total_ganancia = float(df[COL_GANANCIA].sum())
        transacciones  = len(df)
        unidades       = int(df[COL_CANTIDAD].sum())
        ticket_prom    = (total_ventas / transacciones) if transacciones > 0 else 0
        margen         = (total_ganancia / total_ventas * 100) if total_ventas > 0 else 0
        top            = "—"
        if not df.empty:
            top = df.groupby(COL_PRODUCTO)[COL_CANTIDAD].sum().idxmax()
        return {
            "transacciones":     transacciones,
            "unidades_vendidas": unidades,
            "total_ventas":      total_ventas,
            "total_costo":       total_costo,
            "total_ganancia":    total_ganancia,
            "ticket_promedio":   ticket_prom,
            "margen_porcentaje": margen,
            "producto_estrella": top,
        }

    def ventas_dia(self) -> dict:
        df   = self._get_df()
        hoy  = datetime.now()
        df_r = self._filtrar_rango(df, hoy, hoy)
        m    = self._metricas(df_r)
        return {"fecha": hoy.strftime("%d/%m/%Y"), "filas": self._resumen_filas(df_r), **m}

    def ventas_semana(self) -> dict:
        df     = self._get_df()
        hoy    = datetime.now()
        inicio = hoy - timedelta(days=6)

        dias = []
        for i in range(7):
            dia    = inicio + timedelta(days=i)
            df_dia = self._filtrar_rango(df, dia, dia)
            dias.append({
                "fecha":    dia.strftime("%d/%m"),
                "total":    float(df_dia[COL_TOTAL].sum()),
                "costo":    float(df_dia[COL_COSTO].sum()),
                "ganancia": float(df_dia[COL_GANANCIA].sum()),
                "items":    int(df_dia[COL_CANTIDAD].sum()),
            })

        df_r = self._filtrar_rango(df, inicio, hoy)
        return {"dias": dias, **self._metricas(df_r)}

    def ventas_quincena(self) -> dict:
        df     = self._get_df()
        hoy    = datetime.now()
        inicio = hoy - timedelta(days=14)

        dias = []
        for i in range(15):
            dia    = inicio + timedelta(days=i)
            df_dia = self._filtrar_rango(df, dia, dia)
            dias.append({
                "fecha":    dia.strftime("%d/%m"),
                "total":    float(df_dia[COL_TOTAL].sum()),
                "costo":    float(df_dia[COL_COSTO].sum()),
                "ganancia": float(df_dia[COL_GANANCIA].sum()),
                "items":    int(df_dia[COL_CANTIDAD].sum()),
            })

        df_r = self._filtrar_rango(df, inicio, hoy)
        return {"desde": inicio.strftime("%d/%m"), "hasta": hoy.strftime("%d/%m"), "dias": dias, **self._metricas(df_r)}

    def ventas_mes(self) -> dict:
        df         = self._get_df()
        hoy        = datetime.now()
        inicio_mes = hoy.replace(day=1)
        df_mes     = self._filtrar_rango(df, inicio_mes, hoy)
        m          = self._metricas(df_mes)

        top = (
            df_mes.groupby(COL_PRODUCTO)
            .agg(cantidad=(COL_CANTIDAD, "sum"), total=(COL_TOTAL, "sum"))
            .reset_index()
            .sort_values("cantidad", ascending=False)
            .head(5)
        )
        top_lista = [
            {"producto": str(row[COL_PRODUCTO]), "cantidad": int(row["cantidad"]), "total": float(row["total"])}
            for _, row in top.iterrows()
        ]

        return {"mes": hoy.strftime("%B %Y").capitalize(), "top_productos": top_lista, **m}