import os
import glob
import subprocess
import sys
import time

# Pfad zum Desktop (funktioniert unter Linux & macOS)
DESKTOP_PATH = os.path.expanduser("~/Desktop")

def load_api_keys() -> list[str]:
    keys = []
    # Sucht alle .txt-Dateien auf dem Desktop
    txt_files = sorted(glob.glob(os.path.join(DESKTOP_PATH, "*.txt")))
    
    for file_path in txt_files:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                for line in f:
                    key = line.strip()
                    # Grobe Prüfung, ob die Zeile wie ein Google API-Key aussieht
                    if key.startswith("AIza") and len(key) > 30:
                        keys.append(key)
        except Exception as e:
            print(f"[Warnung] Konnte {file_path} nicht lesen: {e}", file=sys.stderr)
            
    # Duplikate entfernen, Reihenfolge beibehalten
    return list(dict.fromkeys(keys))

def run_gemini_with_rotation():
    keys = load_api_keys()
    if not keys:
        print(f"Keine gültigen API-Keys in {DESKTOP_PATH}/*.txt gefunden!")
        sys.exit(1)

    print(f"✅ {len(keys)} API-Key(s) vom Desktop geladen.")

    for index, key in enumerate(keys):
        print(f"\n🔄 Nutze Key #{index + 1} ({key[:8]}...)")
        print(f"👉 Export-Befehl für deine aktuelle Shell:\nexport GEMINI_API_KEY=\"{key}\"\n")

        # Umgebungsvariable für den Kindprozess setzen
        env = os.environ.copy()
        env["GEMINI_API_KEY"] = key

        # Startet die Gemini CLI und leitet Argumente weiter
        cmd = ["gemini"] + sys.argv[1:]
        
        process = subprocess.Popen(
            cmd,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )

        quota_error_detected = False

        try:
            # Live-Ausgabe der CLI mitlesen
            for line in process.stdout:
                sys.stdout.write(line)
                sys.stdout.flush()

                # Prüfen auf typische Gemini API / Quota Fehler
                lower_line = line.lower()
                if any(err in lower_line for err in ["api error", "quota exceeded", "429", "resource_exhausted"]):
                    quota_error_detected = True
                    print("\n⚠️  API-Error / Quota-Limit erkannt! Wechsle zum nächsten Key...")
                    process.terminate()
                    break

            process.wait()

        except KeyboardInterrupt:
            process.terminate()
            print("\n👋 Beendet durch Benutzer.")
            sys.exit(0)

        # Wenn kein Quota-Fehler auftrat, wurde die CLI normal beendet
        if not quota_error_detected:
            break

        time.sleep(1)
    else:
        print("\n❌ Alle API-Keys aus den Desktop-.txt-Dateien sind erschöpft.")

if __name__ == "__main__":
    run_gemini_with_rotation()
