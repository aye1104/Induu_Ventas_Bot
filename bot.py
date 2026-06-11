"""
import logging
from telegram import ReplyKeyboardRemove, Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from sheets import SheetsInduuStars
from config import TELEGRAM_TOKEN, OWNER_CHAT_ID

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# ─────────────────────────────────────────
# FORMATEADOR PESOS ARGENTINOS
# ─────────────────────────────────────────
def pesos(valor: float) -> str:
    
    return f"${int(round(valor)):,}".replace(",", ".")


# ─────────────────────────────────────────
# TECLADO PRINCIPAL
# ─────────────────────────────────────────
MENU_TECLADO = ReplyKeyboardMarkup(
    [
        ["📅 Resumen Día",     "📆 Resumen Semana"],
        ["🗓️ Resumen Quincena", "📊 Resumen Mes"],
        ["❌ Finalizar"]
    ],
    resize_keyboard=True
)

sheets = SheetsInduuStars()


# ─────────────────────────────────────────
# DECORADOR: SOLO EL DUEÑO
# ─────────────────────────────────────────
def solo_dueño(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if str(update.effective_chat.id) != str(OWNER_CHAT_ID):
            await update.message.reply_text("⛔ No tenés acceso a este bot.")
            return
        return await func(update, context)
    return wrapper


# ─────────────────────────────────────────
# /start — BIENVENIDA
# ─────────────────────────────────────────
@solo_dueño
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "⭐ *¡Bienvenida a Induu Stars!* ⭐\n\n"
        "Hola! Soy tu asistente de ventas 👗✨\n"
        "Acá podés consultar cómo van los ingresos "
        "sin tener que abrir el Google Sheets.\n\n"
        "¿Qué querés ver hoy? 👇",
        parse_mode="Markdown",
        reply_markup=MENU_TECLADO
    )


# ─────────────────────────────────────────
# RESUMEN DÍA
# ─────────────────────────────────────────
@solo_dueño
async def cmd_ventas_dia(update, context):
    await update.message.reply_text("⏳ Calculando resumen del día...")
    d = sheets.ventas_dia()

    if not d["filas"]:
        await update.message.reply_text(
            f"📅 *Resumen del Día — {d['fecha']}*\n\nTodavía no hay ventas registradas hoy. 🕐",
            parse_mode="Markdown", reply_markup=MENU_TECLADO
        )
        return

    # Mensaje 1: resumen general
    msg = (
        f"📅 *Resumen del Día — {d['fecha']}*\n"
        f"══════════════════════\n"
        f"🛍️ Transacciones: {d['transacciones']}\n"
        f"📦 Unidades vendidas: {d['unidades_vendidas']}\n"
        f"💡 Ticket promedio: {pesos(d['ticket_promedio'])}\n"
        f"──────────────────────\n"
        f"💰 Ingresos totales: {pesos(d['total_ventas'])}\n"
        f"📉 Costos totales: {pesos(d['total_costo'])}\n"
        f"✅ Ganancia bruta: {pesos(d['total_ganancia'])}\n"
        f"📈 Margen: {d['margen_porcentaje']:.1f}%\n"
        f"──────────────────────\n"
        f"⭐ Producto estrella: {d['producto_estrella']}\n"
    )
    await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=MENU_TECLADO)

# ─────────────────────────────────────────
# RESUMEN SEMANA
# ─────────────────────────────────────────
@solo_dueño
async def cmd_ventas_semana(update, context):
    await update.message.reply_text("⏳ Calculando resumen semanal...")
    d = sheets.ventas_semana()

    msg = "📆 *Resumen Semanal — Últimos 7 Días*\n══════════════════════\n\n"
    for dia in d["dias"]:
        if dia["total"] > 0:
            barra = "▓" * min(int(dia["total"] / 5000), 8)
            msg += f"📌 *{dia['fecha']}*: {pesos(dia['total'])} {barra} | Gan: {pesos(dia['ganancia'])}\n"
        else:
            msg += f"📌 *{dia['fecha']}*: sin ventas\n"

    msg += (
        f"\n══════════════════════\n"
        f"🛍️ Transacciones: {d['transacciones']}\n"
        f"📦 Unidades vendidas: {d['unidades_vendidas']}\n"
        f"💡 Ticket promedio: {pesos(d['ticket_promedio'])}\n"
        f"──────────────────────\n"
        f"💰 Ingresos: {pesos(d['total_ventas'])}\n"
        f"📉 Costos: {pesos(d['total_costo'])}\n"
        f"✅ Ganancia bruta: {pesos(d['total_ganancia'])}\n"
        f"📈 Margen: {d['margen_porcentaje']:.1f}%\n"
        f"──────────────────────\n"
        f"⭐ Producto estrella: {d['producto_estrella']}\n"
    )
    await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=MENU_TECLADO)


# ─────────────────────────────────────────
# RESUMEN QUINCENA
# ─────────────────────────────────────────
@solo_dueño
async def cmd_ventas_quincena(update, context):
    await update.message.reply_text("⏳ Calculando resumen de la quincena...")
    d = sheets.ventas_quincena()

    msg = f"🗓️ *Resumen Quincena — {d['desde']} al {d['hasta']}*\n══════════════════════\n\n"
    for dia in d["dias"]:
        if dia["total"] > 0:
            barra = "▓" * min(int(dia["total"] / 5000), 8)
            msg += f"📌 *{dia['fecha']}*: {pesos(dia['total'])} {barra} | Gan: {pesos(dia['ganancia'])}\n"

    msg += (
        f"\n══════════════════════\n"
        f"🛍️ Transacciones: {d['transacciones']}\n"
        f"📦 Unidades vendidas: {d['unidades_vendidas']}\n"
        f"💡 Ticket promedio: {pesos(d['ticket_promedio'])}\n"
        f"──────────────────────\n"
        f"💰 Ingresos: {pesos(d['total_ventas'])}\n"
        f"📉 Costos: {pesos(d['total_costo'])}\n"
        f"✅ Ganancia bruta: {pesos(d['total_ganancia'])}\n"
        f"📈 Margen: {d['margen_porcentaje']:.1f}%\n"
        f"──────────────────────\n"
        f"⭐ Producto estrella: {d['producto_estrella']}\n"
    )
    await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=MENU_TECLADO)


# ─────────────────────────────────────────
# RESUMEN MES
# ─────────────────────────────────────────
@solo_dueño
async def cmd_ventas_mes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("⏳ Calculando ventas del mes...")
    datos = sheets.ventas_mes()

    msg = (
        f"📊 *Ventas del Mes — {datos['mes']}*\n"
        f"══════════════════════\n\n"
    )

    if datos["top_productos"]:
        msg += "🏆 *Top Productos del Mes:*\n"
        medallas = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"]
        for i, p in enumerate(datos["top_productos"][:5]):
            msg += f"{medallas[i]} {p['producto']}: {p['cantidad']} uds. — {pesos(p['total'])}\n"
        msg += "\n"

    msg += (
        f"══════════════════════\n"
        f"📦 Total transacciones: {datos['transacciones']}\n"
        f"🛍️ Total unidades vendidas: {datos['unidades_vendidas']}\n"
        f"💰 Ingresos del mes: {pesos(datos['total_ventas'])}\n"
        f"📉 Costos del mes: {pesos(datos['total_costo'])}\n"
        f"✅ Ganancia bruta del mes: {pesos(datos['total_ganancia'])}\n"
        f"💡 Ticket promedio: {pesos(datos['ticket_promedio'])}\n"
        f"📈 Margen: {datos['margen_porcentaje']:.1f}%"
    )
    await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=MENU_TECLADO)


# ─────────────────────────────────────────
# FINALIZAR
# ─────────────────────────────────────────
@solo_dueño
async def cmd_finalizar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 *¡Hasta luego!*\n\n"
        "Que sigan los éxitos con Induu Stars ⭐🛍️\n"
        "Cuando quieras volver, escribí /start.",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove()
    )


# ─────────────────────────────────────────
# HANDLER GENERAL DE TEXTO (botones)
# ─────────────────────────────────────────
@solo_dueño
async def manejar_texto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = update.message.text
    handlers = {
        "📅 Resumen Día":       cmd_ventas_dia,
        "📆 Resumen Semana":    cmd_ventas_semana,
        "🗓️ Resumen Quincena": cmd_ventas_quincena,
        "📊 Resumen Mes":       cmd_ventas_mes,
        "❌ Finalizar":          cmd_finalizar,
    }
    handler = handlers.get(texto)
    if handler:
        await handler(update, context)
    else:
        await update.message.reply_text(
            "No entendí esa consulta. Usá los botones del menú 👇\n"
            "O escribí /start para volver al inicio.",
            reply_markup=MENU_TECLADO
        )


# ─────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────
def main():
    app = (
        Application.builder()
        .token(TELEGRAM_TOKEN)
        .connect_timeout(60.0)
        .read_timeout(60.0)
        .build()
    )

    app.add_handler(CommandHandler("start",           cmd_start))
    app.add_handler(CommandHandler("ventas_dia",      cmd_ventas_dia))
    app.add_handler(CommandHandler("ventas_semana",   cmd_ventas_semana))
    app.add_handler(CommandHandler("ventas_quincena", cmd_ventas_quincena))
    app.add_handler(CommandHandler("ventas_mes",      cmd_ventas_mes))
    app.add_handler(CommandHandler("finalizar",       cmd_finalizar))

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, manejar_texto))

    print("Bot Induu Stars iniciado...")
    app.run_polling(close_loop=False)

if __name__ == "__main__":
    main()

"""


