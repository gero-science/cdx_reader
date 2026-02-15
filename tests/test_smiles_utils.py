import pytest
from cdx_reader import get_heavy_atom_count, select_best_smiles


class TestGetHeavyAtomCount:
    def test_simple_molecule(self):
        # Methane: CH4 -> 1 heavy atom (C)
        assert get_heavy_atom_count("C") == 1

    def test_benzene(self):
        # Benzene: C6H6 -> 6 heavy atoms
        assert get_heavy_atom_count("c1ccccc1") == 6

    def test_aspirin(self):
        # Aspirin: C9H8O4 -> 13 heavy atoms
        assert get_heavy_atom_count("CC(=O)Oc1ccccc1C(=O)O") == 13

    def test_empty_string(self):
        assert get_heavy_atom_count("") is None

    def test_none_input(self):
        assert get_heavy_atom_count(None) is None

    def test_invalid_smiles(self):
        assert get_heavy_atom_count("not_a_valid_smiles") is None


class TestSelectBestSmiles:
    def test_only_original_available(self):
        row = {
            "Ligand SMILES": "CCO",
            "smiles_cdx": None,
            "Ligand InChI Key": "LFQSCWFLJHTTHZ-UHFFFAOYSA-N",
            "inchi_key_cdx": None,
        }
        smiles, inchi = select_best_smiles(row)
        assert smiles == "CCO"
        assert inchi == "LFQSCWFLJHTTHZ-UHFFFAOYSA-N"

    def test_only_cdx_available(self):
        row = {
            "Ligand SMILES": None,
            "smiles_cdx": "CCO",
            "Ligand InChI Key": None,
            "inchi_key_cdx": "LFQSCWFLJHTTHZ-UHFFFAOYSA-N",
        }
        smiles, inchi = select_best_smiles(row)
        assert smiles == "CCO"
        assert inchi == "LFQSCWFLJHTTHZ-UHFFFAOYSA-N"

    def test_table_chemistry_tag_prefers_cdx(self):
        row = {
            "Ligand SMILES": "C",
            "smiles_cdx": "CCO",
            "Ligand InChI Key": "INCHI1",
            "inchi_key_cdx": "INCHI2",
            "smiles_source": "table_chemistry_tag",
        }
        smiles, inchi = select_best_smiles(row)
        assert smiles == "CCO"
        assert inchi == "INCHI2"

    def test_similar_size_prefers_cdx(self):
        # Both molecules have similar heavy atom count (within tolerance=1)
        row = {
            "Ligand SMILES": "CCO",  # 3 heavy atoms
            "smiles_cdx": "CCCO",  # 4 heavy atoms
            "Ligand InChI Key": "INCHI1",
            "inchi_key_cdx": "INCHI2",
        }
        smiles, inchi = select_best_smiles(row, tolerance=1)
        assert smiles == "CCCO"
        assert inchi == "INCHI2"

    def test_large_difference_prefers_original(self):
        # Large difference in heavy atom count
        row = {
            "Ligand SMILES": "c1ccccc1CCO",  # 9 heavy atoms
            "smiles_cdx": "C",  # 1 heavy atom
            "Ligand InChI Key": "INCHI1",
            "inchi_key_cdx": "INCHI2",
        }
        smiles, inchi = select_best_smiles(row, tolerance=1)
        assert smiles == "c1ccccc1CCO"
        assert inchi == "INCHI1"
