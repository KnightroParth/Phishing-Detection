"""
Utility functions: loading data, label mapping, etc.
"""

import pandas as pd
from .features import extract_features

def load_dataset(path):
    """
    Loads the dataset and applies feature extraction.

    Parameters:
        path (str): Path to the CSV file.

    Returns:
        tuple: X (features), y (labels)
    """

    # Load dataset safely
    df = pd.read_csv(path, encoding='latin1', on_bad_lines='skip', low_memory=False)

    # Rename 'domain' column to 'url' for compatibility
    if 'domain' in df.columns:
        df.rename(columns={'domain': 'url'}, inplace=True)

    # Validate required columns
    if 'url' not in df.columns or 'label' not in df.columns:
        raise ValueError("CSV must contain 'url' and 'label' columns.")

    # Labels in this dataset are numeric: 1.0 = phishing, 0.0 = legitimate
    df = df.dropna(subset=['url', 'label'])

    # Extract features, skipping malformed URLs that urlparse rejects
    rows, targets = [], []
    for url, label in zip(df['url'], df['label']):
        try:
            rows.append(extract_features(str(url)))
        except ValueError:
            continue
        targets.append(int(float(label)))

    features = pd.DataFrame(rows)
    labels = pd.Series(targets, name='label')

    if labels.nunique() != 2:
        raise ValueError("Expected both phishing and legitimate examples.")

    return features, labels
