import pandas as pd

from app.etl import transform_dataframe

def test_transform_dataframe():
    raw = pd.DataFrame([
    {'name': 'Aurora', 'tag': "AURA"},
    {'name': 'Astralis', 'tag': "ASTR"},
    {'name': '', 'tag': "NIP"},
    {'name': 'NIP', 'tag': "NIPOLOID"},
    {'name': 'Aurora', 'tag': "AURA"},
    ])


    clean, rejected = transform_dataframe(raw)

    assert len(clean) == 2
    assert len(rejected) == 2
    assert list(clean["name"]) == ['Aurora', 'Astralis']