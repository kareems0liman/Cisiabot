import os
import requests
from bs4 import BeautifulSoup

URL = "https://testcisia.it/calendario.php?tolc=cents&l=gb&lingua=inglese"
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

def send_telegram(message):
    api_url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    requests.post(api_url, data={"chat_id": CHAT_ID, "text": message}, timeout=15)

def main():
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(URL, headers=headers, timeout=20)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    matches = []

    for row in soup.find_all("tr"):
        cols = [td.get_text(" ", strip=True) for td in row.find_all("td")]
        if len(cols) < 8:
            continue

        fmt, university, _, city, deadline, seats, state, exam_date = cols[:8]

        if "CENT@HOME" in fmt.upper() and "NOT LONGER AVAILABLE" in state.upper():
            matches.append(
                f"University: {university} ({city})\n"
                f"Exam Date: {exam_date}\n"
                f"Seats: {seats} | Deadline: {deadline}"
            )

    if matches:
        msg = "CENT@HOME seats are AVAILABLE!\n\n" + "\n\n".join(matches) + f"\n\nBook here: {URL}"
        send_telegram(msg)
        print("Alert sent!")
    else:
        print("No CENT@HOME seats available right now.")

if __name__ == "__main__":
    main()
