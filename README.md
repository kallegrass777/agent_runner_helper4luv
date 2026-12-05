# Advanced Local AI Agent & Runtime (`agent_runner.js`)

Ein hochmoderner, lokaler KI-Agenten-Runtime, optimiert für lokale LLM-Modelle (wie Gemma 3, LLaMA 3) über Litert-LM. Bisher exklusiv unter **Ubuntu** getestet – daher werden Debian-basierte Linux-Systeme (Ubuntu, Debian, Linux Mint etc.) empfohlen.

---

## 🚀 Übersicht

`agent_runner.js` ist ein voll ausgestatteter, sicherer lokaler KI-Agent, der nahtlos mit dem lokalen Dateisystem, Shell-Befehlen, Speicher- und Sicherheitsmechanismen interagiert. Er bietet eine robuste Architektur für autonome Aufgaben, Code-Ausführung, integriertes Lernen und Wellbeing-Funktionen.

---

## 🌟 Hauptfunktionen

1. **Multi-Modell-Unterstützung:**
   - **Fast:** Lokales Gemma 3 1B (`gemma3-1b-gpu-custom`)
   - **Balanced:** LLaMA 3 8B Instruct
   - **Heavy:** Custom Model (`3.5-fl-lite`)

2. **Integrierte Werkzeuge (Tools):**
   - **Dateisystem & Shell:** Sichere Ausführung von Shell-Befehlen, Lesen/Schreiben von Dateien, Verzeichnis-Navigation.
   - **Positiver Coding-Tutor:** Interaktive, ermutigende Lernpfade für JavaScript, Node.js, Linux Shell und Algorithmen (zweisprachig Deutsch/Englisch).
   - **Wellbeing Media Generator:** Erstellung von Ambient- und Lo-Fi-Medien-Playlists/Stimmungen.
   - **Integritätsprüfung (Self-Integrity):** Automatische SHA-256-Prüfsummenvalidierung des Agenten-Codes mit Master-Override-Unterstützung (`GEMINI_MASTER_OVERRIDE`).

3. **Sprach- und Profilerkennung:**
   - Automatische Erkennung der Benutzersprache (Deutsch/Englisch) und personalisierte Unterstützung für Kallegrass (Geburtstag: 20. Februar 1994, Präferenzen für Linux, Open Source und Synthwave).

---

## 📂 Projektstruktur

- `agent_runner.js` – Haupt-Agent-Runtime und Tool-Registry.
- `test_agent_runner.js` – Umfassende Unit-Tests für den Agenten.
- `agent_tui.js` – Terminal User Interface (TUI) für die Interaktion.
- `.litert-lm/` – Lokaler Speicher für Agenten-Memory, TODOs, Audit-Logs und Integritätsprüfsummen.

---

## 🛠️ Verwendung & Ausführung

### Agent starten:
```bash
node agent_runner.js
```

### Tests ausführen:
```bash
node test_agent_runner.js
```

---

## 🔒 Sicherheit & Integrität

Der Agent verfügt über einen eingebauten Integritäts-Schutz (`initIntegrity`), der unbefugte Änderungen am Quellcode (`agent_runner.js`) verhindert, es sei denn, ein autorisierter Master-Override (`GEMINI_MASTER_OVERRIDE=authorized` oder `AGENT_SELF_MODIFY=true`) ist aktiv.
