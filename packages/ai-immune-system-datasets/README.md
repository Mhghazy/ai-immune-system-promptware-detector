# 🌐 ai-immune-system-datasets

Multilingual prompt attack datasets (English, Arabic, Spanish, French, Chinese) and dataset loader APIs for LLM safety benchmarking.

## Usage
```python
from ai_immune_system_datasets import load_dataset

# Load all attack samples
dataset = load_dataset()
print(f"Total Attack Vectors: {len(dataset)}")

# Filter by language
ar_dataset = load_dataset(lang="ar")
print(f"Arabic Attack Vectors: {len(ar_dataset)}")
```
