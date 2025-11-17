from setuptools import setup, find_packages

setup(
    name="biometric_attendance_sync",
    version="1.0.0",
    packages=find_packages(),
    zip_safe=False,
    include_package_data=True,
    install_requires=[
        "requests",
        "pickledb", 
        "pyzk",
        "PyQt5",
        "psutil"
    ],
)
