import json
import os
import datetime

def parse_device_info(file_path):
    data = {
        "source": "local_device_info_dev_data.txt",
        "target": "buddy_enrollment_system",
        "developer": "hlrs-intelligence",
        "timestamp": datetime.datetime.now().isoformat(),
        "enrollment_status": "active",
        "system_info": {}
    }
    
    if not os.path.exists(file_path):
        return data

    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    lines = content.splitlines()
    current_section = "general"
    
    for line in lines:
        line_str = line.strip()
        if not line_str:
            continue
        
        # Detect DMI section headers (e.g. "BIOS Information", "System Information", etc.)
        if "Information" in line_str or "Handle" in line_str or "Device" in line_str:
            if ":" not in line_str and not line_str.startswith("#"):
                current_section = line_str.lower().replace(" ", "_")
                if current_section not in data["system_info"]:
                    data["system_info"][current_section] = {}
                continue
        
        if ":" in line_str:
            parts = line_str.split(":", 1)
            key = parts[0].strip()
            val = parts[1].strip()
            
            if current_section not in data["system_info"]:
                data["system_info"][current_section] = {}
            data["system_info"][current_section][key] = val
        else:
            if not line_str.startswith("#") and "get" not in line_str.lower() and "sudo" not in line_str.lower():
                current_section = line_str.lower().replace(" ", "_")
                if current_section not in data["system_info"]:
                    data["system_info"][current_section] = {}

    return data

if __name__ == "__main__":
    file_path = "/home/kallegrass/Schreibtisch/local_device_info_dev_data.txt"
    payload = parse_device_info(file_path)
    output_path = "/home/kallegrass/Schreibtisch/buddy_device_sync_payload.json"
    
    with open(output_path, 'w', encoding='utf-8') as out_f:
        json.dump(payload, out_f, indent=2)
    
    print(f"Successfully generated enhanced sync payload at: {output_path}")
    print(json.dumps(payload, indent=2))
