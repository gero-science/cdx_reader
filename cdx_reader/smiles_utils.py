import pandas as pd
from rdkit import Chem


def get_heavy_atom_count(smiles):
    """Get the number of heavy atoms from a SMILES string."""
    if pd.isna(smiles) or not smiles:
        return None
    try:
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return None
        return mol.GetNumHeavyAtoms()
    except Exception:
        return None


def select_best_smiles(row, tolerance=1):
    """
    Select the best SMILES between 'Ligand SMILES' and 'smiles_cdx'.

    Priority logic:
    1. If smiles_source is py2opsin/py2opsin_normalized/py2opsin_fix_iupac -> prefer original
       UNLESS original molecule is much smaller than cdx (likely incomplete)
    2. If smiles_source is table_chemistry_tag -> prefer smiles_cdx
    3. Otherwise compare by heavy atom count

    Returns tuple of (best_smiles, best_inchi_key).
    """
    orig_smiles = row.get('Ligand SMILES')
    cdx_smiles = row.get('smiles_cdx')
    orig_inchi = row.get('Ligand InChI Key')
    cdx_inchi = row.get('inchi_key_cdx')
    smiles_source = row.get('smiles_source', '')

    # If cdx is not available, use original
    if pd.isna(cdx_smiles) or not cdx_smiles:
        return orig_smiles, orig_inchi

    # If original is not available, use cdx
    if pd.isna(orig_smiles) or not orig_smiles:
        return cdx_smiles, cdx_inchi

    # Get heavy atom counts for comparison
    orig_count = get_heavy_atom_count(orig_smiles)
    cdx_count = get_heavy_atom_count(cdx_smiles)

    # If we can't get counts, fall back to original
    if orig_count is None or cdx_count is None:
        return orig_smiles, orig_inchi

    # If difference is within tolerance, prefer cdx (presumed more accurate)
    diff = abs(orig_count - cdx_count)
    # Always select CDX instead of MOL, defined by table_chemistry_tag
    if smiles_source == 'table_chemistry_tag':
        return cdx_smiles, cdx_inchi
    elif diff <= tolerance:
        return cdx_smiles, cdx_inchi
    else:
        return orig_smiles, orig_inchi
