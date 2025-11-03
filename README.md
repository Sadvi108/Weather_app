# Weather App

A simple GUI weather application built with Python using Tkinter and ttk. It fetches current weather data and a 3-day forecast from OpenWeatherMap API.

## Features

- Current weather display: temperature, humidity, feels like, description, and weather icon
- 3-day forecast with min/max temperatures and icons
- Toggle between Celsius (°C) and Fahrenheit (°F)
- Dark theme UI
- Error handling for invalid inputs or network issues

## Requirements

- Python 3.x
- requests library
- Pillow (PIL) library
- OpenWeatherMap API key (free from https://openweathermap.org/api)

## Installation

1. Clone the repository:
   ```
   git clone https://github.com/Sadvi108/Weather_app.git
   cd Weather_app
   ```

2. Install dependencies:
   ```
   pip install requests pillow
   ```

3. Get an API key from OpenWeatherMap and enter it in the app.

## Usage

Run the application:
```
python Weather_gui.py
```

Enter your OpenWeatherMap API key and a city name, then click "Search" to fetch weather data.

## Dependencies

- tkinter (built-in with Python)
- requests
- Pillow
- threading (built-in)
- datetime (built-in)

## API

Uses OpenWeatherMap's Current Weather and One Call API 2.5.

## License

This project is open source. Feel free to use and modify.
