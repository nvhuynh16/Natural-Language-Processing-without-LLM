from setuptools import setup, find_packages

# Read requirements, filtering out comments and empty lines
with open("requirements.txt") as f:
    requirements = [
        line.strip()
        for line in f.read().splitlines()
        if line.strip() and not line.strip().startswith('#')
    ]

setup(
    name="nlp-document-analyzer",
    version="1.0.0",
    description="Classical NLP document processing for information retrieval, summarization, and analysis without LLMs",
    author="NLP Document Analyzer Project",
    author_email="contact@example.com",
    url="https://github.com/yourusername/nlp-document-analyzer",
    packages=find_packages(exclude=["tests", "examples", "scripts"]),
    install_requires=requirements,
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Text Processing :: Linguistic",
    ],
    keywords="nlp document-processing information-retrieval summarization ocr",
    project_urls={
        "Documentation": "https://github.com/yourusername/nlp-document-analyzer#readme",
        "Source": "https://github.com/yourusername/nlp-document-analyzer",
        "Bug Reports": "https://github.com/yourusername/nlp-document-analyzer/issues",
    },
)