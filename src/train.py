"""
Model training logic for phishing detection.
"""

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import joblib
import pandas as pd
from .evaluate import evaluate_model
from .features import extract_features, normalize_url


def add_bare_domains(urls, labels):
    """Every legitimate URL in the dataset has a path, so a model trained on it
    calls any bare domain phishing. Add the domains of legitimate URLs as
    extra legitimate examples."""
    domains = set()
    for url, label in zip(urls, labels):
        if label == 0:
            domain = normalize_url(url).split("/")[0].split("?")[0].lower()
            try:
                extract_features(domain)
            except ValueError:
                continue
            domains.add(domain)
    domains = sorted(domains)
    return urls + domains, labels + [0] * len(domains)


def to_features(urls):
    return pd.DataFrame([extract_features(url) for url in urls])

def train_and_save_model(urls, labels, model_path='models/phishing_model.joblib'):
    """
    Trains a model and saves it to disk.

    Parameters:
        urls (list): Raw URLs
        labels (list): 1 = phishing, 0 = legitimate
        model_path (str): Path to save model

    Returns:
        model: Trained classifier
    """
    train_urls, test_urls, y_train, y_test = train_test_split(
        urls, labels, test_size=0.2, random_state=42)

    # Augment the training split only, so the test set stays untouched
    train_urls, y_train = add_bare_domains(train_urls, y_train)
    X_train, X_test = to_features(train_urls), to_features(test_urls)

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    evaluate_model(model, X_test, y_test)
    joblib.dump(model, model_path, compress=3)
    print(f"\n Model saved to: {model_path}")

    return model
