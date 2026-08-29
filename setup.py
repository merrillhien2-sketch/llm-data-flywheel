from setuptools import setup, find_packages

setup(
    name='dataflywheel',
    version='0.1.0',
    description='A data flywheel tool for synthetic data generation and management',
    packages=find_packages(),
    install_requires=[
        'torch>=2.0',
        'transformers>=4.30',
        'datasets>=2.0',
        'numpy>=1.24',
        'pandas>=2.0',
        'scikit-learn>=1.2',
        'tqdm>=4.65',
        'dvc>=3.0',
        'pyyaml>=6.0',
        'pydantic>=2.0',
        'fastapi>=0.100',
        'uvicorn>=0.23',
    ],
    extras_require={
        'dev': [
            'pytest>=7.0',
            'black>=23.0',
            'flake8>=6.0',
        ]
    },
    entry_points={
        'console_scripts': [
            'dataflywheel=dataflywheel.cli:main',
        ]
    },
)
