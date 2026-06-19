import json
import os

CONFIG_FILE = "sources_config.json"

def load_config():
    if not os.path.exists(CONFIG_FILE):
        return {"sheets": [], "excel": []}
    try:
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    except:
        return {"sheets": [], "excel": []}

def save_config(config):
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=4)

def add_sheet(url, sheet_id, name=None):
    config = load_config()
    # Avoid duplicates
    if any(s["id"] == sheet_id for s in config["sheets"]):
        return config
    
    config["sheets"].append({
        "url": url,
        "id": sheet_id,
        "name": name or f"Sheet {sheet_id[:8]}..."
    })
    save_config(config)
    return config

def add_excel(path, name):
    path = path.replace("\\", "/")
    config = load_config()
    # Avoid duplicates by path
    if any(e["path"] == path for e in config["excel"]):
        return config
        
    config["excel"].append({
        "path": path,
        "name": name
    })
    save_config(config)
    return config

def remove_source(source_type, identifier):
    config = load_config()
    if source_type == "sheets":
        config["sheets"] = [s for s in config["sheets"] if s["id"] != identifier]
    elif source_type == "excel":
        config["excel"] = [e for e in config["excel"] if e["path"] != identifier]
        if os.path.exists(identifier) and "uploads" in identifier:
            try:
                os.remove(identifier)
            except:
                pass
    save_config(config)
    return config
