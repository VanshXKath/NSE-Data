import os
import requests
from dotenv import load_dotenv
from nsepython import nse_fiidii

# Load secrets from .env (only needed locally; on Railway these are set in env variables)
load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def send_message(text: str):
    """Send message to Telegram"""
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "Markdown"  # Enables Markdown formatting
    }
    r = requests.post(url, json=payload)
    print("Telegram Response:", r.json())

def get_net_symbol(net_value: float) -> str:
    """Return 🟢 if net positive, else 🔴"""
    return "🟢" if net_value >= 0 else "🔴"

def get_market_report():
    """Get today's NSE FII/DII report"""
    df = nse_fiidii()  # Returns a pandas DataFrame

    # Clean category names
    df['category'] = df['category'].str.strip().str.replace('*', '', regex=False).str.replace('**', '', regex=False)

    # Extract rows
    fii_row = df[df['category'].str.contains('FII', case=False)].iloc[0]
    dii_row = df[df['category'].str.contains('DII', case=False)].iloc[0]

    # Convert to numeric
    fii_net = float(fii_row['netValue'])
    dii_net = float(dii_row['netValue'])

    fii_symbol = get_net_symbol(fii_net)
    dii_symbol = get_net_symbol(dii_net)

    # Conclusion
    if abs(fii_net) > abs(dii_net):
        conclusion = "🔔 Foreign Institutional Investors purchased more today."
    elif abs(dii_net) > abs(fii_net):
        conclusion = "🔔 Domestic Institutional Investors purchased more today."
    else:
        conclusion = "🔔 Both FII and DII have equal net flows today."

    report = (
        f"*🏛 NSE Daily FII/DII Report*\n"
        f"_Date: {fii_row['date']}_\n\n"
        f"*💸 Foreign Institutional Investors (FII)*\n"
        f"• Buy: ₹{float(fii_row['buyValue']):,.2f} Cr\n"
        f"• Sell: ₹{float(fii_row['sellValue']):,.2f} Cr\n"
        f"• *Net:* {fii_symbol} ₹{fii_net:,.2f} Cr\n\n"
        f"*🏦 Domestic Institutional Investors (DII)*\n"
        f"• Buy: ₹{float(dii_row['buyValue']):,.2f} Cr\n"
        f"• Sell: ₹{float(dii_row['sellValue']):,.2f} Cr\n"
        f"• *Net:* {dii_symbol} ₹{dii_net:,.2f} Cr\n\n"
        f"{conclusion}\n\n"
        f"📊 _Report generated manually_"
    )
    return report

if __name__ == "__main__":
    try:
        msg = get_market_report()
        send_message(msg)
    except Exception as e:
        send_message(f"⚠️ Error fetching report: {e}")
        print("Error details:", e)
