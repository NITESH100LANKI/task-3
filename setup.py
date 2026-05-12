"""
setup.py
--------
Package setup for pip-installable distribution of the HeadlineScraper project.
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r") as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith("#")]

setup(
    name="headline-scraper",
    version="1.0.0",
    author="SyntecxHub Intern",
    author_email="intern@syntecxhub.com",
    description="A professional web scraper for news headlines from RSS feeds",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/syntecxhub/headline-scraper",
    packages=find_packages(exclude=["tests*"]),
    classifiers=[
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: Internet :: WWW/HTTP :: Indexing/Search",
    ],
    python_requires=">=3.11",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "headline-scraper=main:main",
        ],
    },
)
