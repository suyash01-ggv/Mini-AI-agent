# Gemini AI Agent – Tool Calling System

An intelligent AI agent powered by Google's Gemini LLM that understands user requests, determines whether a task can be performed using available tools, extracts parameters, and executes the appropriate API.

## Features

- Gemini-powered intent classification.
- Automatic tool selection.
- Dynamic parameter extraction.
- Real-time weather information.
- Currency conversion.
- API-based tool execution.
- Natural-language responses.

## Available Tools

### 1. Weather API
Fetches current weather information for a specified city using OpenWeatherMap.

### 2. Currency Converter
Converts currencies using ExchangeRate-API.

## Tech Stack

- Python
- Google Gemini API
- OpenWeatherMap API
- ExchangeRate-API
- Requests
- Python-dotenv

## Installation

```bash
git clone YOUR_REPOSITORY_URL
cd mini-agent-project
pip install -r requirements.txt
```

Create a `.env` file:

```env
GEMINI_API_KEY=your_key
WEATHER_API_KEY=your_key
CURRENCY_API_KEY=your_key
```

Run the agent:

```bash
python main.py
```

## Example Queries

- What is the weather in Delhi?
- Convert 500 USD to INR.
- What is the weather in Mumbai?

## Architecture

User Input → Gemini LLM → Intent Classification → Tool Selection → API Execution → Gemini Response

## Future Improvements

- Conversation memory
- Streamlit dashboard
- Dynamic tool registration
- Multiple tool execution
- Additional API integrations

## Author

Suyash Gupta