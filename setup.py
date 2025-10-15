from setuptools import setup, find_packages

setup(
    name="lattice-false-trails",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "requests>=2.32.0",
        "pydantic>=2.8.0",
        "pyyaml>=6.0.2"
    ],
    entry_points={
        "console_scripts": [
            "lattice-false-trails=false_trails.runner:run"
        ]
    },
    author="Your Name",
    description="Create respectful browsing noise from user-defined allowlist",
    license="MPL-2.0",
    python_requires=">=3.8",
)