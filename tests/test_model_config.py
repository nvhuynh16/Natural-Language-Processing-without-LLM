"""
Tests for model_config module
Testing model registry and configuration
"""

import pytest
from src.model_config import ModelRegistry, ModelInfo, list_models


class TestModelRegistry:
    """Test suite for ModelRegistry class"""

    def test_get_embedding_model_default(self):
        """Test getting default embedding model"""
        model = ModelRegistry.get_embedding_model('minilm')
        assert model is not None
        assert model.name == 'MiniLM'
        assert 'MiniLM' in model.model_id

    def test_get_embedding_model_bert(self):
        """Test getting BERT embedding model"""
        model = ModelRegistry.get_embedding_model('bert-base')
        assert model is not None
        assert 'bert' in model.model_id.lower()
        assert model.task == 'sentence-embedding'

    def test_get_embedding_model_roberta(self):
        """Test getting RoBERTa embedding model"""
        model = ModelRegistry.get_embedding_model('roberta-base')
        assert model is not None
        assert 'roberta' in model.model_id.lower()

    def test_get_embedding_model_invalid(self):
        """Test getting invalid embedding model raises error"""
        with pytest.raises(ValueError, match="Unknown embedding model"):
            ModelRegistry.get_embedding_model('invalid-model')

    def test_get_summarization_model_default(self):
        """Test getting default summarization model"""
        model = ModelRegistry.get_summarization_model('bart-large')
        assert model is not None
        assert 'bart' in model.model_id.lower()
        assert model.task == 'summarization'

    def test_get_summarization_model_t5(self):
        """Test getting T5 summarization model"""
        model = ModelRegistry.get_summarization_model('t5-base')
        assert model is not None
        assert 't5' in model.model_id.lower()

    def test_get_summarization_model_pegasus(self):
        """Test getting Pegasus summarization model"""
        model = ModelRegistry.get_summarization_model('pegasus-cnn')
        assert model is not None
        assert 'pegasus' in model.model_id.lower()

    def test_get_summarization_model_invalid(self):
        """Test getting invalid summarization model raises error"""
        with pytest.raises(ValueError, match="Unknown summarization model"):
            ModelRegistry.get_summarization_model('invalid-model')

    def test_list_embedding_models(self):
        """Test listing all embedding models"""
        models = ModelRegistry.list_embedding_models()
        assert isinstance(models, list)
        assert len(models) > 0
        assert 'minilm' in models
        assert 'bert-base' in models
        assert 'roberta-base' in models

    def test_list_summarization_models(self):
        """Test listing all summarization models"""
        models = ModelRegistry.list_summarization_models()
        assert isinstance(models, list)
        assert len(models) > 0
        assert 'bart-large' in models
        assert 't5-base' in models
        assert 'pegasus-cnn' in models

    def test_model_info_has_required_fields(self):
        """Test that ModelInfo has all required fields"""
        model = ModelRegistry.get_embedding_model('minilm')
        assert hasattr(model, 'name')
        assert hasattr(model, 'model_id')
        assert hasattr(model, 'description')
        assert hasattr(model, 'task')
        assert hasattr(model, 'size_mb')

    def test_get_model_info_embedding(self):
        """Test getting detailed model information for embedding"""
        info = ModelRegistry.get_model_info('minilm', task='embedding')
        assert 'Model:' in info
        assert 'MiniLM' in info
        assert 'Size:' in info

    def test_get_model_info_summarization(self):
        """Test getting detailed model information for summarization"""
        info = ModelRegistry.get_model_info('bart-large', task='summarization')
        assert 'Model:' in info
        assert 'BART' in info
        assert 'Size:' in info

    def test_all_embedding_models_have_valid_info(self):
        """Test that all registered embedding models have valid info"""
        for model_key in ModelRegistry.list_embedding_models():
            model = ModelRegistry.get_embedding_model(model_key)
            assert model.name
            assert model.model_id
            assert model.description
            assert model.size_mb > 0

    def test_all_summarization_models_have_valid_info(self):
        """Test that all registered summarization models have valid info"""
        for model_key in ModelRegistry.list_summarization_models():
            model = ModelRegistry.get_summarization_model(model_key)
            assert model.name
            assert model.model_id
            assert model.description
            assert model.size_mb > 0

    def test_model_registry_has_multiple_embedding_options(self):
        """Test that registry has multiple embedding model options"""
        models = ModelRegistry.list_embedding_models()
        assert len(models) >= 5  # At least 5 different options

    def test_model_registry_has_multiple_summarization_options(self):
        """Test that registry has multiple summarization model options"""
        models = ModelRegistry.list_summarization_models()
        assert len(models) >= 5  # At least 5 different options

    def test_list_models_function(self):
        """Test the convenience list_models function"""
        # Should not raise any errors
        list_models('embedding')
        list_models('summarization')
        list_models('all')