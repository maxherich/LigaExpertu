import firebase_admin
from firebase_admin import credentials
from firebase_admin import db

# 1. Inicializace (vlož cestu ke svému staženému JSON klíči a URL databáze)
cred = credentials.Certificate("liga-expertu-cabb8-firebase-adminsdk-fbsvc-72d1039e1c.json")
firebase_admin.initialize_app(cred, {
    'databaseURL': 'https://liga-expertu-cabb8-default-rtdb.europe-west1.firebasedatabase.app/'
})

def create_user(username, password):
    ref = db.reference('users')
    ref.child(username).set({
        'password': password
    })
    save_score(username, 0)

def save_score(username, points):
    # Vytvoříme odkaz na větev 'leaderboard'
    ref = db.reference(f'users/{username}')
    # Uložíme data pod jménem hráče
    if ref.get().get('score') == None:
        ref.set({
            'password': ref.get().get('password'),
            'score': points
        })
    else:
        ref.update({
            'score': ref.get().get('score')+points
        })


def load_top_score():
    ref = db.reference('users')
    # Načteme všechna data a seřadíme je podle skóre
    data = ref.get()

    if data:
        # Seřazení v Pythonu (Firebase Realtime DB vrací slovník)
        sorted_leaderboard = sorted(data.items(), key=lambda x: x[1]['score'], reverse=True)
        return sorted_leaderboard
    return []

def login_check(username, password):
    # Vytvoříme odkaz přímo na konkrétního hráče
    ref = db.reference(f'users/{username}')
    data = ref.get()
    if data:
        # Pokud hráč existuje, vrátíme jeho skóre
        return data.get('password')
    else:
        create_user(username, password)
        ref = db.reference(f'users/{username}')
        data = ref.get()
        return data.get('password')

def save_user_selection(username, round_num, team_name):
    """Uloží vybraný tým uživatele pro konkrétní kolo do Firebase"""
    try:
        ref = db.reference(f'users/{username}/selections')
        ref.update({
            str(round_num): team_name
        })
        return True
    except Exception as e:
        print(f"Chyba při ukládání tipu: {e}")
        return False

def load_user_selection(username):
    """Načte všechny tipy uživatele z Firebase"""
    ref = db.reference(f'users/{username}/selections')
    data = ref.get()
    return data if data else {}

def get_users():
    ref = db.reference(f'users')
    return ref.get()

