"""Setup configuration for HearAI Sound package."""

from pathlib import Path
from setuptools import setup, find_packages

# Read the README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8") if (this_directory / "README.md").exists() else ""

# Read requirements
def read_requirements(filename):
    with open(this_directory / filename, encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip() and not line.startswith("#")]

setup(
    name="heari-sound",
    version="1.0.0",
    author="HearAI Team",
    description="AI and audio processing package for sound event detection",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/heari-sound",
    packages=find_packages(),
    package_data={
        "sound": [
            "models/ast_esc50/*",
        ],
    },
    include_package_data=True,
    install_requires=read_requirements("requirements.txt"),
    python_requires=">=3.9",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
