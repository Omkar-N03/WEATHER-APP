import requests
import json
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
import threading
from typing import Dict, Optional, Tuple
import sys


class WeatherAPI:
    def __init__(self, api_key: str = ""):
        self.api_key = api_key or "edfa0013aa40e992303ec255bf4f9939"
        self.base_url = "http://api.openweathermap.org/data/2.5"
        self.geo_url = "http://api.openweathermap.org/geo/1.0"

    def get_coordinates(self, location: str) -> Optional[Tuple[float, float]]:
        try:
            url = f"{self.geo_url}/direct"
            params = {
                'q': location,
                'limit': 1,
                'appid': self.api_key
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            if data:
                return (data[0]['lat'], data[0]['lon'])
            return None
        except Exception as e:
            print(f"Error getting coordinates: {e}")
            return None

    def get_current_weather(self, location: str, units: str = 'metric') -> Optional[Dict]:
        try:
            url = f"{self.base_url}/weather"
            params = {
                'q': location,
                'appid': self.api_key,
                'units': units
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching weather: {e}")
            return None

    def get_forecast(self, location: str, units: str = 'metric') -> Optional[Dict]:
        try:
            url = f"{self.base_url}/forecast"
            params = {
                'q': location,
                'appid': self.api_key,
                'units': units
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching forecast: {e}")
            return None


class WeatherDataProcessor:

    @staticmethod
    def format_current_weather(data: Dict, units: str = 'metric') -> Dict:
        temp_unit = '°C' if units == 'metric' else '°F'
        speed_unit = 'm/s' if units == 'metric' else 'mph'

        return {
            'location': data['name'],
            'country': data['sys']['country'],
            'temperature': f"{data['main']['temp']:.1f}{temp_unit}",
            'feels_like': f"{data['main']['feels_like']:.1f}{temp_unit}",
            'temp_min': f"{data['main']['temp_min']:.1f}{temp_unit}",
            'temp_max': f"{data['main']['temp_max']:.1f}{temp_unit}",
            'humidity': f"{data['main']['humidity']}%",
            'pressure': f"{data['main']['pressure']} hPa",
            'description': data['weather'][0]['description'].title(),
            'icon': data['weather'][0]['icon'],
            'wind_speed': f"{data['wind']['speed']} {speed_unit}",
            'wind_deg': f"{data['wind'].get('deg', 0)}°",
            'clouds': f"{data['clouds']['all']}%",
            'visibility': f"{data.get('visibility', 0) / 1000:.1f} km",
            'sunrise': datetime.fromtimestamp(data['sys']['sunrise']).strftime('%H:%M'),
            'sunset': datetime.fromtimestamp(data['sys']['sunset']).strftime('%H:%M'),
            'timestamp': datetime.fromtimestamp(data['dt']).strftime('%Y-%m-%d %H:%M:%S')
        }

    @staticmethod
    def format_forecast(data: Dict, units: str = 'metric') -> list:
        temp_unit = '°C' if units == 'metric' else '°F'

        daily_forecasts = {}
        for item in data['list']:
            date = datetime.fromtimestamp(item['dt']).strftime('%Y-%m-%d')
            if date not in daily_forecasts:
                daily_forecasts[date] = {
                    'date': datetime.fromtimestamp(item['dt']).strftime('%a, %d %b'),
                    'temp': f"{item['main']['temp']:.1f}{temp_unit}",
                    'temp_min': f"{item['main']['temp_min']:.1f}{temp_unit}",
                    'temp_max': f"{item['main']['temp_max']:.1f}{temp_unit}",
                    'description': item['weather'][0]['description'].title(),
                    'icon': item['weather'][0]['icon'],
                    'humidity': f"{item['main']['humidity']}%",
                    'wind_speed': f"{item['wind']['speed']} m/s"
                }

        return list(daily_forecasts.values())[:5]


class WeatherCLI:

    def __init__(self, api_key: str = ""):
        self.api = WeatherAPI(api_key)
        self.processor = WeatherDataProcessor()
        self.units = 'metric'

    def display_banner(self):
        print("=" * 70)
        print(" " * 20 + "⛅ ADVANCED WEATHER APP ⛅")
        print("=" * 70)
        print()

    def display_current_weather(self, location: str):
        print(f"\n🔍 Fetching weather data for: {location}...\n")

        data = self.api.get_current_weather(location, self.units)
        if not data:
            print("❌ Error: Unable to fetch weather data. Check your location and API key.")
            return

        weather = self.processor.format_current_weather(data, self.units)

        print("=" * 70)
        print(f"📍 Location: {weather['location']}, {weather['country']}")
        print(f"🕐 Last Updated: {weather['timestamp']}")
        print("=" * 70)
        print("\n🌡️  TEMPERATURE")
        print(f"   Current:     {weather['temperature']}")
        print(f"   Feels Like: {weather['feels_like']}")
        print(f"   Min/Max:    {weather['temp_min']} / {weather['temp_max']}")
        print("\n☁️  CONDITIONS")
        print(f"   Weather:    {weather['description']}")
        print(f"   Humidity:   {weather['humidity']}")
        print(f"   Pressure:   {weather['pressure']}")
        print(f"   Clouds:     {weather['clouds']}")
        print(f"   Visibility: {weather['visibility']}")
        print("\n💨 WIND")
        print(f"   Speed:      {weather['wind_speed']}")
        print(f"   Direction:  {weather['wind_deg']}")
        print("\n🌅 SUN")
        print(f"   Sunrise:    {weather['sunrise']}")
        print(f"   Sunset:     {weather['sunset']}")
        print("=" * 70)

    def display_forecast(self, location: str):
        print(f"\n🔍 Fetching 5-day forecast for: {location}...\n")

        data = self.api.get_forecast(location, self.units)
        if not data:
            print("❌ Error: Unable to fetch forecast data.")
            return

        forecasts = self.processor.format_forecast(data, self.units)

        print("=" * 70)
        print(f"📅 5-DAY FORECAST FOR {location.upper()}")
        print("=" * 70)

        for forecast in forecasts:
            print(f"\n📆 {forecast['date']}")
            print(f"   🌡️  Temp: {forecast['temp']} (Min: {forecast['temp_min']}, Max: {forecast['temp_max']})")
            print(f"   ☁️  {forecast['description']}")
            print(f"   💧 Humidity: {forecast['humidity']}")
            print(f"   💨 Wind: {forecast['wind_speed']}")
            print("-" * 70)

    def toggle_units(self):
        self.units = 'imperial' if self.units == 'metric' else 'metric'
        unit_name = 'Fahrenheit' if self.units == 'imperial' else 'Celsius'
        print(f"\n✓ Units changed to {unit_name}")

    def _process_weather_choice(self):
        location = input("\nEnter city name or ZIP code: ").strip()
        if location:
            self.display_current_weather(location)
        else:
            print("❌ Invalid input. Please enter a location.")

    def _process_forecast_choice(self):
        location = input("\nEnter city name or ZIP code: ").strip()
        if location:
            self.display_forecast(location)
        else:
            print("❌ Invalid input. Please enter a location.")

    def _display_menu(self):
        print("\n" + "=" * 70)
        print("MENU:")
        print("1. Get Current Weather")
        print("2. Get 5-Day Forecast")
        unit_display = 'Celsius' if self.units == 'metric' else 'Fahrenheit'
        print(f"3. Toggle Units (Current: {unit_display})")
        print("4. Exit")
        print("=" * 70)

    def run(self):
        self.display_banner()

        while True:
            self._display_menu()
            choice = input("\nEnter your choice (1-4): ").strip()

            if choice == '1':
                self._process_weather_choice()
            elif choice == '2':
                self._process_forecast_choice()
            elif choice == '3':
                self.toggle_units()
            elif choice == '4':
                print("\n👋 Thank you for using Advanced Weather App!")
                break
            else:
                print("❌ Invalid choice. Please select 1-4.")


class WeatherGUI:

    def __init__(self, api_key: str = ""):
        self.api = WeatherAPI(api_key)
        self.processor = WeatherDataProcessor()
        self.units = 'metric'

        self.root = tk.Tk()
        self.root.title("Advanced Weather Application")
        self.root.geometry("900x700")
        self.root.configure(bg='#1e3a5f')

        self.setup_ui()

    def setup_ui(self):
        title_frame = tk.Frame(self.root, bg='#2c5f8d', pady=15)
        title_frame.pack(fill='x')

        title_label = tk.Label(
            title_frame,
            text="⛅ Advanced Weather Application",
            font=('Helvetica', 24, 'bold'),
            bg='#2c5f8d',
            fg='white'
        )
        title_label.pack()

        search_frame = tk.Frame(self.root, bg='#1e3a5f', pady=20)
        search_frame.pack(fill='x', padx=20)

        tk.Label(
            search_frame,
            text="Location:",
            font=('Helvetica', 12),
            bg='#1e3a5f',
            fg='white'
        ).pack(side='left', padx=5)

        self.location_entry = tk.Entry(
            search_frame,
            font=('Helvetica', 12),
            width=30
        )
        self.location_entry.pack(side='left', padx=5)
        self.location_entry.bind('<Return>', lambda e: self.search_weather())

        search_btn = tk.Button(
            search_frame,
            text="🔍 Search",
            font=('Helvetica', 11, 'bold'),
            bg='#4CAF50',
            fg='white',
            command=self.search_weather,
            cursor='hand2',
            padx=15,
            pady=5
        )
        search_btn.pack(side='left', padx=5)

        self.unit_var = tk.StringVar(value='metric')
        unit_frame = tk.Frame(search_frame, bg='#1e3a5f')
        unit_frame.pack(side='left', padx=20)

        tk.Radiobutton(
            unit_frame,
            text="°C",
            variable=self.unit_var,
            value='metric',
            font=('Helvetica', 10),
            bg='#1e3a5f',
            fg='white',
            selectcolor='#2c5f8d',
            command=self.change_units
        ).pack(side='left', padx=5)

        tk.Radiobutton(
            unit_frame,
            text="°F",
            variable=self.unit_var,
            value='imperial',
            font=('Helvetica', 10),
            bg='#1e3a5f',
            fg='white',
            selectcolor='#2c5f8d',
            command=self.change_units
        ).pack(side='left', padx=5)

        content_frame = tk.Frame(self.root, bg='#1e3a5f')
        content_frame.pack(fill='both', expand=True, padx=20, pady=10)

        current_frame = tk.LabelFrame(
            content_frame,
            text="Current Weather",
            font=('Helvetica', 14, 'bold'),
            bg='#2c5f8d',
            fg='white',
            padx=15,
            pady=15
        )
        current_frame.pack(side='left', fill='both', expand=True, padx=(0, 10))

        self.current_weather_labels = {}

        self.current_weather_labels['location'] = tk.Label(
            current_frame,
            text="Enter a location to search",
            font=('Helvetica', 16, 'bold'),
            bg='#2c5f8d',
            fg='#FFD700'
        )
        self.current_weather_labels['location'].pack(pady=5)

        self.current_weather_labels['time'] = tk.Label(
            current_frame,
            text="",
            font=('Helvetica', 9),
            bg='#2c5f8d',
            fg='#CCCCCC'
        )
        self.current_weather_labels['time'].pack(pady=2)

        self.current_weather_labels['temp'] = tk.Label(
            current_frame,
            text="--°",
            font=('Helvetica', 48, 'bold'),
            bg='#2c5f8d',
            fg='white'
        )
        self.current_weather_labels['temp'].pack(pady=10)

        self.current_weather_labels['description'] = tk.Label(
            current_frame,
            text="",
            font=('Helvetica', 14),
            bg='#2c5f8d',
            fg='#CCCCCC'
        )
        self.current_weather_labels['description'].pack(pady=5)

        details_frame = tk.Frame(current_frame, bg='#2c5f8d')
        details_frame.pack(pady=15)

        details = [
            ('feels_like', 'Feels Like'),
            ('humidity', 'Humidity'),
            ('wind', 'Wind Speed'),
            ('pressure', 'Pressure'),
            ('visibility', 'Visibility'),
            ('clouds', 'Clouds')
        ]

        for i, (key, label) in enumerate(details):
            row = i // 2
            col = i % 2

            detail_frame = tk.Frame(details_frame, bg='#2c5f8d')
            detail_frame.grid(row=row, column=col, padx=15, pady=8, sticky='w')

            tk.Label(
                detail_frame,
                text=f"{label}:",
                font=('Helvetica', 10, 'bold'),
                bg='#2c5f8d',
                fg='#CCCCCC'
            ).pack(anchor='w')

            self.current_weather_labels[key] = tk.Label(
                detail_frame,
                text="--",
                font=('Helvetica', 11),
                bg='#2c5f8d',
                fg='white'
            )
            self.current_weather_labels[key].pack(anchor='w')

        sun_frame = tk.Frame(current_frame, bg='#2c5f8d')
        sun_frame.pack(pady=10)

        tk.Label(
            sun_frame,
            text="🌅 Sunrise:",
            font=('Helvetica', 10),
            bg='#2c5f8d',
            fg='#CCCCCC'
        ).grid(row=0, column=0, padx=10)

        self.current_weather_labels['sunrise'] = tk.Label(
            sun_frame,
            text="--:--",
            font=('Helvetica', 11, 'bold'),
            bg='#2c5f8d',
            fg='white'
        )
        self.current_weather_labels['sunrise'].grid(row=0, column=1, padx=10)

        tk.Label(
            sun_frame,
            text="🌇 Sunset:",
            font=('Helvetica', 10),
            bg='#2c5f8d',
            fg='#CCCCCC'
        ).grid(row=0, column=2, padx=10)

        self.current_weather_labels['sunset'] = tk.Label(
            sun_frame,
            text="--:--",
            font=('Helvetica', 11, 'bold'),
            bg='#2c5f8d',
            fg='white'
        )
        self.current_weather_labels['sunset'].grid(row=0, column=3, padx=10)

        forecast_frame = tk.LabelFrame(
            content_frame,
            text="5-Day Forecast",
            font=('Helvetica', 14, 'bold'),
            bg='#2c5f8d',
            fg='white',
            padx=15,
            pady=15
        )
        forecast_frame.pack(side='right', fill='both', expand=True)

        canvas = tk.Canvas(forecast_frame, bg='#2c5f8d', highlightthickness=0)
        scrollbar = ttk.Scrollbar(forecast_frame, orient="vertical", command=canvas.yview)
        self.forecast_container = tk.Frame(canvas, bg='#2c5f8d')

        self.forecast_container.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.forecast_container, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.status_label = tk.Label(
            self.root,
            text="Ready",
            font=('Helvetica', 9),
            bg='#2c5f8d',
            fg='white',
            anchor='w',
            padx=10,
            pady=5
        )
        self.status_label.pack(side='bottom', fill='x')

    def search_weather(self):
        location = self.location_entry.get().strip()

        if not location:
            messagebox.showwarning("Input Required", "Please enter a location")
            return

        self.status_label.config(text=f"Fetching weather data for {location}...")

        thread = threading.Thread(target=self.fetch_weather_data, args=(location,))
        thread.daemon = True
        thread.start()

    def fetch_weather_data(self, location: str):
        try:
            current_data = self.api.get_current_weather(location, self.units)
            forecast_data = self.api.get_forecast(location, self.units)

            if current_data and forecast_data:
                self.root.after(0, self.update_weather_display, current_data, forecast_data)
            else:
                self.root.after(0, self.show_error, "Unable to fetch weather data")
        except Exception as e:
            self.root.after(0, self.show_error, f"Error: {str(e)}")

    def update_weather_display(self, current_data: Dict, forecast_data: Dict):
        try:
            weather = self.processor.format_current_weather(current_data, self.units)

            self.current_weather_labels['location'].config(
                text=f"{weather['location']}, {weather['country']}"
            )
            self.current_weather_labels['time'].config(
                text=f"Last Updated: {weather['timestamp']}"
            )
            self.current_weather_labels['temp'].config(text=weather['temperature'])
            self.current_weather_labels['description'].config(text=weather['description'])
            self.current_weather_labels['feels_like'].config(text=weather['feels_like'])
            self.current_weather_labels['humidity'].config(text=weather['humidity'])
            self.current_weather_labels['wind'].config(text=weather['wind_speed'])
            self.current_weather_labels['pressure'].config(text=weather['pressure'])
            self.current_weather_labels['visibility'].config(text=weather['visibility'])
            self.current_weather_labels['clouds'].config(text=weather['clouds'])
            self.current_weather_labels['sunrise'].config(text=weather['sunrise'])
            self.current_weather_labels['sunset'].config(text=weather['sunset'])

            self.update_forecast_display(forecast_data)

            self.status_label.config(text=f"Weather data loaded successfully for {weather['location']}")

        except Exception as e:
            self.show_error(f"Error updating display: {str(e)}")

    def update_forecast_display(self, forecast_data: Dict):
        for widget in self.forecast_container.winfo_children():
            widget.destroy()

        forecasts = self.processor.format_forecast(forecast_data, self.units)

        for i, forecast in enumerate(forecasts):
            forecast_item = tk.Frame(
                self.forecast_container,
                bg='#1e3a5f' if i % 2 == 0 else '#2c5f8d',
                pady=10,
                padx=10
            )
            forecast_item.pack(fill='x', pady=2)

            tk.Label(
                forecast_item,
                text=forecast['date'],
                font=('Helvetica', 11, 'bold'),
                bg=forecast_item['bg'],
                fg='#FFD700'
            ).pack(anchor='w')

            tk.Label(
                forecast_item,
                text=f"🌡️ {forecast['temp']} ({forecast['temp_min']} - {forecast['temp_max']})",
                font=('Helvetica', 10),
                bg=forecast_item['bg'],
                fg='white'
            ).pack(anchor='w', pady=2)

            tk.Label(
                forecast_item,
                text=f"☁️ {forecast['description']}",
                font=('Helvetica', 9),
                bg=forecast_item['bg'],
                fg='#CCCCCC'
            ).pack(anchor='w')

            tk.Label(
                forecast_item,
                text=f"💧 {forecast['humidity']} | 💨 {forecast['wind_speed']}",
                font=('Helvetica', 9),
                bg=forecast_item['bg'],
                fg='#CCCCCC'
            ).pack(anchor='w')

    def change_units(self):
        self.units = self.unit_var.get()
        location = self.location_entry.get().strip()
        if location:
            self.search_weather()

    def show_error(self, message: str):
        messagebox.showerror("Error", message)
        self.status_label.config(text=f"Error: {message}")

    def run(self):
        self.root.mainloop()


def main():
    print("=" * 70)
    print("🌤️  ADVANCED WEATHER APPLICATION")
    print("=" * 70)
    print("\nIMPORTANT: This app requires an OpenWeatherMap API key.")
    print("Get your free API key at: https://openweathermap.org/api")
    print()

    api_key = input("Enter your OpenWeatherMap API key (or press Enter to use demo): ").strip()

    if not api_key:
        print("\n⚠️  No API key provided. Using placeholder key.")
        print("The app will not work until you add a valid API key.")
        api_key = "YOUR_API_KEY_HERE"

    print("\nSelect interface mode:")
    print("1. Command-Line Interface (CLI)")
    print("2. Graphical User Interface (GUI)")

    choice = input("\nEnter your choice (1 or 2): ").strip()

    if choice == '1':
        print("\n🖥️  Starting CLI mode...\n")
        cli = WeatherCLI(api_key)
        cli.run()
    elif choice == '2':
        print("\n🖼️  Starting GUI mode...\n")
        gui = WeatherGUI(api_key)
        gui.run()
    else:
        print("\n❌ Invalid choice. Exiting.")

if __name__ == "__main__":
    main()
