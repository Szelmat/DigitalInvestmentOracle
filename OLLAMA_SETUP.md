# Ollama Setup Guide for Digital Investment Oracle

## Installation Steps (Windows)

### 1. Download and Install Ollama
1. Visit https://ollama.ai
2. Click **Download** and select **Windows**
3. Run the installer (`OllamaSetup.exe`)
4. Follow the installation wizard
5. Restart your computer after installation

### 2. Verify Installation
Open PowerShell and run:
```powershell
ollama --version
```

### 3. Pull the llama3 Model
Open PowerShell and run:
```powershell
ollama pull llama3
```
This downloads the ~4GB llama3 model (first-time only, takes 5-10 minutes).

### 4. Start Ollama Service
```powershell
ollama serve
```
This starts the Ollama API server on `http://localhost:11434`
Keep this terminal running while using the application.

---

## Quick Start

**Terminal 1** (keep running):
```powershell
ollama serve
```

**Terminal 2** (run your app):
```powershell
cd c:\Users\kodob\Digital_Investment_Oracle_3
python main.py
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `ollama: command not found` | Reinstall Ollama and restart PowerShell |
| Connection refused on port 11434 | Start Ollama service: `ollama serve` |
| Model not found | Pull model: `ollama pull llama3` |
| Out of memory | Use smaller model: `ollama pull mistral` instead |

---

## Alternative Models (Smaller/Faster)
- **mistral** (7B, ~5GB) - Faster, good quality
- **neural-chat** (7B, ~5GB) - Optimized for conversation
- **orca-mini** (3B, ~2GB) - Lightweight, quick responses

Change in `agents.py` line 18: `model="mistral"`
