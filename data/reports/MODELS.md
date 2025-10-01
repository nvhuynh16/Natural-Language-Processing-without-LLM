# Model Selection Guide

This document explains the multi-model support in the NLP Document Processing System.

## Overview

The system now supports **multiple state-of-the-art transformer models** from Hugging Face for both semantic search and text summarization. You can easily switch between models based on your needs for speed, accuracy, or specialized capabilities.

## Architecture

### Model Registry (`src/model_config.py`)
Central registry for all available models with metadata:
- Model name and ID
- Description and use case
- Model size
- Task type

### Information Retriever (`src/information_retriever.py`)
Supports 6 embedding models for semantic search:
```python
retriever = InformationRetriever(embedding_model='model_key')
```

### Summarizer (`src/summarizer.py`)
Supports 9 summarization models:
```python
summarizer = Summarizer(summarization_model='model_key')
```

## Available Models

### Embedding Models (Semantic Search)

| Model Key | Name | Best For | Size | Speed |
|-----------|------|----------|------|-------|
| `minilm` | MiniLM | **Default** - balanced performance | 80MB | ⚡⚡⚡ Fast |
| `mpnet` | MPNet | High accuracy applications | 420MB | ⚡⚡ Medium |
| `bert-base` | BERT | Classic NLP tasks | 440MB | ⚡⚡ Medium |
| `distilbert` | DistilBERT | Speed-critical applications | 250MB | ⚡⚡⚡ Fast |
| `roberta-base` | RoBERTa | Semantic similarity tasks | 500MB | ⚡⚡ Medium |
| `paraphrase-multilingual` | Multilingual | 50+ languages | 420MB | ⚡⚡ Medium |

### Summarization Models

| Model Key | Name | Best For | Size | Speed |
|-----------|------|----------|------|-------|
| `bart-large` | BART Large | **Default** - high quality | 1.6GB | ⚡ Slow |
| `bart-base` | BART Base | Balanced quality/speed | 560MB | ⚡⚡ Medium |
| `t5-small` | T5 Small | Fast inference | 240MB | ⚡⚡⚡ Fast |
| `t5-base` | T5 Base | Balanced performance | 890MB | ⚡⚡ Medium |
| `t5-large` | T5 Large | Maximum quality | 2.9GB | ⚡ Slow |
| `pegasus-cnn` | Pegasus CNN | News articles | 2.3GB | ⚡ Slow |
| `pegasus-xsum` | Pegasus XSum | Extreme summarization | 2.3GB | ⚡ Slow |
| `distilbart` | DistilBART | Fast summarization | 1.2GB | ⚡⚡ Medium |
| `led-base` | LED | Long documents (16K tokens) | 540MB | ⚡⚡ Medium |

## Usage Examples

### Information Retrieval

#### Basic Usage (Default: MiniLM)
```python
from src.information_retriever import InformationRetriever

# Uses MiniLM by default
retriever = InformationRetriever()
retriever.index_document(text)
results = retriever.search("query", method="semantic")
```

#### Using Different Models
```python
# High accuracy with MPNet
retriever = InformationRetriever(embedding_model='mpnet')

# Fast with DistilBERT
retriever = InformationRetriever(embedding_model='distilbert')

# Multilingual support
retriever = InformationRetriever(embedding_model='paraphrase-multilingual')
```

#### Model Information
```python
# List all available models
models = InformationRetriever.list_available_models()
print(models)  # ['minilm', 'mpnet', 'bert-base', ...]

# Get current model info
info = retriever.get_model_info()
print(f"Using: {info['name']} ({info['size_mb']}MB)")
```

### Text Summarization

#### Basic Usage (Default: BART Large)
```python
from src.summarizer import Summarizer

# Uses BART Large by default
summarizer = Summarizer()
summary = summarizer.summarize(text, method="abstractive")
```

#### Using Different Models
```python
# Fast with T5 Small
summarizer = Summarizer(summarization_model='t5-small')

# High quality with T5 Large
summarizer = Summarizer(summarization_model='t5-large')

# News articles with Pegasus
summarizer = Summarizer(summarization_model='pegasus-cnn')

# Long documents with LED (up to 16K tokens)
summarizer = Summarizer(summarization_model='led-base')
```

#### Model Information
```python
# List all available models
models = Summarizer.list_available_models()
print(models)  # ['bart-large', 'bart-base', 't5-small', ...]

# Get current model info
info = summarizer.get_model_info()
print(f"Using: {info['name']} - {info['description']}")
```

## Model Comparison

