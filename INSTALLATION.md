# 📦 Installation Guide

Complete installation instructions for the E-commerce Analytics Dashboard.

---

## 🖥️ System Requirements

- **Python**: 3.12.3+
- **RAM**: 2 GB minimum
- **Disk**: 500 MB

---

## 🐧 Ubuntu 24.04

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python
sudo apt install python3.12 python3.12-venv python3-pip -y

# Clone repo
git clone https://github.com/ai-roman-novak/ecommerce-analytics-dashboard.git
cd ecommerce-analytics-dashboard

# Create venv
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run dashboard
streamlit run app.py
```

---

## 🪟 Windows

1. Download Python 3.12.3 from [python.org](https://www.python.org/)
2. Install (check "Add to PATH")
3. Open Command Prompt:

```cmd
git clone https://github.com/ai-roman-novak/ecommerce-analytics-dashboard.git
cd ecommerce-analytics-dashboard
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

---

## 🍎 macOS

```bash
# Install Homebrew (if needed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python
brew install python@3.12

# Setup project
git clone https://github.com/ai-roman-novak/ecommerce-analytics-dashboard.git
cd ecommerce-analytics-dashboard
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

---

## 🔍 Troubleshooting

**Port in use?**
```bash
streamlit run app.py --server.port 8502
```

**Module not found?**
```bash
pip install -r requirements.txt
```

**Wrong Python version?**
```bash
python3.12 -m venv venv
```

---
