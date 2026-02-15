"""
cdx-reader: A Python library for reading ChemDraw CDX/CDXML files
and working with chemical SMILES data.
"""

from .smiles_utils import get_heavy_atom_count, select_best_smiles

__version__ = "0.1.0"
__all__ = [
    "get_heavy_atom_count",
    "select_best_smiles",
]
