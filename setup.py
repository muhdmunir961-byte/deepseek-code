#!/usr/bin/env python3
"""Setup script for AgentDeep v1.4.0."""

from setuptools import setup, find_packages

setup(
    name="agentdeep",
    version="1.4.0",
    description="Cross-platform AI coding agent with multi-provider support",
    author="AgentDeep Team",
    packages=find_packages(),
    py_modules=["cli", "kit"],
    install_requires=[
        "rich>=13.0.0",
        "prompt_toolkit>=3.0.0",
        "websockets>=12.0",
        "aiohttp>=3.9.0",
    ],
    entry_points={
        "console_scripts": [
            "agentdeep=kit:main",
        ],
    },
)
