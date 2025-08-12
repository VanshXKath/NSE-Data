import os
import requests
from dotenv import load_dotenv
from nsepython import nse_fiidii
from apscheduler.schedulers.blocking import BlockingScheduler
from pytz import timezone

# Load secrets from .env
load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def send_message(text: str):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "Markdown"  # Enables Markdown formatting
    }
    r = requests.post(url, json=payload)
    print("Telegram Response:", r.json())

def get_net_symbol(net_value: float) -> str:
    return "🟢" if net_value >= 0 else "🔴"

def get_market_report():
    df = nse_fiidii()  # This returns a pandas DataFrame

    # Normalize category names by stripping extra spaces and asterisks
    df['category'] = df['category'].str.strip().str.replace('*', '', regex=False).str.replace('**', '', regex=False)

    # Extract FII and DII rows
    fii_row = df[df['category'].str.contains('FII', case=False)].iloc[0]
    dii_row = df[df['category'].str.contains('DII', case=False)].iloc[0]

    # Convert string values to floats
    fii_net = float(fii_row['netValue'])
    dii_net = float(dii_row['netValue'])

    # Get symbols based on net value
    fii_symbol = get_net_symbol(fii_net)
    dii_symbol = get_net_symbol(dii_net)

    # Determine who purchased more overall
    conclusion = ""
    if abs(fii_net) > abs(dii_net):
        conclusion = f"🔔 Foreign Institutional Investors purchased more today."
    elif abs(dii_net) > abs(fii_net):
        conclusion = f"🔔 Domestic Institutional Investors purchased more today."
    else:
        conclusion = "🔔 Both FII and DII have equal net flows today."

    report = (
        f"🏛 NSE Daily FII/DII Report\n"
        f"Date: {fii_row['date']}\n\n"
        f"💸 Foreign Institutional Investors (FII)\n"
        f"• Buy: ₹{float(fii_row['buyValue']):,.2f} Cr\n"
        f"• Sell: ₹{float(fii_row['sellValue']):,.2f} Cr\n"
        f"• *Net: {fii_symbol} ₹{fii_net:,.2f} Cr\n\n"
        f"\n"
        f"🏦 Domestic Institutional Investors (DII)\n"
        f"• Buy: ₹{float(dii_row['buyValue']):,.2f} Cr\n"
        f"• Sell: ₹{float(dii_row['sellValue']):,.2f} Cr\n"
        f"• *Net: {dii_symbol} ₹{dii_net:,.2f} Cr\n\n"
        f"{conclusion}\n\n"
    )
    return report

def job():
    try:
        message = get_market_report()
        send_message(message)
    except Exception as e:
        send_message(f"⚠️ Error fetching report: {e}")
        print("Error details:", e)

if __name__ == "__main__":
    scheduler = BlockingScheduler(timezone=timezone('Asia/Kolkata'))
    
    # Run every day at 18:30 IST
    scheduler.add_job(job, 'cron', hour=18, minute=30)
    
    print("✅ Bot started. Will send report daily at 6:30 PM IST...")
    scheduler.start()
