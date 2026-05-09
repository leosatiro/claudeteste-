import os
import yfinance as yf
import pandas as pd
from datetime import date
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

TICKERS = {
    "PETR4": "PETR4.SA",
    "ITUB4": "ITUB4.SA",
    "VALE3": "VALE3.SA",
}

NOMES = {
    "PETR4": "Petrobras",
    "ITUB4": "Itaú Unibanco",
    "VALE3": "Vale",
}

DATA_MIN = date(2025, 1, 2)


def buscar_cotacoes() -> pd.DataFrame:
    frames = {}
    fim = min(date.today(), date(2025, 12, 31))
    for nome, ticker_sa in TICKERS.items():
        raw = yf.download(ticker_sa, start=DATA_MIN, end=fim, auto_adjust=True, progress=False)
        frames[nome] = raw["Close"].squeeze()
    df = pd.DataFrame(frames)
    df.index = pd.to_datetime(df.index).date
    return df.dropna()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    texto = (
        "Olá! Sou o bot de ações brasileiras. 📈\n\n"
        "Use os comandos abaixo para consultar os dados:\n"
        "/cotacoes — Cotações atuais de PETR4, ITUB4 e VALE3\n"
        "/retorno — Retorno acumulado desde jan/2025\n"
        "/ajuda — Exibe esta mensagem de ajuda"
    )
    await update.message.reply_text(texto)


async def ajuda(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    texto = (
        "Comandos disponíveis:\n\n"
        "/cotacoes — Cotações atuais (preço de fechamento mais recente)\n"
        "/retorno — Retorno percentual acumulado desde jan/2025\n"
        "/ajuda — Exibe esta mensagem de ajuda"
    )
    await update.message.reply_text(texto)


async def cotacoes(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("Buscando cotações, aguarde...")
    try:
        df = buscar_cotacoes()
        if df.empty:
            await update.message.reply_text("Nenhum dado encontrado para o período.")
            return

        ultima_data = df.index[-1].strftime("%d/%m/%Y")
        linhas = [f"Cotações de {ultima_data}:\n"]
        for ticker in TICKERS:
            preco = df[ticker].iloc[-1]
            var = df[ticker].pct_change().iloc[-1] * 100
            sinal = "+" if var >= 0 else ""
            linhas.append(f"{ticker} ({NOMES[ticker]}): R$ {preco:.2f}  ({sinal}{var:.2f}% no dia)")

        await update.message.reply_text("\n".join(linhas))
    except Exception as e:
        await update.message.reply_text(f"Erro ao buscar cotações: {e}")


async def retorno(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("Calculando retorno acumulado, aguarde...")
    try:
        df = buscar_cotacoes()
        if df.empty:
            await update.message.reply_text("Nenhum dado encontrado para o período.")
            return

        ultima_data = df.index[-1].strftime("%d/%m/%Y")
        linhas = [f"Retorno acumulado desde 02/01/2025 até {ultima_data}:\n"]
        for ticker in TICKERS:
            ret = ((df[ticker].iloc[-1] / df[ticker].iloc[0]) - 1) * 100
            sinal = "+" if ret >= 0 else ""
            emoji = "🟢" if ret >= 0 else "🔴"
            linhas.append(f"{emoji} {ticker} ({NOMES[ticker]}): {sinal}{ret:.2f}%")

        await update.message.reply_text("\n".join(linhas))
    except Exception as e:
        await update.message.reply_text(f"Erro ao calcular retorno: {e}")


def main() -> None:
    if not TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN não definido. Crie um arquivo .env com o token.")

    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("ajuda", ajuda))
    app.add_handler(CommandHandler("help", ajuda))
    app.add_handler(CommandHandler("cotacoes", cotacoes))
    app.add_handler(CommandHandler("retorno", retorno))

    print("Bot iniciado. Pressione Ctrl+C para parar.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