"""
Bot de Telegram — Induu Stars ⭐
Conecta con Google Sheets y muestra el resumen de ventas al dueño
"""

import logging
from telegram import ReplyKeyboardRemove, Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from sheets import SheetsInduuStars
from config import TELEGRAM_TOKEN, OWNER_CHAT_ID

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# ─────────────────────────────────────────
# FORMATEADOR PESOS ARGENTINOS
# ─────────────────────────────────────────
def pesos(valor: float) -> str:
    """$14.400 — punto como separador de miles, sin decimales."""
    return f"${int(round(valor)):,}".replace(",", ".")


# ─────────────────────────────────────────
# TECLADO PRINCIPAL
# ─────────────────────────────────────────
MENU_TECLADO = ReplyKeyboardMarkup(
    [
        ["📅 Resumen Día",     "📆 Resumen Semana"],
        ["🗓️ Resumen Quincena", "📊 Resumen Mes"],
        ["❌ Finalizar"]
    ],
    resize_keyboard=True
)

sheets = SheetsInduuStars()


# ─────────────────────────────────────────
# DECORADOR: SOLO EL DUEÑO
# ─────────────────────────────────────────
def solo_dueño(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if str(update.effective_chat.id) != str(OWNER_CHAT_ID):
            await update.message.reply_text("⛔ No tenés acceso a este bot.")
            return
        return await func(update, context)
    return wrapper


# ─────────────────────────────────────────
# /start — BIENVENIDA
# ─────────────────────────────────────────
@solo_dueño
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "⭐ *¡Bienvenida a Induu Stars!* ⭐\n\n"
        "Hola! Soy tu asistente de ventas 👗✨\n"
        "Acá podés consultar cómo van los ingresos "
        "sin tener que abrir el Google Sheets.\n\n"
        "¿Qué querés ver hoy? 👇",
        parse_mode="Markdown",
        reply_markup=MENU_TECLADO
    )


