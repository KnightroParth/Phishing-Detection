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
        tuple: list of URLs, list of labels (1 = phishing)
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

    # Skip malformed URLs that urlparse rejects
    urls, labels = [], []
    for url, label in zip(df['url'].astype(str), df['label']):
        try:
            extract_features(url)
        except ValueError:
            continue
        urls.append(url)
        labels.append(int(float(label)))

    if len(set(labels)) != 2:
        raise ValueError("Expected both phishing and legitimate examples.")

    return urls, labels
