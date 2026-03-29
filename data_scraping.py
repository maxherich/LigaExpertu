from bs4 import BeautifulSoup, SoupStrainer
import requests
from tkinter import messagebox
# --- PART 1: DATA SCRAPING (Logic in English) ---

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}

def get_current_round():
    url = "https://www.chanceliga.cz/tabulka"
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()

    except Exception as e:
        messagebox.showerror("Chyba", f"Chyba připojení:\n{e}")
        return []

    soup = BeautifulSoup(response.text, 'html.parser')
    table_html = soup.find('table', class_='table')

    if not table_html:
        return []

    row = table_html.find_all('tr')[1]
    current_round = row.find_all('td')[4].text.strip()


    return int(current_round) + 1

def get_table_data():
    url = "https://www.chanceliga.cz/tabulka"
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()

    except Exception as e:
        messagebox.showerror("Chyba", f"Chyba připojení:\n{e}")
        return []

    soup = BeautifulSoup(response.text, 'html.parser')
    table_html = soup.find('table', class_='table')

    if not table_html:
        return []
    team_data = []
    rows = table_html.find_all('tr')

    for row in rows[1:]:
        columns = row.find_all('td')
        if len(columns) < 10:
            continue
        try:
            rank = columns[0].text.strip().replace('.', '')
            img_tag = row.find('img')
            if img_tag:
                logo_url = img_tag.get('src') or img_tag.get('data-src')

            # Team name index 3 (based on previous fix)
            team_name = columns[3].text.strip()
            matches = columns[4].text.strip()
            wins = columns[5].text.strip()
            draws = columns[6].text.strip()
            losses = columns[7].text.strip()
            score = f"{columns[8].text.strip()}:{columns[9].text.strip()}"
            points = columns[11].text.strip()

            team_data.append({
                "rank": rank, "logo_url": logo_url, "name": team_name,
                "p": matches, "w": wins, "d": draws, "l": losses,
                "score": score, "pts": points
            })
        except:
            continue

    return team_data

def get_schedule_data(round_number):
    # Dynamic URL based on the round number (1-30)
    url = f"https://www.chanceliga.cz/rozpis-zapasu/2026?type=1&id_stage=1&month=0&round={round_number}"

    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
    except Exception as e:
        print(f"Connection error: {e}")
        return []

    only_games = SoupStrainer(class_='game')
    soup = BeautifulSoup(response.text, 'lxml', parse_only=only_games)
    matches_data = []

    # Matches are usually in 'a' tags with class 'match-row' or similar div structures
    # We will look for elements that look like match rows
    match_rows = soup.find_all(class_='game')

    if not match_rows:
        match_rows = soup.find_all('td')

    for row in match_rows:
        try:
            # HOME TEAM
            home_elem = row.find(class_='team home')
            if home_elem:
                home_name = home_elem.find(class_='hidden-xs').text.strip()
            else:
                home_name = "Home"

            # Find Home Logo
            home_elem_img = row.find(class_='logo')
            if home_elem:
                home_img = home_elem_img.find('img')
            if home_img:
                home_logo = home_img.get('src') or home_img.get('data-src')

            # AWAY TEAM
            away_elem = row.find(class_='team away')
            if away_elem:
                away_name = away_elem.find(class_='hidden-xs').text.strip()
            else:
                away_name = "Away"

            # Find Away Logo
            away_elem_img = row.find_all(class_='logo')[1]
            if away_elem:
                away_img = away_elem_img.find('img')
                if away_img:
                    away_logo = away_img.get('src') or away_img.get('data-src')

            # SCORE or TIME
            # Usually found in the middle
            score_elem = row.find(class_='score')
            time_elem = row.find(class_='time')

            state_info = ""
            if score_elem and score_elem.text.strip():
                state_info = score_elem.text.strip()  # e.g. "2:1"
            elif time_elem:
                state_info = time_elem.text.strip()  # e.g. "18:00"

            # DATE
            #date_elem = row.find(class_='match-row__date')
            #date_info = date_elem.text.strip() if date_elem else ""

            # Check if we have valid data (sometimes header rows are picked up)
            if home_name and away_name and home_name != "Home":
                matches_data.append({
                    "home_name": home_name,
                    "home_logo": home_logo,
                    "away_name": away_name,
                    "away_logo": away_logo,
                    "info": state_info,  # Score or Time
                    #"date": date_info
                })
        except Exception:
            continue

    return matches_data