### When to Use Each Embedding Model

**MiniLM** (Default)
- ✅ Best for: General purpose, balanced speed/quality
- ✅ Use when: You need good results quickly
- ❌ Avoid when: Maximum accuracy is critical

**MPNet**
- ✅ Best for: High accuracy requirements
- ✅ Use when: Quality matters more than speed
- ❌ Avoid when: Resources are limited

**BERT Base**
- ✅ Best for: Classic NLP benchmarks, research
- ✅ Use when: You want proven performance
- ❌ Avoid when: You need the latest techniques

**DistilBERT**
- ✅ Best for: Real-time applications, mobile/edge
- ✅ Use when: Speed is the priority
- ❌ Avoid when: You need maximum accuracy

**RoBERTa**
- ✅ Best for: Semantic similarity tasks
- ✅ Use when: Understanding meaning is critical
- ❌ Avoid when: Speed is essential

**Paraphrase Multilingual**
- ✅ Best for: Non-English or multilingual documents
- ✅ Use when: Supporting 50+ languages
- ❌ Avoid when: English-only with speed priority

### When to Use Each Summarization Model

**BART Large** (Default)
- ✅ Best for: High quality summaries, research
- ✅ Use when: Quality matters most
- ❌ Avoid when: Resources are limited

**T5 Small/Base/Large**
- ✅ Best for: Flexible text-to-text tasks
- ✅ Use when: You want Google's proven model
- ❌ Avoid when: You need domain-specific (e.g., news)

**Pegasus CNN/XSum**
- ✅ Best for: News articles, specialized domains
- ✅ Use when: Your content matches training data
- ❌ Avoid when: General purpose needed

**DistilBART**
- ✅ Best for: Fast production systems
- ✅ Use when: Balancing quality and speed
- ❌ Avoid when: Maximum quality required

**LED**
- ✅ Best for: Long documents (papers, reports)
- ✅ Use when: Documents exceed 1024 tokens
- ❌ Avoid when: Short texts

## Performance Tips

1. **Start Small**: Begin with lightweight models (T5-small, DistilBERT) for testing
2. **Benchmark**: Compare models on your specific data before committing
3. **Cache Models**: Models are downloaded once and cached locally
4. **GPU Acceleration**: Use CUDA if available for 10-100x speedup
5. **Batch Processing**: Process multiple documents together for efficiency

## Model Selection Workflow

```
1. Define Requirements
   ├─ Speed critical? → Use small/distilled models
   ├─ Quality critical? → Use large/base models
   └─ Multilingual? → Use multilingual models

2. Test on Sample Data
   ├─ Try 2-3 candidate models
   └─ Measure quality and speed

3. Optimize
   ├─ Consider GPU acceleration
   ├─ Batch processing
   └─ Model quantization (advanced)

4. Deploy
   └─ Monitor performance in production
```

## Advanced Configuration

### Using Model Registry Directly
```python
from src.model_config import ModelRegistry

# Get model details
model_info = ModelRegistry.get_embedding_model('bert-base')
print(f"Model ID: {model_info.model_id}")
print(f"Size: {model_info.size_mb}MB")

# List all options
embedding_models = ModelRegistry.list_embedding_models()
summarization_models = ModelRegistry.list_summarization_models()
```

### Display All Available Models
```python
from src.model_config import list_models

# Show all models with descriptions
list_models('all')

# Show only embedding models
list_models('embedding')

# Show only summarization models
list_models('summarization')
```

## Troubleshooting

### Model Not Loading
```python
# Check if transformers is installed
pip install transformers torch

# Check if sentence-transformers is installed (for semantic search)
pip install sentence-transformers
```

### Out of Memory
- Use smaller models (t5-small, distilbert)
- Process shorter text chunks
- Enable GPU offloading
- Reduce batch size

### Slow Performance
- Use lightweight models (minilm, t5-small)
- Enable GPU acceleration
- Use batch processing
- Consider model quantization

## Future Enhancements

- [ ] Model quantization for faster inference
- [ ] Custom fine-tuned models
- [ ] Model ensemble support
- [ ] Automatic model selection based on document type
- [ ] GPU memory optimization
- [ ] Model compression techniques

## References

- [Hugging Face Model Hub](https://huggingface.co/models)
- [Sentence Transformers Documentation](https://www.sbert.net/)
- [BART Paper](https://arxiv.org/abs/1910.13461)
- [T5 Paper](https://arxiv.org/abs/1910.10683)
- [Pegasus Paper](https://arxiv.org/abs/1912.08777)