from setuptools import setup, find_packages

setup(
    name="hibob-api",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "click>=8.0.0",
        "httpx>=0.24.0",
        "rich>=13.0.0",
        "Pillow>=10.0.0",
    ],
    python_requires=">=3.9",
    entry_points={
        "console_scripts": [
            "hibob=hibob_cli_public.main:cli",
        ],
    },
)
