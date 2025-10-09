"""
Intelligent Paper Pipeline - Core Modules

This package contains the core functionality for transforming static scientific PDFs
into living, interactive research experiences.
"""

__version__ = "0.1.0"
__author__ = "Intelligent Paper Team"
__email__ = "contact@intelligentpaper.org"

# Core modules
from .pdf_processor import PDFProcessor
from .data_sources import DataSourceRegistry
from .living_figures import LivingFigureGenerator
from .ai_analyzer import AIAnalyzer

__all__ = [
    "PDFProcessor",
    "DataSourceRegistry", 
    "LivingFigureGenerator",
    "AIAnalyzer"
]