# ─────────────────────────────────────────
# RESUMEN DÍA
# ─────────────────────────────────────────
@solo_dueño
async def cmd_ventas_dia(update, context):
    await update.message.reply_text("⏳ Calculando resumen del día...")
    d = sheets.ventas_dia()

    if not d["filas"]:
        await update.message.reply_text(
            f"📅 *Resumen del Día — {d['fecha']}*\n\nTodavía no hay ventas registradas hoy. 🕐",
            parse_mode="Markdown", reply_markup=MENU_TECLADO
        )
        return

    # Mensaje 1: resumen general
    msg = (
        f"📅 *Resumen del Día — {d['fecha']}*\n"
        f"══════════════════════\n"
        f"🛍️ Transacciones: {d['transacciones']}\n"
        f"📦 Unidades vendidas: {d['unidades_vendidas']}\n"
        f"💡 Ticket promedio: {pesos(d['ticket_promedio'])}\n"
        f"──────────────────────\n"
        f"💰 Ingresos totales: {pesos(d['total_ventas'])}\n"
        f"📉 Costos totales: {pesos(d['total_costo'])}\n"
        f"✅ Ganancia bruta: {pesos(d['total_ganancia'])}\n"
        f"📈 Margen: {d['margen_porcentaje']:.1f}%\n"
        f"──────────────────────\n"
        f"⭐ Producto estrella: {d['producto_estrella']}\n"
    )
    await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=MENU_TECLADO)

    # Mensaje 2: detalle por producto
    msg2 = f"📅 *Ventas del Día — {d['fecha']}*\n══════════════════════\n\n"
    for f in d["filas"]:
        msg2 += (
            f"🛍️ *{f['producto']}*\n"
            f"   Cant: {f['cantidad']}  |  Unit: {pesos(f['precio_unitario'])}\n"
            f"   💵 Total: {pesos(f['total_venta'])}  |  Ganancia: {pesos(f['ganancia'])}\n\n"
        )
    msg2 += (
        f"══════════════════════\n"
        f"📦 Unidades vendidas: {d['unidades_vendidas']}\n"
        f"💰 Ingresos totales: {pesos(d['total_ventas'])}\n"
        f"✅ Ganancia bruta: {pesos(d['total_ganancia'])}"
    )
    await update.message.reply_text(msg2, parse_mode="Markdown", reply_markup=MENU_TECLADO)


