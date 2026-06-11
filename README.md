# ⭐ Induu Stars — Bot de Ventas para Telegram

Bot personal que se conecta a tu Google Sheets y te muestra el resumen
de ventas directamente en Telegram, sin tener que abrir la planilla.

---

## 📁 Estructura del proyecto

```
induu_stars_bot/
├── bot.py              ← Lógica del bot y comandos de Telegram
├── sheets.py           ← Conector con Google Sheets y cálculo de métricas
├── config.py           ← Variables de configuración (lee el .env)
├── requirements.txt    ← Dependencias de Python
├── .env.example        ← Plantilla del archivo .env (renombrarlo a .env)
├── credentials.json    ← (VOS LO PONÉS) Credenciales de Google
└── README.md           ← Este archivo
```

---

## 🚀 Cómo configurarlo paso a paso

### 1. Instalar Python

Necesitás Python 3.10 o superior.
Descargalo de https://www.python.org/downloads/ si no lo tenés.

---

### 2. Crear el bot en Telegram

1. Abrí Telegram y buscá **@BotFather**
2. Escribí `/newbot`
3. Elegí un nombre (ej: *Induu Stars Bot*)
4. Elegí un username (ej: *induustars_bot*)
5. BotFather te va a dar un **token** → guardalo, lo vas a necesitar

Para obtener tu **Chat ID**:
1. Buscá **@userinfobot** en Telegram
2. Escribí `/start`
3. Te va a mostrar tu ID numérico → guardalo también

---

### 3. Configurar Google Sheets con Service Account

#### a) Crear proyecto en Google Cloud

1. Entrá a https://console.cloud.google.com/
2. Creá un proyecto nuevo (ej: *Induu Stars Bot*)
3. En el menú lateral → **APIs y Servicios** → **Biblioteca**
4. Habilitá:
   - **Google Sheets API**
   - **Google Drive API**

#### b) Crear Service Account

1. En **APIs y Servicios** → **Credenciales**
2. Clic en **+ Crear credenciales** → **Cuenta de servicio**
3. Ponele un nombre (ej: *induu-bot*)
4. Clic en **Crear y continuar** → **Listo**
5. Hacé clic en la cuenta de servicio recién creada
6. Ir a la pestaña **Claves** → **Agregar clave** → **Crear nueva clave** → JSON
7. Se va a descargar un archivo `.json` → renombralo a `credentials.json`
8. Copiá ese archivo dentro de la carpeta `induu_stars_bot/`

#### c) Compartir la planilla con el bot

1. Abrí el archivo `credentials.json` y buscá el campo `client_email`
   (algo como `induu-bot@tu-proyecto.iam.gserviceaccount.com`)
2. Abrí tu Google Sheets
3. Hacé clic en **Compartir** (arriba a la derecha)
4. Pegá el `client_email` y dale acceso de **Lector**

#### d) Obtener el ID de la planilla

De la URL de tu Google Sheets:
```
https://docs.google.com/spreadsheets/d/  →ESTE_ES_EL_ID←  /edit
```

---

### 4. Configurar el archivo .env

1. Renombrá `.env.example` a `.env`
2. Completá los valores:

```env
TELEGRAM_TOKEN=el_token_que_te_dio_botfather
OWNER_CHAT_ID=tu_id_de_telegram
SPREADSHEET_ID=el_id_de_tu_planilla
CREDENTIALS_FILE=credentials.json
```

---

### 5. Instalar dependencias

Abrí una terminal en la carpeta del proyecto y ejecutá:

```bash
pip install -r requirements.txt
```

---

### 6. Ejecutar el bot

```bash
python bot.py
```

Vas a ver en la terminal:
```
⭐ Bot Induu Stars iniciado...
```

Ahora abrí Telegram, buscá tu bot y escribí `/start` 🎉

---

## 📊 Estructura esperada de la planilla

La hoja debe llamarse **Ventas** y tener estos encabezados exactos en la fila 3:

| FECHA | DESCRIPCIÓN PRODUCTO | CANTIDAD | PRECIO UNITARIO ($) | TOTAL VENTA ($) | COSTO PRODUCTO ($) | GANANCIA BRUTA ($) |
|-------|---------------------|----------|--------------------|-----------------|--------------------|-------------------|

- **FECHA**: puede estar como número serial de Excel o como fecha normal
- **TOTAL VENTA** y **GANANCIA BRUTA**: el bot las calcula automáticamente si están vacías
- Las filas 1 y 2 pueden tener texto descriptivo (el bot las ignora)

---

## 🤖 Comandos disponibles

| Botón / Comando       | Descripción                              |
|-----------------------|------------------------------------------|
| 📅 Ventas del Día     | Detalle completo de las ventas de hoy    |
| 📆 Ventas por Semana  | Totales diarios de los últimos 7 días    |
| 🗓️ Ventas Quincena   | Totales diarios de los últimos 15 días   |
| 📊 Ventas del Mes     | Resumen + top productos del mes en curso |
| ❌ Finalizar           | Cierra el menú                           |

---

## ⚠️ Notas

- El bot solo responde a **tu Chat ID** — nadie más puede usarlo
- El archivo `credentials.json` y el `.env` **NO los subas a GitHub** (son privados)
- Para mantener el bot corriendo 24/7 podés usar un servicio como Railway, Render o una Raspberry Pi
