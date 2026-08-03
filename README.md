# 🏦 ADCB Card AI Platform

An enterprise-grade AI Recommendation & Advisory System designed for **Abu Dhabi Commercial Bank (ADCB)** credit and debit cards. 

Powered by **Google Gemini** and the **Model Context Protocol (MCP)** framework, this platform allows users to explore, compare, check eligibility, calculate cashback/rewards savings, and apply for ADCB cards through an interactive web chat interface.

---

## 🌟 Key Features

* **AI Recommendation Agent**: Guided flow to recommend cards based on user categories (**Travel**, **Cashback**, **Lifestyle**, or **Daily Spends**).
* **MCP FastMCP Tools (8 Core Banking Tools)**:
  * `list_card_categories`: List active categories matching official ADCB filters.
  * `get_cards_by_type`: Filter by Credit vs. Debit cards.
  * `search_cards`: Filter cards by category & type.
  * `get_card_details`: Get full benefits, fees, and minimum salary details.
  * `check_eligibility`: Validate applicant age ($\ge 21$) and minimum monthly salary.
  * `compare_cards`: Generate side-by-side Markdown comparison matrices.
  * `calculate_savings`: Calculate monthly & annual cashback (365 Cashback rates) or TouchPoints/LuLu rewards.
  * `submit_application`: Capture digital card applications and generate a reference confirmation ID (`ADCB-APP-XXXXXX`).
* **Interactive UI**: ADCB corporate brand-themed interface with asymmetrical speech bubbles and dynamic inline card rendering.
* **Safety & Guardrails**: System instructions filtering out prompt injections, off-topic requests, and competitor comparisons.
* **Self-Healing Agent**: Built-in exponential backoff retries handling API rate-limit delays.
* **Evaluation Suite**: Parallel evaluation runner (`evaluator.py`) using Gemini as a judge to benchmark accuracy and safety against dataset test cases.

---

## 📁 Repository Structure

```
adcb-card-ai-platform/
├── mcp-server/
│   ├── app/
│   │   ├── server.py       # FastMCP Server entrypoint & tool registry
│   │   ├── tools.py        # 8 MCP banking tool implementations
│   │   ├── card_loader.py  # Web scraper & local fallback loader
│   │   ├── models.py       # Pydantic schemas (Card model)
│   │   └── search.py       # Data normalizer & category search logic
│   ├── data/
│   │   └── cards.json      # Structured fallback ADCB card catalog
│   └── requirements.txt
│
└── card-agent/
    ├── app/
    │   ├── agent.py        # Conversational agent & retry runner
    │   ├── mcp_client.py   # MCP stdio client connector
    │   ├── prompts.py      # System prompts & guardrail rules
    │   ├── web_server.py   # FastAPI web server & static host
    │   └── static/
    │       ├── index.html  # Modern Chatbot UI with cache-busting
    │       └── images/     # Distinct credit & debit card images
    ├── eval/
    │   ├── datasets.json   # Safety & recommendation test cases
    │   └── evaluator.py    # Parallel evaluation suite runner
    ├── .env.example
    └── requirements.txt
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites
* Python 3.10+
* Google Gemini API Key

### 2. Environment Setup
Clone the repository and set up environment variables:

```bash
# Set up GEMINI_API_KEY in card-agent/.env
cp card-agent/.env.example card-agent/.env
```

Edit `card-agent/.env`:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### 3. Install Dependencies
```bash
pip install -r card-agent/requirements.txt
pip install -r mcp-server/requirements.txt
```

### 4. Run the Web Application
```bash
python card-agent/app/web_server.py
```

Open your browser and navigate to:
👉 **`http://127.0.0.1:8000`**

---

## 🧪 Running Safety & Accuracy Evaluations

To run the automated evaluation suite against the dataset test cases:

```bash
python card-agent/eval/evaluator.py
```

---

## 📜 License
This project is for demonstration and educational purposes.