# ─────────────────────────────────────────
# RESUMEN SEMANA
# ─────────────────────────────────────────
@solo_dueño
async def cmd_ventas_semana(update, context):
    await update.message.reply_text("⏳ Calculando resumen semanal...")
    d = sheets.ventas_semana()

    msg = "📆 *Resumen Semanal — Últimos 7 Días*\n══════════════════════\n\n"
    for dia in d["dias"]:
        if dia["total"] > 0:
            
            msg += f"📌 *{dia['fecha']}*: {pesos(dia["total"])} | Gan: {pesos(dia['ganancia'])}\n"
        else:
            msg += f"📌 *{dia['fecha']}*: sin ventas\n"

    msg += (
        f"\n══════════════════════\n"
        f"🛍️ Transacciones: {d['transacciones']}\n"
        f"📦 Unidades vendidas: {d['unidades_vendidas']}\n"
        f"💡 Ticket promedio: {pesos(d['ticket_promedio'])}\n"
        f"──────────────────────\n"
        f"💰 Ingresos: {pesos(d['total_ventas'])}\n"
        f"📉 Costos: {pesos(d['total_costo'])}\n"
        f"✅ Ganancia bruta: {pesos(d['total_ganancia'])}\n"
        f"📈 Margen: {d['margen_porcentaje']:.1f}%\n"
        f"──────────────────────\n"
        f"⭐ Producto estrella: {d['producto_estrella']}\n"
    )
    await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=MENU_TECLADO)


# ─────────────────────────────────────────
# RESUMEN QUINCENA
# ─────────────────────────────────────────
@solo_dueño
async def cmd_ventas_quincena(update, context):
    await update.message.reply_text("⏳ Calculando resumen de la quincena...")
    d = sheets.ventas_quincena()

    msg = f"🗓️ *Resumen Quincena — {d['desde']} al {d['hasta']}*\n══════════════════════\n\n"
    for dia in d["dias"]:
        if dia["total"] > 0:
            
            msg += f"📌 *{dia['fecha']}*: {pesos(dia["total"])} | Gan: {pesos(dia['ganancia'])}\n"

    msg += (
        f"\n══════════════════════\n"
        f"🛍️ Transacciones: {d['transacciones']}\n"
        f"📦 Unidades vendidas: {d['unidades_vendidas']}\n"
        f"💡 Ticket promedio: {pesos(d['ticket_promedio'])}\n"
        f"──────────────────────\n"
        f"💰 Ingresos: {pesos(d['total_ventas'])}\n"
        f"📉 Costos: {pesos(d['total_costo'])}\n"
        f"✅ Ganancia bruta: {pesos(d['total_ganancia'])}\n"
        f"📈 Margen: {d['margen_porcentaje']:.1f}%\n"
        f"──────────────────────\n"
        f"⭐ Producto estrella: {d['producto_estrella']}\n"
    )
    await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=MENU_TECLADO)


