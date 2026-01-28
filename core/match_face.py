import os
import pickle
import json
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import config

def load_all_embeddings():
    """
    Loads all registered embeddings and returns a list of embeddings and corresponding names.
    Returns: embeddings_list, names_list
    """
    embeddings_list = []
    names_list = []

    if not os.path.exists(config.REGISTERED_DIR):
        return embeddings_list, names_list

    for person_dir in os.listdir(config.REGISTERED_DIR):
        person_path = os.path.join(config.REGISTERED_DIR, person_dir)
        if os.path.isdir(person_path):
            embedding_file = os.path.join(person_path, 'embeddings.pkl')
            if os.path.exists(embedding_file):
                with open(embedding_file, 'rb') as f:
                    person_embeddings = pickle.load(f)
                    embeddings_list.extend(person_embeddings)
                    names_list.extend([person_dir] * len(person_embeddings))

    return np.array(embeddings_list), names_list

def match_face(embedding):
    """
    Matches the embedding against all stored embeddings.
    Input: embedding (numpy array)
    Output: (identity, confidence, profile) where identity is name or 'UNKNOWN', profile is dict or None
    """
    stored_embeddings, names = load_all_embeddings()

    if len(stored_embeddings) == 0:
        return 'UNKNOWN', 0.0, None

    similarities = cosine_similarity([embedding], stored_embeddings)[0]
    max_sim = np.max(similarities)
    best_index = np.argmax(similarities)

    if max_sim >= config.SIMILARITY_THRESHOLD:
        identity = names[best_index]
        # Load profile
        person_dir = os.path.join(config.REGISTERED_DIR, identity)
        profile_path = os.path.join(person_dir, 'profile.json')
        if os.path.exists(profile_path):
            with open(profile_path, 'r') as f:
                profile = json.load(f)
        else:
            profile = {"name": identity}
    else:
        identity = 'UNKNOWN'
        profile = None

    return identity, max_sim, profile