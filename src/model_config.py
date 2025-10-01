"""
Model Configuration Module
Defines available models and their configurations for NLP tasks
"""

from typing import Dict, List
from dataclasses import dataclass


@dataclass
class ModelInfo:
    """Information about a model"""
    name: str
    model_id: str
    description: str
    task: str
    size_mb: int


class ModelRegistry:
    """Registry of available models for different NLP tasks"""

    # Embedding models for semantic search
    EMBEDDING_MODELS = {
        'minilm': ModelInfo(
            name='MiniLM',
            model_id='all-MiniLM-L6-v2',
            description='Fast and lightweight, good balance of speed and quality',
            task='sentence-embedding',
            size_mb=80
        ),
        'mpnet': ModelInfo(
            name='MPNet',
            model_id='all-mpnet-base-v2',
            description='High quality embeddings, slower but more accurate',
            task='sentence-embedding',
            size_mb=420
        ),
        'bert-base': ModelInfo(
            name='BERT Base',
            model_id='bert-base-nli-mean-tokens',
            description='Classic BERT for sentence embeddings',
            task='sentence-embedding',
            size_mb=440
        ),
        'distilbert': ModelInfo(
            name='DistilBERT',
            model_id='distilbert-base-nli-stsb-mean-tokens',
            description='Faster, smaller BERT variant',
            task='sentence-embedding',
            size_mb=250
        ),
        'roberta-base': ModelInfo(
            name='RoBERTa Base',
            model_id='roberta-base-nli-stsb-mean-tokens',
            description='RoBERTa variant optimized for semantic similarity',
            task='sentence-embedding',
            size_mb=500
        ),
        'paraphrase-multilingual': ModelInfo(
            name='Paraphrase Multilingual',
            model_id='paraphrase-multilingual-MiniLM-L12-v2',
            description='Supports 50+ languages',
            task='sentence-embedding',
            size_mb=420
        )
    }

    # Summarization models
    SUMMARIZATION_MODELS = {
        'bart-large': ModelInfo(
            name='BART Large CNN',
            model_id='facebook/bart-large-cnn',
            description='High quality abstractive summarization (default)',
            task='summarization',
            size_mb=1600
        ),
        'bart-base': ModelInfo(
            name='BART Base',
            model_id='facebook/bart-base',
            description='Smaller, faster BART model',
            task='summarization',
            size_mb=560
        ),
        't5-small': ModelInfo(
            name='T5 Small',
            model_id='t5-small',
            description='Google T5 - small and fast',
            task='summarization',
            size_mb=240
        ),
        't5-base': ModelInfo(
            name='T5 Base',
            model_id='t5-base',
            description='Google T5 - balanced performance',
            task='summarization',
            size_mb=890
        ),
        't5-large': ModelInfo(
            name='T5 Large',
            model_id='t5-large',
            description='Google T5 - high quality, slower',
            task='summarization',
            size_mb=2950
        ),
        'pegasus-cnn': ModelInfo(
            name='Pegasus CNN/DailyMail',
            model_id='google/pegasus-cnn_dailymail',
            description='Pegasus trained on news articles',
            task='summarization',
            size_mb=2280
        ),
        'pegasus-xsum': ModelInfo(
            name='Pegasus XSum',
            model_id='google/pegasus-xsum',
            description='Pegasus trained on extreme summarization',
            task='summarization',
            size_mb=2280
        ),
        'distilbart': ModelInfo(
            name='DistilBART',
            model_id='sshleifer/distilbart-cnn-12-6',
            description='Distilled BART - fast and lightweight',
            task='summarization',
            size_mb=1200
        ),
        'led-base': ModelInfo(
            name='Longformer LED',
            model_id='allenai/led-base-16384',
            description='Handles long documents (up to 16K tokens)',
            task='summarization',
            size_mb=540
        )
    }

    @classmethod
    def get_embedding_model(cls, model_key: str = 'minilm') -> ModelInfo:
        """
        Get embedding model info by key

        Args:
            model_key: Key of the model (default: 'minilm')

        Returns:
            ModelInfo object

        Raises:
            ValueError: If model key not found
        """
        if model_key not in cls.EMBEDDING_MODELS:
            available = ', '.join(cls.EMBEDDING_MODELS.keys())
            raise ValueError(f"Unknown embedding model: {model_key}. Available: {available}")
        return cls.EMBEDDING_MODELS[model_key]

    @classmethod
    def get_summarization_model(cls, model_key: str = 'bart-large') -> ModelInfo:
        """
        Get summarization model info by key

        Args:
            model_key: Key of the model (default: 'bart-large')

        Returns:
            ModelInfo object

        Raises:
            ValueError: If model key not found
        """
        if model_key not in cls.SUMMARIZATION_MODELS:
            available = ', '.join(cls.SUMMARIZATION_MODELS.keys())
            raise ValueError(f"Unknown summarization model: {model_key}. Available: {available}")
        return cls.SUMMARIZATION_MODELS[model_key]

    @classmethod
    def list_embedding_models(cls) -> List[str]:
        """List all available embedding model keys"""
        return list(cls.EMBEDDING_MODELS.keys())

    @classmethod
    def list_summarization_models(cls) -> List[str]:
        """List all available summarization model keys"""
        return list(cls.SUMMARIZATION_MODELS.keys())

    @classmethod
    def get_model_info(cls, model_key: str, task: str = 'embedding') -> str:
        """
        Get detailed information about a model

        Args:
            model_key: Model key
            task: Task type ('embedding' or 'summarization')

        Returns:
            Formatted string with model information
        """
        if task == 'embedding':
            model = cls.get_embedding_model(model_key)
        else:
            model = cls.get_summarization_model(model_key)

        return f"""
Model: {model.name}
ID: {model.model_id}
Description: {model.description}
Size: ~{model.size_mb}MB
Task: {model.task}
"""


# Convenience functions
def list_models(task: str = 'all') -> None:
    """
    Print available models

    Args:
        task: 'embedding', 'summarization', or 'all'
    """
    if task in ('embedding', 'all'):
        print("Embedding Models (for semantic search):")
        print("-" * 60)
        for key, model in ModelRegistry.EMBEDDING_MODELS.items():
            print(f"  {key:25} - {model.description}")
        print()

    if task in ('summarization', 'all'):
        print("Summarization Models:")
        print("-" * 60)
        for key, model in ModelRegistry.SUMMARIZATION_MODELS.items():
            print(f"  {key:25} - {model.description}")
        print()


if __name__ == "__main__":
    # Demo: list all available models
    list_models('all')