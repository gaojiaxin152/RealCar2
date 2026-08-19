# -*- coding: utf-8 -*-

import os
import fileinput
import sys
from setuptools import setup, find_packages
from codecs import open
from Cython.Build import cythonize
import inspect
import os

__pkgname__ = 'postprocess'
__version__ = '0.1'

# Package meta-data.
NAME = 'gcn_parking_slot'
DESCRIPTION = 'robosense reference system for parking slots'
URL = 'https://robosense.ai'
EMAIL = 'timon.he@robosense.cn'
AUTHOR = 'robosense'
REQUIRES_PYTHON = '>=3.5.0'
VERSION = '0.1.0'

here = os.path.abspath(os.path.dirname(__file__))

# Import the README and use it as the long-description.
# Note: this will only work if 'README.md' is present in your MANIFEST.in file!
try:
    with open(os.path.join(here, 'README.md'), encoding='utf-8') as f:
        long_description = '\n' + f.read()
except FileNotFoundError:
    long_description = DESCRIPTION

# Load the package's __version__.py module as a dictionary.
about = {}
if not VERSION:
    project_slug = NAME.lower().replace("-", "_").replace(" ", "_")
    with open(os.path.join(here, project_slug, '__version__.py')) as f:
        exec(f.read(), about)
else:
    about['__version__'] = VERSION

requires = []
require_file = 'requirements.txt'
if sys.platform.lower()[:3] == 'win':
    requires.append('pywin32>=219')
for line in fileinput.input(require_file):
    requires.append(line.replace('\n', ''))

packages = find_packages()


current_directory = os.getcwd()
folders = [directory for directory in os.listdir(current_directory) if os.path.isdir(os.path.join(current_directory, directory))]

ext_modules = []
for folder in folders:
    for (path, dirs, files) in os.walk(folder):
        for filename in files:
            file = os.path.join(path, filename)
            if '__init__' != os.path.splitext(filename)[0] and ('.py' == os.path.splitext(filename)[1] or '.pyx' == os.path.splitext(filename)[1]):
                ext_modules.append(file)

# print(ext_modules)
# with open('HISTORY.rst', 'r', 'utf-8') as f:
#     history = f.read()

setup(
    name=NAME,
    version=about['__version__'],
    author='timon',
    author_email='timon.he@robosense.cn',
    description=DESCRIPTION,
    long_description='',
    url='-',
    packages=[],
    package_data={},
    include_package_data=True,
    # scripts=['entrypoint.py'],
    # entry_points={
    #     "console_scripts": ["%s=entrypoint:run" % __pkgname__]
    # },
    package_dir={'slots': 'slots'},
    install_requires=requires,
    license='LENCENSE',
    zip_safe=False,
    classifiers=[
        'Development Status :: 1 - Production/Stable',
        'Intended Audience :: Developers',
        'Natural Language :: English',
        'Operating System :: OS Independent',
        'Programming Language :: Python',
        'Programming Language :: Python :: 3.8',
        'Topic :: Software Development :: Libraries :: Python Modules',
    ],
    ext_modules=cythonize(ext_modules),
)
