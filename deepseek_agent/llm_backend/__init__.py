"""
LLM Backend Package
"""
import sys, os
_graphrag_zip = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app', 'graphrag', 'graphrag.zip')
if os.path.exists(_graphrag_zip) and _graphrag_zip not in sys.path:
    sys.path.insert(0, _graphrag_zip) 