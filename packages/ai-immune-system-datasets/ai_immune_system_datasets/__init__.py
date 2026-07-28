import json
from pathlib import Path
from typing import List, Dict, Any, Optional

DATA_PATH = Path(__file__).parent / "data" / "multilingual_attacks.json"

def load_dataset(category: Optional[str] = None, lang: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Load prompt attack dataset samples.
    """
    if not DATA_PATH.exists():
        return []
    
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    if category:
        data = [item for item in data if item.get("category").lower() == category.lower()]
    if lang:
        data = [item for item in data if item.get("lang").lower() == lang.lower()]
        
    return data

__all__ = ["load_dataset"]
