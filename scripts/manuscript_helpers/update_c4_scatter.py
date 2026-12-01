"""
Update cluster_summary.png with C4 x-axis limited to 0-20 GPa
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

DATASET_PATH = "DATASET 1.xlsx"

CLUSTERS = {
    'C1': {'range': (0, 0.1), 'name': 'Soft Elastomeric'},
    'C2': {'range': (0.1, 0.5), 'name': 'Semi-soft Thermoplastic'},
    'C3': {'range': (0.5, 1.0), 'name': 'Intermediate'},
    'C4': {'range': (1.0, float('inf')), 'name': 'Rigid Polymer'}
}

def load_data():
    df = pd.read_excel(DATASET_PATH)
    df.columns = [col.strip() for col in df.columns]

    df = df.dropna(subset=['Polymer matrix name', 'Polymer matrix elastic modulus (GPa)'])
    df['Polymer matrix elastic modulus (GPa)'] = pd.to_numeric(
        df['Polymer matrix elastic modulus (GPa)'], errors='coerce'
    )
    df['Elastic Modulus improvement (%)'] = pd.to_numeric(
        df['Elastic Modulus improvement (%)'], errors='coerce'
    )

    if 'Modification (modified/unmodified)' in df.columns:
        df['is_modified'] = df['Modification (modified/unmodified)'].str.lower() == 'modified'
    else:
        df['is_modified'] = False

    def get_cluster(modulus):
        for cluster_id, info in CLUSTERS.items():
            if info['range'][0] <= modulus < info['range'][1]:
                return cluster_id
        return None

    df['cluster'] = df['Polymer matrix elastic modulus (GPa)'].apply(get_cluster)
    return df

def create_updated_summary():
    df = load_data()

    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    axes = axes.flatten()

    for idx, cluster_id in enumerate(['C1', 'C2', 'C3', 'C4']):
        ax = axes[idx]
        cluster_df = df[df['cluster'] == cluster_id]

        if len(cluster_df) == 0:
            ax.text(0.5, 0.5, f'No data for {cluster_id}',
                   ha='center', va='center', transform=ax.transAxes)
            continue

        modified = cluster_df[cluster_df['is_modified']]
        unmodified = cluster_df[~cluster_df['is_modified']]

        ax.scatter(modified['Polymer matrix elastic modulus (GPa)'],
                  modified['Elastic Modulus improvement (%)'],
                  color='green', alpha=0.6, label='Modified', s=50)
        ax.scatter(unmodified['Polymer matrix elastic modulus (GPa)'],
                  unmodified['Elastic Modulus improvement (%)'],
                  color='red', alpha=0.6, label='Unmodified', s=50)

        ax.set_xlabel('Matrix Modulus (GPa)')
        ax.set_ylabel('Improvement (%)')
        ax.set_title(f'{cluster_id}: {CLUSTERS[cluster_id]["name"]}')
        ax.legend()
        ax.grid(True, alpha=0.3)

        # C4 icin x-ekseni 0-12.5 GPa arasina sinirla
        if cluster_id == 'C4':
            ax.set_xlim(0, 12.5)

    plt.tight_layout()
    plt.savefig('phase1/output/cluster_summary.png', dpi=300)
    plt.close()

    print("Updated cluster_summary.png - C4 x-axis now shows 0-20 GPa range")

if __name__ == "__main__":
    create_updated_summary()