# ─────────────────────────────────────────
# RESUMEN MES
# ─────────────────────────────────────────
@solo_dueño
async def cmd_ventas_mes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("⏳ Calculando ventas del mes...")
    datos = sheets.ventas_mes()

    msg = (
        f"📊 *Ventas del Mes — {datos['mes']}*\n"
        f"══════════════════════\n\n"
    )

    if datos["top_productos"]:
        msg += "🏆 *Top Productos del Mes:*\n"
        medallas = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"]
        for i, p in enumerate(datos["top_productos"][:5]):
            msg += f"{medallas[i]} {p['producto']}: {p['cantidad']} uds. — {pesos(p['total'])}\n"
        msg += "\n"

    msg += (
        f"══════════════════════\n"
        f"📦 Total transacciones: {datos['transacciones']}\n"
        f"🛍️ Total unidades vendidas: {datos['unidades_vendidas']}\n"
        f"💰 Ingresos del mes: {pesos(datos['total_ventas'])}\n"
        f"📉 Costos del mes: {pesos(datos['total_costo'])}\n"
        f"✅ Ganancia bruta del mes: {pesos(datos['total_ganancia'])}\n"
        f"💡 Ticket promedio: {pesos(datos['ticket_promedio'])}\n"
        f"📈 Margen: {datos['margen_porcentaje']:.1f}%"
    )
    await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=MENU_TECLADO)


# ─────────────────────────────────────────
# FINALIZAR
# ─────────────────────────────────────────
@solo_dueño
async def cmd_finalizar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 *¡Hasta luego!*\n\n"
        "Que sigan los éxitos con Induu Stars ⭐🛍️\n"
        "Cuando quieras volver, escribí /start.",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove()
    )


# ─────────────────────────────────────────
# HANDLER GENERAL DE TEXTO (botones)
# ─────────────────────────────────────────
@solo_dueño
async def manejar_texto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = update.message.text
    handlers = {
        "📅 Resumen Día":       cmd_ventas_dia,
        "📆 Resumen Semana":    cmd_ventas_semana,
        "🗓️ Resumen Quincena": cmd_ventas_quincena,
        "📊 Resumen Mes":       cmd_ventas_mes,
        "❌ Finalizar":          cmd_finalizar,
    }
    handler = handlers.get(texto)
    if handler:
        await handler(update, context)
    else:
        await update.message.reply_text(
            "No entendí esa consulta. Usá los botones del menú 👇\n"
            "O escribí /start para volver al inicio.",
            reply_markup=MENU_TECLADO
        )


# ─────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────
def main():
    app = (
        Application.builder()
        .token(TELEGRAM_TOKEN)
        .connect_timeout(60.0)
        .read_timeout(60.0)
        .build()
    )

    app.add_handler(CommandHandler("start",           cmd_start))
    app.add_handler(CommandHandler("ventas_dia",      cmd_ventas_dia))
    app.add_handler(CommandHandler("ventas_semana",   cmd_ventas_semana))
    app.add_handler(CommandHandler("ventas_quincena", cmd_ventas_quincena))
    app.add_handler(CommandHandler("ventas_mes",      cmd_ventas_mes))
    app.add_handler(CommandHandler("finalizar",       cmd_finalizar))

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, manejar_texto))

    print("Bot Induu Stars iniciado...")
    app.run_polling(close_loop=False)

if __name__ == "__main__":
    main()