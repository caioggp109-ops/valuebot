import telebot
import random
import string
from datetime import datetime

TOKEN = "8800461701:AAFhrrKUzXTu5-itXJkAPvMPtYCAMfR50KI"
bot = telebot.TeleBot(TOKEN)

user_data = {}

def gerar_id():
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=20))

def calcular_ev(odd_justa, odd_aval):
    return ((odd_aval / odd_justa) - 1) * 100

def calcular_kelly(odd_justa, odd_aval):
    p = 1 / odd_justa
    q = 1 - p
    b = odd_aval - 1
    kelly = max(0, ((p * b - q) / b) * 100)
    return kelly / 2

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message,
        "👋 Olá! Sou sua calculadora de Value Bet.\n\n"
        "Digite /calcular para iniciar uma nova análise."
    )

@bot.message_handler(commands=['calcular'])
def calcular(message):
    user_data[message.chat.id] = {}
    msg = bot.reply_to(message, "📊 Qual é o *mercado*? (ex: 2-Resultados, Ambas Marcam...)", parse_mode="Markdown")
    bot.register_next_step_handler(msg, receber_mercado)

def receber_mercado(message):
    user_data[message.chat.id]['mercado'] = message.text
    msg = bot.reply_to(message, "📌 Qual é a *odd de referência*? (ex: 1.877)", parse_mode="Markdown")
    bot.register_next_step_handler(msg, receber_odd_ref)

def receber_odd_ref(message):
    try:
        user_data[message.chat.id]['odd_ref'] = float(message.text.replace(',', '.'))
        msg = bot.reply_to(message, "⚖️ Qual é a *odd justa*? (ex: 1.94)", parse_mode="Markdown")
        bot.register_next_step_handler(msg, receber_odd_justa)
    except:
        msg = bot.reply_to(message, "❌ Valor inválido. Digite um número como 1.877")
        bot.register_next_step_handler(msg, receber_odd_ref)

def receber_odd_justa(message):
    try:
        user_data[message.chat.id]['odd_justa'] = float(message.text.replace(',', '.'))
        msg = bot.reply_to(message, "🎯 Qual é a *odd avaliada*? (ex: 2.15)", parse_mode="Markdown")
        bot.register_next_step_handler(msg, receber_odd_aval)
    except:
        msg = bot.reply_to(message, "❌ Valor inválido. Digite um número como 1.94")
        bot.register_next_step_handler(msg, receber_odd_justa)

def receber_odd_aval(message):
    try:
        user_data[message.chat.id]['odd_aval'] = float(message.text.replace(',', '.'))
        msg = bot.reply_to(message, "💰 Qual é o valor da sua *banca* em R$? (ex: 1000)", parse_mode="Markdown")
        bot.register_next_step_handler(msg, receber_banca)
    except:
        msg = bot.reply_to(message, "❌ Valor inválido. Digite um número como 2.15")
        bot.register_next_step_handler(msg, receber_odd_aval)

def receber_banca(message):
    try:
        banca = float(message.text.replace(',', '.').replace('R$', '').strip())
        data = user_data[message.chat.id]

        mercado = data['mercado']
        odd_ref = data['odd_ref']
        odd_justa = data['odd_justa']
        odd_aval = data['odd_aval']

        ev = calcular_ev(odd_justa, odd_aval)
        kelly = calcular_kelly(odd_justa, odd_aval)
        stake = (kelly / 100) * banca
        is_value = odd_aval > odd_justa
        bet_id = gerar_id()
        agora = datetime.now().strftime("%H:%M")

        ev_str = f"+{ev:.2f}%" if ev >= 0 else f"{ev:.2f}%"
        value_str = "✅ Sim" if is_value else "❌ Não"

        mensagem = (
            f"*Mercado de {mercado}*\n\n"
            f"Id: `{bet_id}`\n"
            f"Odd de referência: {odd_ref:.3f}\n"
            f"Odd justa: {odd_justa:.2f}\n"
            f"Odd avaliada: {odd_aval:.2f}\n\n"
            f"EV: *{ev_str}*\n"
            f"% da banca (meio Kelly): *{kelly:.2f}%*\n"
            f"Stake sugerida: *R$ {stake:.2f}*\n\n"
            f"Value bet? {value_str}\n\n"
            f"🕐 {agora}"
        )

        bot.reply_to(message, mensagem, parse_mode="Markdown")
        bot.reply_to(message, "🔄 Digite /calcular para fazer uma nova análise.")

    except:
        msg = bot.reply_to(message, "❌ Valor inválido. Digite o valor da banca em reais.")
        bot.register_next_step_handler(msg, receber_banca)

print("Bot rodando...")
bot.infinity_polling()
