# setup.py - Package setup configuration
from setuptools import setup, find_packages

setup(
    name="asciidoc-linter",
    version="0.1.0",
    packages=find_packages(),
    extras_require={
        "test": [
            "pytest",
            "pytest-cov",
            "pytest-html",
            "pytest-metadata",
            "black",
            "flake8",
        ],
        "docs": [
            "sphinx",
            "sphinx-rtd-theme",
            "sphinx-autodoc-typehints",
        ],
    },
    entry_points={
        "console_scripts": [
            "asciidoc-lint=asciidoc_linter.cli:main",
        ],
    },
    author="Ralf D. Müller and the docToolchain contributors",
    description="A linter for AsciiDoc files",
    long_description=open("README.adoc", encoding="utf-8").read(),
    long_description_content_type="text/x-asciidoc",
    keywords="asciidoc, linter, documentation",
    url="https://github.com/docToolchain/asciidoc-linter",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Documentation",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "Programming Language :: Python :: 3.14",
        "Programming Language :: Python :: 3.15",
        "License :: OSI Approved :: MIT License",
    ],
    python_requires=">=3.11",
)
