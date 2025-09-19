import yaml
import os

def get_project_root():
    return os.path.dirname(os.path.dirname(__file__))

def load_yaml(relative_path):
    full_path = os.path.join(get_project_root(), "config", relative_path)
    with open(full_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def load_settings():
    return load_yaml("settings.yaml")

def load_prompts():
    return load_yaml("prompts.yaml")
