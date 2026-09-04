from setuptools import setup, find_packages
setup(
    name="raff-auth",
    version="1.0.0",
    description="RAFF AUTH Python SDK",
    packages=find_packages(),
    install_requires=["requests"],
    python_requires=">=3.8",
)
