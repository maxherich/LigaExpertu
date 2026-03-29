import tkinter as tk
from tkinter import messagebox, ttk
import requests
from PIL import Image, ImageTk
import io
from data_scraping import get_table_data, get_schedule_data, get_current_round
from db_connection import login_check, save_user_selection, load_user_selection, get_users, save_score, load_top_score

class UI:
    def __init__(self, root):
        self.root = root
        self.root.title("Liga Expertů | Fotbalový Tipovací Portál")
        self.root.geometry("1100x850")
        self.root.configure(bg="#1A1A1A")

        self.current_round = get_current_round()
        self.image_cache = []
        self.loged_user = ""
        self.selection_var = tk.StringVar(value="")
        self.user_selections = {}

        # --- TOP NAVIGATION ---
        self.nav_frame = tk.Frame(root, bg="#000000", height=60)
        self.nav_frame.pack(fill="x")

        tk.Label(self.nav_frame, text="⚽ LIGA EXPERTŮ", font=("Segoe UI", 16, "bold"),
                 bg="#000000", fg="#4CAF50", padx=20).pack(side="left")

        tk.Button(self.nav_frame, text="Ukončit", command=root.quit,
                  bg="#CC3333", fg="white", font=("Segoe UI", 10, "bold"),
                  relief="flat", padx=15).pack(side="right", padx=20, pady=10)

        # --- CONTENT AREA ---
        # Hlavní kontejner, který drží vše uprostřed
        self.main_container = tk.Frame(root, bg="#1A1A1A")
        self.main_container.pack(fill="both", expand=True)

        self.show_login_view()

    def clear_content(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()
        self.image_cache = []

    def create_styled_button(self, parent, text, command, color="#4CAF50"):
        return tk.Button(parent, text=text, command=command, bg=color, fg="white",
                         font=("Segoe UI", 11, "bold"), relief="flat",
                         activebackground="#3e8e41", cursor="hand2", pady=5, padx=15)

    def show_login_view(self):
        self.clear_content()
        login_card = tk.Frame(self.main_container, bg="#2D2D2D", padx=40, pady=40, highlightbackground="#4CAF50",
                              highlightthickness=2)
        login_card.place(relx=0.5, rely=0.4, anchor="center")

        tk.Label(login_card, text="VÍTEJTE V LIZE", font=("Segoe UI", 20, "bold"), bg="#2D2D2D", fg="#FFFFFF").pack(
            pady=(0, 20))

        tk.Label(login_card, text="Uživatelské jméno", font=("Segoe UI", 10), bg="#2D2D2D", fg="#AAA").pack(anchor="w")
        self.username_entry = tk.Entry(login_card, font=("Segoe UI", 12), width=25, bg="#404040", fg="white",
                                       insertbackground="white", relief="flat")
        self.username_entry.pack(pady=(5, 15))

        tk.Label(login_card, text="Heslo", font=("Segoe UI", 10), bg="#2D2D2D", fg="#AAA").pack(anchor="w")
        self.password_entry = tk.Entry(login_card, font=("Segoe UI", 12), width=25, bg="#404040", fg="white", show="*",
                                       insertbackground="white", relief="flat")
        self.password_entry.pack(pady=(5, 25))

        self.create_styled_button(login_card, "PŘIHLÁSIT / REGISTROVAT", self.handle_login).pack(fill="x")

    def handle_login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showwarning("Chyba", "Vyplňte všechna pole!")
            return

        if password == login_check(username, password):
            self.loged_user = username
            self.user_selections = load_user_selection(username)

            nav_btn_frame = tk.Frame(self.nav_frame, bg="#000000")
            nav_btn_frame.pack(side="left", padx=20)

            self.create_styled_button(nav_btn_frame, "Žebříček", self.show_leaderboard_view, "#333").pack(side="left",
                                                                                                          padx=5)
            self.create_styled_button(nav_btn_frame, "Tabulka", self.show_table_view, "#333").pack(side="left", padx=5)
            self.create_styled_button(nav_btn_frame, "Rozpis", self.show_schedule_view, "#333").pack(side="left",
                                                                                                     padx=5)

            tk.Label(self.nav_frame, text=f"👤 {self.loged_user}", font=("Segoe UI", 12, "bold"), bg="#000000", fg="#4CAF50").pack(
                side="right", padx=10)
            self.show_leaderboard_view()
        else:
            messagebox.showerror("Chyba", "Špatné heslo nebo jméno.")

    def download_image(self, url, size=(30, 30)):
        if not url: return None
        try:
            if url.startswith('/'): url = "https://www.chanceliga.cz" + url
            response = requests.get(url, timeout=5)
            image = Image.open(io.BytesIO(response.content))
            image = image.resize(size, Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(image)
        except:
            return None

    def show_table_view(self):
        self.clear_content()
        # Vnitřní frame, který se vycentruje v main_containeru
        center_frame = tk.Frame(self.main_container, bg="#1A1A1A")
        center_frame.pack(expand=True)

        tk.Label(center_frame, text="AKTUÁLNÍ TABULKA CHANCE LIGY", font=("Segoe UI", 18, "bold"), bg="#1A1A1A",
                 fg="#FFFFFF").pack(pady=20)

        data = get_table_data()
        grid_frame = tk.Frame(center_frame, bg="#2D2D2D", padx=2, pady=2)
        grid_frame.pack()

        headers = [("#", 4), ("Logo", 6), ("Tým", 25), ("Z", 4), ("V", 4), ("R", 4), ("P", 4), ("Skóre", 10),
                   ("Body", 6)]
        for i, (text, w) in enumerate(headers):
            tk.Label(grid_frame, text=text, font=("Segoe UI", 10, "bold"), bg="#111", fg="#4CAF50", width=w,
                     pady=10).grid(row=0, column=i, sticky="nsew")

        for r, team in enumerate(data):
            bg = "#252525" if r % 2 == 0 else "#2D2D2D"
            rank_num = int(team['rank'])
            rank_color = "#4CAF50" if rank_num <= 6 else ("#F44336" if rank_num >= 11 else "#FFFFFF")

            img = self.download_image(team['logo_url'])
            if img: self.image_cache.append(img)

            vals = [team['rank'], img, team['name'], team['p'], team['w'], team['d'], team['l'], team['score'],
                    team['pts']]
            for c, val in enumerate(vals):
                if c == 1:
                    lbl = tk.Label(grid_frame, image=val if val else "", bg=bg)
                else:
                    color = rank_color if c == 0 else "#FFFFFF"
                    lbl = tk.Label(grid_frame, text=val, bg=bg, fg=color, font=("Segoe UI", 10), pady=8)
                lbl.grid(row=r + 1, column=c, sticky="nsew")

    def show_schedule_view(self):
        self.clear_content()

        # --- NAVIGACE KOL ---
        nav_header = tk.Frame(self.main_container, bg="#1A1A1A")
        nav_header.pack(fill="x", pady=20)

        nav_content = tk.Frame(nav_header, bg="#1A1A1A")
        nav_content.pack(anchor="center")

        self.create_styled_button(nav_content, "❮", lambda: self.change_round(-1), "#444").pack(side="left", padx=20)
        tk.Label(nav_content, text=f"{self.current_round}. KOLO", font=("Segoe UI", 22, "bold"), bg="#1A1A1A",
                 fg="#4CAF50").pack(side="left")
        self.create_styled_button(nav_content, "❯", lambda: self.change_round(1), "#444").pack(side="left", padx=20)

        # --- KONTEJNER PRO ZÁPASY ---
        # Zde je změna: fill="x" a expand=True zajistí, že kontejner vidí celou šířku okna
        self.schedule_container = tk.Frame(self.main_container, bg="#1A1A1A")
        self.schedule_container.pack(fill="x", expand=True, padx=20)

        data = get_schedule_data(self.current_round)
        saved_val = self.user_selections.get(str(self.current_round), "")
        self.selection_var = tk.StringVar(value=saved_val)

        if not data:
            tk.Label(self.schedule_container, text="Žádná data pro toto kolo.", bg="#1A1A1A", fg="white").pack()
            return

        for match in data:
            match_row = tk.Frame(self.schedule_container, bg="#2D2D2D", pady=8, highlightbackground="#3d3d3d",
                                 highlightthickness=1)
            match_row.pack(fill="x", pady=3, padx=50)  # Větší horizontální padding pro "profi" vzhled

            # KLÍČOVÉ NASTAVENÍ: uniform="teams" zajistí, že sloupec 0 a 2 budou mít navlas stejnou šířku
            match_row.columnconfigure(0, weight=1, uniform="teams")
            match_row.columnconfigure(1, minsize=110)  # Fixní šířka skóre
            match_row.columnconfigure(2, weight=1, uniform="teams")

            # --- LEVÁ STRANA: DOMÁCÍ ---
            h_frame = tk.Frame(match_row, bg="#2D2D2D")
            h_frame.grid(row=0, column=0, sticky="nsew")

            # Radiobutton (na levém okraji)
            if get_current_round() <= self.current_round:
                tk.Radiobutton(h_frame, variable=self.selection_var, value=match['home_name'],
                               text=" VYBRAT ", indicatoron=False,  # Toto skryje kolečko a udělá z toho tlačítko
                               bg="#444", fg="white", selectcolor="#4CAF50",
                               font=("Segoe UI", 9, "bold"), relief="flat",
                               padx=10, pady=5, cursor="hand2").pack(side="left", padx=15)

            # Logo domácích (vpravo)
            h_img = self.download_image(match['home_logo'], (40, 40))
            if h_img:
                self.image_cache.append(h_img)
                tk.Label(h_frame, image=h_img, bg="#2D2D2D").pack(side="right", padx=10)

            # Název domácích (tlačí se doprava k logu)
            tk.Label(h_frame, text=match['home_name'], font=("Segoe UI", 12, "bold"), bg="#2D2D2D", fg="#FFFFFF",
                     anchor="e").pack(side="right", fill="x", expand=True)

            # --- STŘED: SKÓRE ---
            info_box = tk.Frame(match_row, bg="#111", height=50)
            info_box.grid(row=0, column=1, sticky="nsew")

            tk.Label(info_box, text=match['info'], font=("Segoe UI", 14, "bold"),
                     bg="#111", fg="#FFD700").place(relx=0.5, rely=0.5, anchor="center")

            # --- PRAVÁ STRANA: HOSTÉ ---
            a_frame = tk.Frame(match_row, bg="#2D2D2D")
            a_frame.grid(row=0, column=2, sticky="nsew")

            # Logo hostů (vlevo)
            a_img = self.download_image(match['away_logo'], (40, 40))
            if a_img:
                self.image_cache.append(a_img)
                tk.Label(a_frame, image=a_img, bg="#2D2D2D").pack(side="left", padx=10)

            # Název hostů (tlačí se doleva k logu)
            tk.Label(a_frame, text=match['away_name'], font=("Segoe UI", 12, "bold"), bg="#2D2D2D", fg="#FFFFFF",
                     anchor="w").pack(side="left", fill="x", expand=True)

            # Radiobutton (na pravém okraji)
            if get_current_round() <= self.current_round:
                tk.Radiobutton(a_frame, variable=self.selection_var, value=match['away_name'],
                               text=" VYBRAT ", indicatoron=False,  # Toto skryje kolečko a udělá z toho tlačítko
                               bg="#444", fg="white", selectcolor="#4CAF50",
                               font=("Segoe UI", 9, "bold"), relief="flat",
                               padx=10, pady=5, cursor="hand2").pack(side="right", padx=15)

        # Tlačítko pod zápasy
        if get_current_round() <= self.current_round:
            self.create_styled_button(self.main_container, "ODESLAT TIP", self.handle_submission).pack(pady=20)

    def show_leaderboard_view(self):
        self.clear_content()
        center_frame = tk.Frame(self.main_container, bg="#1A1A1A")
        center_frame.pack(expand=True)

        tk.Label(center_frame, text="TIPOVACÍ ŽEBŘÍČEK", font=("Segoe UI", 22, "bold"), bg="#1A1A1A", fg="#FFD700").pack(
            pady=10)
        self.create_styled_button(center_frame, "Aktualizovat body", self.check_results, "#555").pack(pady=5)

        leaderboard_data = load_top_score()
        table_frame = tk.Frame(center_frame, bg="#2D2D2D", padx=10, pady=10)
        table_frame.pack(pady=20)

        tk.Label(table_frame, text="POŘADÍ", font=("Segoe UI", 12, "bold"), bg="#2D2D2D", fg="#4CAF50", width=10).grid(row=0,
                                                                                                           column=0,
                                                                                                           pady=10)
        tk.Label(table_frame, text="EXPERTI", font=("Segoe UI", 12, "bold"), bg="#2D2D2D", fg="#4CAF50", width=30).grid(row=0,
                                                                                                            column=1)
        tk.Label(table_frame, text="BODY", font=("Segoe UI", 12, "bold"), bg="#2D2D2D", fg="#4CAF50", width=10).grid(row=0,
                                                                                                         column=2)

        for i, (user, data) in enumerate(leaderboard_data):
            bg = "#333333" if i % 2 == 0 else "#2D2D2D"
            text_color = "#FFD700" if i == 0 else ("#C0C0C0" if i == 1 else ("#CD7F32" if i == 2 else "#FFFFFF"))
            prefix = "🏆 " if i == 0 else ""

            tk.Label(table_frame, text=f"{i + 1}.", bg=bg, fg=text_color, font=("Segoe UI", 12, "bold"), pady=10).grid(row=i + 1,
                                                                                                        column=0,
                                                                                                        sticky="nsew")
            tk.Label(table_frame, text=f"{prefix}{user}", bg=bg, fg=text_color, font=("Segoe UI", 12, "bold")).grid(row=i + 1,
                                                                                                     column=1,
                                                                                                     sticky="nsew")
            tk.Label(table_frame, text=data.get('score', 0), bg=bg, fg=text_color, font=("Segoe UI", 12, "bold")).grid(row=i + 1,
                                                                                                        column=2,
                                                                                                        sticky="nsew")

    def change_round(self, delta):
        new_round = self.current_round + delta
        if 1 <= new_round <= 30:
            self.current_round = new_round
            self.show_schedule_view()

    def handle_submission(self):
        selected_team = self.selection_var.get()
        if not selected_team:
            messagebox.showwarning("Upozornění", "Vyberte tým!")
            return
        self.user_selections[str(self.current_round)] = selected_team
        if save_user_selection(self.loged_user, self.current_round, selected_team):
            messagebox.showinfo("Hotovo", f"Tip na tým {selected_team} uložen!")

    def check_results(self):
        # ... (zbytek logiky zůstává stejný)
        for user in get_users():
            save_score(user, -get_users().get(f'{user}').get('score', 0))
        for r_num in range(1, self.current_round):
            data = get_schedule_data(r_num)
            for user in get_users():
                points = 0
                user_tip = load_user_selection(user).get(str(r_num))
                for match in data:
                    if not match['info'] or ':' not in match['info']: continue
                    try:
                        score_parts = match['info'].split(':')
                        s1, s2 = int(score_parts[0]), int(score_parts[1])
                        if match['home_name'] == user_tip:
                            if s1 > s2:
                                points += 3
                            elif s1 == s2:
                                points += 1
                        elif match['away_name'] == user_tip:
                            if s2 > s1:
                                points += 3
                            elif s1 == s2:
                                points += 1
                    except:
                        continue
                save_score(user, points)
        messagebox.showinfo("Hotovo", "Výsledky aktualizovány.")
        self.show_leaderboard_view()