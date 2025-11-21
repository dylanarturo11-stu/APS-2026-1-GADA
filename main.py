import logging
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler

# 1. CONFIGURACIÓN
# --- ¡IMPORTANTE: REMPLAZA ESTO CON TU TOKEN REAL! ---
TOKEN = '8483268496:AAElle1pQI3d9Fw4yDDJCRWCtXvoogHCucQ' 
# ---------------------------------------------------

# Tu URL de Open-Meteo MODIFICADA.
# Agregamos 'weathercode' a la lista de datos 'daily'.
API_URL = "https://api.open-meteo.com/v1/forecast?latitude=19.42&longitude=-99.12766&daily=temperature_2m_max,temperature_2m_min,weathercode&timezone=auto"

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# --- NUEVA FUNCIÓN AUXILIAR ---
# Esta función traduce el código numérico WMO del clima a un emoji
def obtener_icono(codigo):
    if codigo == 0:
        return "☀️"  # Cielo despejado
    elif codigo in [1, 2, 3]:
        return "🌤️"  # Parcialmente nublado / Nublado
    elif codigo in [45, 48]:
        return "🌫️"  # Niebla
    elif codigo in [51, 53, 55, 56, 57]:
        return "🌦️"  # Llovizna
    elif codigo in [61, 63, 65, 66, 67, 80, 81, 82]:
        return "🌧️"  # Lluvia
    elif codigo in [71, 73, 75, 77, 85, 86]:
        return "❄️"  # Nieve
    elif codigo in [95, 96, 99]:
        return "⛈️"  # Tormenta eléctrica
    else:
        return "🌡️"  # Icono por defecto si el código es raro

# 2. FUNCIÓN PARA OBTENER EL CLIMA
def obtener_pronostico():
    try:
        response = requests.get(API_URL)
        if response.status_code == 200:
            data = response.json()
            daily = data.get('daily', {})
            
            # Extraemos las listas de datos
            fechas = daily.get('time', [])
            maximas = daily.get('temperature_2m_max', [])
            minimas = daily.get('temperature_2m_min', [])
            # NUEVO: Extraemos la lista de códigos de clima
            codigos_clima = daily.get('weathercode', [])
            
            mensaje = "📅 **Pronóstico para CDMX (Centro):**\n\n"
            
            # Iteramos sobre los primeros 3 días
            for i in range(3): 
                # Obtenemos el emoji correspondiente al código de ese día
                icono_dia = obtener_icono(codigos_clima[i])
                
                mensaje += f"🗓 **{fechas[i]}** {icono_dia}\n"
                mensaje += f"🔺 Máx: {maximas[i]}°C\n"
                mensaje += f"🔻 Mín: {minimas[i]}°C\n"
                mensaje += "-------------------\n"
            
            # NUEVO: Agregamos el enlace musical al final del reporte
            mensaje += "\n🎵 **Tu canción aleatoria de MOD ARCHIVE de hoy es:**\n"
            mensaje += "https://modarchive.org/index.php?request=view_random"
            
            return mensaje
        else:
            return f"Error al conectar con el servicio del clima (Código {response.status_code})."
    except Exception as e:
        return f"Ocurrió un error interno: {e}"

# 3. COMANDOS DEL BOT

# Comando /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(
        chat_id=update.effective_chat.id, 
        text="¡Hola! Soy tu bot meteorológico y musical. Escribe /clima para empezar."
    )

# Comando /clima
async def clima(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Avisamos que el bot está "pensando" (typing...)
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action='typing')
    
    texto_pronostico = obtener_pronostico()
    
    # Nota: Usamos parse_mode='Markdown' para que se vean las negritas en el enlace y títulos
    await context.bot.send_message(
        chat_id=update.effective_chat.id, 
        text=texto_pronostico,
        disable_web_page_preview=False # Permite que Telegram muestre la vista previa del link musical
    )

# 4. EJECUCIÓN PRINCIPAL
if __name__ == '__main__':
    # Construimos la aplicación
    application = ApplicationBuilder().token(TOKEN).build()
    
    start_handler = CommandHandler('start', start)
    clima_handler = CommandHandler('clima', clima)
    
    application.add_handler(start_handler)
    application.add_handler(clima_handler)
    
    print("El bot mejorado se está ejecutando...")
    application.run_polling()