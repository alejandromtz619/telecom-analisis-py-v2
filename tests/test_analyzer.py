import unittest
import pandas as pd
from datetime import datetime
import sys
import os

# Agregar src al path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from telecom_analyzer import TelecomAnalyzer

class TestTelecomAnalyzer(unittest.TestCase):
    
    def setUp(self):
        self.analyzer = TelecomAnalyzer()
    
    def test_initialization(self):
        """Test que el analizador se inicializa correctamente"""
        self.assertIsInstance(self.analyzer.proveedores, list)
        self.assertIn('Tigo', self.analyzer.proveedores)
        self.assertIn('Personal', self.analyzer.proveedores)
    
    def test_provider_extraction(self):
        """Test extracción de proveedores"""
        # Esto se implementaría según tu lógica específica
        pass

if __name__ == '__main__':
    unittest.main()