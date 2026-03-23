from setuptools import setup, find_packages

setup(
    name="arxiv-podcast",
    version="0.1.0",
    description="Convert arXiv papers into podcast-style audio episodes",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "arxiv>=2.1.0",
        "anthropic>=0.40.0",
        "elevenlabs>=1.0.0",
        "pydub>=0.25.1",
        "pymupdf>=1.23.0",
        "python-dotenv>=1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "arxiv-podcast=arxiv_podcast.cli:main",
        ],
    },
)
