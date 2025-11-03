import tkinter as tk
from tkinter import messagebox, ttk
import requests
from io import BytesIO
from PIL import Image, ImageTk
import threading
from datetime import datetime

# --------- Configuration ---------
OWM_CURRENT_URL = "https://api.openweathermap.org/data/2.5/weather"
OWM_ONECALL_URL = "https://api.openweathermap.org/data/2.5/onecall"
DEFAULT_UNITS = "metric"  # or "imperial"
FORECAST_DAYS = 5

# Theme colors
BG = "#0f1724"
CARD = "#0b1220"
ACCENT = "#2dd4bf"
TEXT = "#e6eef6"
MUTED = "#9aa7b7"

class WeatherApp(ttk.Frame):
    def __init__(self, root):
        super().__init__(root)
        self.root = root
        self.root.title("Weather App")
        self.root.geometry("720x420")
        self.root.configure(bg=BG)
        self.api_key = tk.StringVar()
        self.city_var = tk.StringVar()
        self.units = DEFAULT_UNITS
        self.setup_style()
        self.create_widgets()
        
    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background=BG)
        style.configure("Card.TFrame", background=CARD, relief="flat")
        style.configure("Accent.TLabel", background=CARD, foreground=ACCENT, font=('Arial', 10, 'bold'))
        style.configure("Title.TLabel", background=BG, foreground=TEXT, font=('Arial', 16, 'bold'))
        style.configure("Muted.TLabel", background=CARD, foreground=MUTED, font=('Arial', 10))
        style.configure("Value.TLabel", background=CARD, foreground=TEXT, font=('Arial', 20, 'bold'))
        style.configure("TButton", font=('Arial', 10, 'bold'))
        style.map("TButton", background=[('active', ACCENT)])
        
    def create_widgets(self):
        header = ttk.Frame(self, style="TFrame")
        header.pack(fill='x', padx=16, pady=(12, 4))

        title = ttk.Label(header, text="Weather", style="Title.TLabel")
        title.pack(side='left')

        api_frame = ttk.Frame(header, style="TFrame")
        api_frame.pack(side='right')

        ttk.Label(api_frame, text="API Key:", background=BG, foreground=MUTED, font=('Arial', 9)).pack(side='left', padx=(0,6))
        api_entry = ttk.Entry(api_frame, textvariable=self.api_key, width=32)
        api_entry.pack(side='left')
        # helpful small hint
        api_entry.insert(0, "")  # leave blank for user to fill

        # Search row
        search_card = ttk.Frame(self, style="Card.TFrame")
        search_card.pack(fill='x', padx=16, pady=(8, 12))
        search_card.configure(padding=12)

        left = ttk.Frame(search_card, style="Card.TFrame")
        left.pack(side='left', fill='y')

        ttk.Label(left, text="City", style="Muted.TLabel").pack(anchor='w')
        city_entry = ttk.Entry(left, textvariable=self.city_var, font=('Arial', 12), width=28)
        city_entry.pack(anchor='w', pady=(4,8))

        btn_frame = ttk.Frame(left, style="Card.TFrame")
        btn_frame.pack(anchor='w')
        search_btn = ttk.Button(btn_frame, text="Search", command=self.on_search)
        search_btn.pack(side='left')
        unit_btn = ttk.Button(btn_frame, text="Toggle °C/°F", command=self.toggle_units)
        unit_btn.pack(side='left', padx=(8,0))

        # Right area: results card
        self.result_card = ttk.Frame(search_card, style="Card.TFrame")
        self.result_card.pack(side='left', padx=(20,0), fill='both', expand=True)

        # Inside result card: header part (icon + main info)
        top_row = ttk.Frame(self.result_card, style="Card.TFrame")
        top_row.pack(fill='x')
        self.icon_label = tk.Label(top_row, bg=CARD)
        self.icon_label.pack(side='left', padx=(0,12))

        info_col = ttk.Frame(top_row, style="Card.TFrame")
        info_col.pack(side='left', anchor='n')

        self.city_label = ttk.Label(info_col, text="—", style="Accent.TLabel")
        self.city_label.pack(anchor='w')
        self.temp_label = ttk.Label(info_col, text="—", style="Value.TLabel")
        self.temp_label.pack(anchor='w')
        self.desc_label = ttk.Label(info_col, text="—", style="Muted.TLabel")
        self.desc_label.pack(anchor='w')

        # lower row: more details
        lower = ttk.Frame(self.result_card, style="Card.TFrame")
        lower.pack(fill='x', pady=(12, 6))

        self.humidity_label = ttk.Label(lower, text="Humidity: —", style="Muted.TLabel")
        self.humidity_label.pack(anchor='w')
        self.feels_label = ttk.Label(lower, text="Feels like: —", style="Muted.TLabel")
        self.feels_label.pack(anchor='w')
        self.updated_label = ttk.Label(lower, text="Last update: —", style="Muted.TLabel")
        self.updated_label.pack(anchor='w')

        # Forecast area (3-day)
        forecast_frame = ttk.Frame(self, style="TFrame")
        forecast_frame.pack(fill='x', padx=16, pady=(6, 12))

        ttk.Label(forecast_frame, text="3-Day Forecast", background=BG, foreground=MUTED, font=('Arial', 11, 'bold')).pack(anchor='w', padx=(6,0))

        self.forecast_cards = ttk.Frame(forecast_frame, style="TFrame")
        self.forecast_cards.pack(fill='x', pady=(8,0))

        # create placeholders for forecast day cards
        self.forecast_widgets = []
        for i in range(FORECAST_DAYS):
            card = ttk.Frame(self.forecast_cards, style="Card.TFrame")
            card.configure(padding=8)
            card.pack(side='left', padx=(0 if i==0 else 10, 0), expand=True, fill='y')

            date_lbl = ttk.Label(card, text="—", style="Muted.TLabel")
            date_lbl.pack()
            icon_lbl = tk.Label(card, bg=CARD)
            icon_lbl.pack(pady=(6,6))
            temp_lbl = ttk.Label(card, text="—", style="Muted.TLabel")
            temp_lbl.pack()
            self.forecast_widgets.append((date_lbl, icon_lbl, temp_lbl))

        # status bar
        self.status = ttk.Label(self, text="Enter an API key and a city, then press Search", background=BG, foreground=MUTED, font=('Arial', 9))
        self.status.pack(fill='x', padx=16, pady=(0,8))

        # pack frame
        self.pack(expand=True, fill='both')
        
    def set_status(self, text):
        self.status.configure(text=text)
        
    def toggle_units(self):
        self.units = "imperial" if self.units == "metric" else "metric"
        unit_name = "°F" if self.units == "imperial" else "°C"
        self.set_status(f"Switched units to {unit_name}. Press Search to refresh.")
        
    def on_search(self):
        api_key = self.api_key.get().strip()
        city = self.city_var.get().strip()
        if not api_key:
            messagebox.showwarning("API key required", "Please enter your OpenWeatherMap API key.")
            return
        if not city:
            messagebox.showwarning("City required", "Please enter a city name.")
            return

        # disable UI while searching (simple)
        self.set_status("Searching...")
        threading.Thread(target=self.fetch_weather, args=(city, api_key, self.units), daemon=True).start()

    def fetch_weather(self, city, api_key, units):
        try:
            # 1) Current weather (to get coords)
            params = {"q": city, "appid": api_key, "units": units}
            resp = requests.get(OWM_CURRENT_URL, params=params, timeout=12)
            resp.raise_for_status()
            data = resp.json()

            # parse current
            city_name = f"{data.get('name','')}, {data['sys'].get('country','')}"
            temp = data['main']['temp']
            humidity = data['main']['humidity']
            feels_like = data['main'].get('feels_like')
            description = data['weather'][0].get('description','').capitalize()
            icon_code = data['weather'][0].get('icon')
            lat = data['coord']['lat']
            lon = data['coord']['lon']

            # 2) OneCall for daily forecast
            onecall_params = {
                "lat": lat, "lon": lon, "exclude": "minutely,hourly,alerts",
                "appid": api_key, "units": units
            }
            oc = requests.get(OWM_ONECALL_URL, params=onecall_params, timeout=12)
            oc.raise_for_status()
            ocj = oc.json()

            daily = ocj.get("daily", [])

            # Prepare forecast items (next days, skipping 0 which is today)
            forecast_items = []
            for i in range(1, FORECAST_DAYS+1):
                if i < len(daily):
                    d = daily[i]
                    dt = datetime.utcfromtimestamp(d['dt']).strftime("%a %d %b")
                    icon = d['weather'][0].get('icon')
                    temp_min = d['temp']['min']
                    temp_max = d['temp']['max']
                    forecast_items.append({"date": dt, "icon": icon, "min": temp_min, "max": temp_max})
                else:
                    forecast_items.append({"date": "—", "icon": None, "min": "—", "max": "—"})

            # Fetch icon images
            icon_img = self.fetch_icon_image(icon_code) if icon_code else None
            forecast_imgs = [self.fetch_icon_image(it["icon"]) if it["icon"] else None for it in forecast_items]

            # Update UI on main thread
            self.root.after(0, lambda: self.update_ui(city_name, temp, humidity, feels_like, description, icon_img, forecast_items, forecast_imgs))
            self.root.after(0, lambda: self.set_status("Updated successfully."))
        except requests.HTTPError as e:
            msg = f"HTTP error: {e}"
            self.root.after(0, lambda: self.set_status(msg))
            self.root.after(0, lambda: messagebox.showerror("Error", f"HTTP error: {e}"))
        except requests.RequestException as e:
            msg = f"Network error: {e}"
            self.root.after(0, lambda: self.set_status(msg))
            self.root.after(0, lambda: messagebox.showerror("Network error", f"{e}"))
        except KeyError as e:
            msg = "Unexpected response structure."
            self.root.after(0, lambda: self.set_status(msg))
            self.root.after(0, lambda: messagebox.showerror("Error", msg + f"\nMissing: {e}"))
        except Exception as e:
            self.root.after(0, lambda: self.set_status(f"Error: {e}"))
            self.root.after(0, lambda: messagebox.showerror("Error", str(e)))

    def fetch_icon_image(self, icon_code, size=(80,80)):
        """Fetch icon image from OpenWeatherMap and return a PIL ImageTk.PhotoImage (or None on fail)."""
        try:
            url = f"http://openweathermap.org/img/wn/{icon_code}@2x.png"
            r = requests.get(url, timeout=8)
            r.raise_for_status()
            img = Image.open(BytesIO(r.content)).convert("RGBA")
            img = img.resize(size, Image.LANCZOS)
            return ImageTk.PhotoImage(img)
        except Exception:
            return None

    def update_ui(self, city_name, temp, humidity, feels_like, description, icon_img, forecast_items, forecast_imgs):
        # update main labels
        unit_symbol = "°F" if self.units == "imperial" else "°C"
        self.city_label.configure(text=city_name)
        self.temp_label.configure(text=f"{temp:.1f}{unit_symbol}")
        self.desc_label.configure(text=description)
        self.humidity_label.configure(text=f"Humidity: {humidity}%")
        self.feels_label.configure(text=f"Feels like: {feels_like:.1f}{unit_symbol}" if feels_like is not None else "Feels like: —")
        self.updated_label.configure(text=f"Last update: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        # icon
        if icon_img:
            self.icon_label.configure(image=icon_img)
            self.icon_label.image = icon_img
        else:
            # clear
            self.icon_label.configure(image='', text='')

        # forecast widgets
        for idx, (date_lbl, icon_lbl, temp_lbl) in enumerate(self.forecast_widgets):
            item = forecast_items[idx] if idx < len(forecast_items) else None
            if item:
                date_lbl.configure(text=item["date"])
                tmin = item["min"]; tmax = item["max"]
                if isinstance(tmin, (int,float)) and isinstance(tmax, (int,float)):
                    temp_lbl.configure(text=f"{tmax:.0f}/{tmin:.0f}{unit_symbol}")
                else:
                    temp_lbl.configure(text="—")
                img = forecast_imgs[idx]
                if img:
                    icon_lbl.configure(image=img)
                    icon_lbl.image = img
                else:
                    icon_lbl.configure(image='', text='')
            else:
                date_lbl.configure(text="—")
                icon_lbl.configure(image='', text='')
                temp_lbl.configure(text="—")


def main():
    root = tk.Tk()
    # improve default font size a bit
    try:
        root.option_add("*Font", "Arial 10")
    except Exception:
        pass
    app = WeatherApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
