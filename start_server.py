#!/usr/bin/env python
"""
School Form Request Website - Quick Start
This script starts the Django development server and opens it in the browser
"""

import os
import sys
import django
from django.core.management import execute_from_command_line

if __name__ == '__main__':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'SchoolForms.settings')
    
    try:
        execute_from_command_line(sys.argv + ['runserver'])
    except KeyboardInterrupt:
        print('\n\nServer stopped.')
        sys.exit(0)
