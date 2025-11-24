from setuptools import setup

APP = ['main.py']
DATA_FILES = []
OPTIONS = {
    'argv_emulation': False,
    'packages': ['tkinter'],
    'includes': ['jaraco.text', 'jaraco.classes', 'jaraco.context'],
    'iconfile': '', # Add icon if available, otherwise leave empty
    'plist': {
        'CFBundleName': 'Presentation Timer',
        'CFBundleDisplayName': 'Presentation Timer',
        'CFBundleGetInfoString': "Presentation Timer App",
        'CFBundleIdentifier': "com.antigravity.presentationtimer",
        'CFBundleVersion': "0.1.0",
        'CFBundleShortVersionString': "0.1.0",
    }
}

setup(
    app=APP,
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)
