from setuptools import setup, find_packages
 
setup(
    name="pit",
    version="0.1.0",
    description="a git-compatible version control system",
    author="Ruihan Chen",
    author_email="ruihanchen@berkeley.edu",
    python_requires=">=3.8",
    packages=find_packages(),
    entry_points={
        "console_scripts": ["pit=pit.cli:main"],
    },
)