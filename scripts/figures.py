# ------------------------------------------------------------------
# DISSERTATION FIGURE GENERATION
# Standalone blocks that each load a results CSV and render one thesis figure.
# ------------------------------------------------------------------

# ------------------------------------------------------------------
# FIGURE 5 - CLINICAL COHORT
# Four bar-chart panels of stage, RECIST response, relapse and treatment timing.
# ------------------------------------------------------------------

import pandas as pd
import matplotlib.pyplot as plt

# Load clinical dataset
clinical = pd.read_csv("data/clinical_metadata/All_clinical.csv")

# Create figure
fig, axes = plt.subplots(2, 2, figsize=(12, 9))


# ------------------------------------------------------------------
# PLOT_COUNTS HELPER
# Draws one bar-chart panel of category counts with count labels.
# ------------------------------------------------------------------
def plot_counts(ax, series, title, xlabel, total_n=51):
    # Remove missing observations
    valid = series.dropna()

    # Count categories
    counts = valid.value_counts()

    bars = ax.bar(
        counts.index.astype(str),
        counts.values
    )

    # Labels
    ax.set_title(
        f"{title} (n = {len(valid)}/{total_n})",
        fontsize=12,
        fontweight="bold"
    )
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Number of patients")

    # Add count above each bar
    for bar in bars:
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height + 0.4,
            f"{int(height)}",
            ha="center",
            va="bottom",
            fontsize=10
        )

    # Cleaner appearance
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


# ------------------------------------------------------------------
# RENDER FIGURE 5 PANELS
# Renders the four panels (A-D) and saves the combined figure.
# ------------------------------------------------------------------

# A — Clinical stage
plot_counts(
    axes[0, 0],
    clinical["stage"],
    "A. Clinical stage code",
    "Recorded stage code"
)

# B — RECIST response
# NOTE: source dataset column is named "RCIST"
plot_counts(
    axes[0, 1],
    clinical["RCIST"],
    "B. RECIST response",
    "RECIST category"
)

# C — Relapse status
plot_counts(
    axes[1, 0],
    clinical["Relapse"],
    "C. Relapse status",
    "Relapse status"
)

# D — Treatment timing
plot_counts(
    axes[1, 1],
    clinical["treated"],
    "D. Treatment timing",
    "Treatment timing"
)

plt.tight_layout()

# Save at thesis-quality resolution
plt.savefig(
    "Figure5_clinical_cohort_characteristics.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

import matplotlib.pyplot as plt

# ------------------------------------------------------------------
# FIGURE 6 - FILTERING FUNNEL
# Bar chart of gene counts surviving each transcriptomic filtering step.
# ------------------------------------------------------------------

# -----------------------------
# Figure 6: Transcriptomic filtering funnel
# -----------------------------

stages = [
    "RNA-seq genes",
    "Valid, non-duplicate\nHGNC symbols",
    "Top variable genes\nused for PCA",
    "Stiffness-associated\ngenes"
]

counts = [
    18606,
    16639,
    5000,
    1116
]

fig, ax = plt.subplots(figsize=(10, 6))

bars = ax.bar(
    stages,
    counts
)

# Add counts above bars
for bar, count in zip(bars, counts):
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 250,
        f"{count:,}",
        ha="center",
        va="bottom",
        fontsize=11,
        fontweight="bold"
    )

ax.set_ylabel("Number of genes")
ax.set_title(
    "Transcriptomic gene-filtering workflow",
    fontsize=14,
    fontweight="bold"
)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# Explanatory note
ax.text(
    0.5,
    -0.18,
    "The 5,000-gene restriction applies only to the PCA branch; "
    "direct gene-level correlation used all 16,639 HGNC-deduplicated genes.",
    transform=ax.transAxes,
    ha="center",
    fontsize=9
)

plt.tight_layout()

plt.savefig(
    "Figure6_transcriptomic_filtering_funnel.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

# ------------------------------------------------------------------
# FIGURE 7 - PCA VS STIFFNESS
# Scree plot plus the top 10 PCs by correlation with tissue stiffness.
# ------------------------------------------------------------------

# ============================================
# FIGURE 7
# PCA variance and association with stiffness
# ============================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from sklearn.feature_selection import VarianceThreshold
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from scipy.stats import pearsonr, spearmanr

# ------------------------------------------------------------------
# LOCATE INPUT FILES
# Points to the RNA-seq and tissue-mechanics CSVs and ensures results/ exists.
# ------------------------------------------------------------------

# -----------------------------
# File paths
# -----------------------------

DATA_DIR = Path("data")

rna_path = DATA_DIR / "CANBUILD_Transcriptomics.csv"
stiffness_path = DATA_DIR / "AllData_CANBUILD_mechanics_simple.csv"

results_dir = Path("results")
results_dir.mkdir(exist_ok=True)

# ------------------------------------------------------------------
# LOAD RNA-SEQ MATRIX
# Loads the raw expression matrix, skipping the two metadata header rows.
# ------------------------------------------------------------------

# -----------------------------
# Load RNA data
# -----------------------------

rna = pd.read_csv(
    rna_path,
    skiprows=2
)

# ------------------------------------------------------------------
# LOAD STIFFNESS DATA
# Cleans the tissue-mechanics CSV and rebuilds matching sample IDs.
# ------------------------------------------------------------------

# -----------------------------
# Load and clean stiffness data
# -----------------------------

stiffness = pd.read_csv(
    stiffness_path,
    skiprows=2
)

stiffness.columns = [
    "sample_num",
    "stiffness_kpa",
    "relaxation_percent"
]

stiffness["sample_num"] = (
    stiffness["sample_num"]
    .astype(str)
    .str.strip()
)

stiffness["sample_id"] = "G" + stiffness["sample_num"]

stiffness["stiffness_kpa"] = pd.to_numeric(
    stiffness["stiffness_kpa"],
    errors="coerce"
)

stiffness = stiffness.dropna(
    subset=["sample_id", "stiffness_kpa"]
)

stiffness = stiffness[
    ["sample_id", "stiffness_kpa"]
]

# ------------------------------------------------------------------
# PREPARE RNA MATRIX
# Restricts to sample columns, dedupes genes, and transposes to samples x genes.
# ------------------------------------------------------------------

# -----------------------------
# Prepare RNA matrix
# -----------------------------

sample_cols = [
    col for col in rna.columns
    if str(col).startswith("G")
]

rna_samples = rna[
    ["hgnc_symbol"] + sample_cols
].copy()

rna_samples = rna_samples.dropna(
    subset=["hgnc_symbol"]
)

rna_samples = rna_samples.drop_duplicates(
    subset=["hgnc_symbol"]
)

rna_samples = rna_samples.set_index(
    "hgnc_symbol"
)

rna_t = rna_samples.T

# ------------------------------------------------------------------
# MATCH SAMPLES
# Restricts both tables to the sample IDs present in both.
# ------------------------------------------------------------------

# -----------------------------
# Match samples
# -----------------------------

shared_samples = sorted(
    set(rna_t.index).intersection(
        set(stiffness["sample_id"])
    )
)

rna_matched = rna_t.loc[
    shared_samples
].copy()

stiffness_matched = (
    stiffness
    .set_index("sample_id")
    .loc[shared_samples]
    .copy()
)

# ------------------------------------------------------------------
# REMOVE ZERO-VARIANCE GENES
# Drops genes with zero variance, which would break standardisation.
# ------------------------------------------------------------------

# -----------------------------
# Remove zero-variance genes
# -----------------------------

vt = VarianceThreshold(threshold=0.0)

rna_nonzero_array = vt.fit_transform(
    rna_matched
)

kept_genes = rna_matched.columns[
    vt.get_support()
]

rna_nonzero = pd.DataFrame(
    rna_nonzero_array,
    index=rna_matched.index,
    columns=kept_genes
)

# ------------------------------------------------------------------
# KEEP TOP VARIABLE GENES
# Restricts the PCA input to the 5,000 highest-variance genes.
# ------------------------------------------------------------------

# -----------------------------
# Keep top 5,000 variable genes
# -----------------------------

gene_variances = (
    rna_nonzero
    .var(axis=0)
    .sort_values(ascending=False)
)

top_genes = gene_variances.head(
    5000
).index

rna_top = rna_nonzero[
    top_genes
].copy()

# ------------------------------------------------------------------
# SCALE AND RUN PCA
# Standardises the gene matrix and runs PCA to get per-sample PC scores.
# ------------------------------------------------------------------

# -----------------------------
# Scale and perform PCA
# -----------------------------

scaler = StandardScaler()

rna_scaled = scaler.fit_transform(
    rna_top
)

pca = PCA()

pcs = pca.fit_transform(
    rna_scaled
)

pc_names = [
    f"PC{i+1}"
    for i in range(pcs.shape[1])
]

pc_scores = pd.DataFrame(
    pcs,
    index=rna_top.index,
    columns=pc_names
)

explained_variance = (
    pca.explained_variance_ratio_
)

# ------------------------------------------------------------------
# CORRELATE PCS WITH STIFFNESS
# Ranks PCs by absolute Pearson correlation with stiffness and keeps the top 10.
# ------------------------------------------------------------------

# -----------------------------
# Correlate PCs with stiffness
# -----------------------------

pc_results = []

for pc in pc_scores.columns:

    pearson_r, pearson_p = pearsonr(
        pc_scores[pc],
        stiffness_matched["stiffness_kpa"]
    )

    spearman_r, spearman_p = spearmanr(
        pc_scores[pc],
        stiffness_matched["stiffness_kpa"]
    )

    pc_results.append({
        "PC": pc,
        "pearson_r": pearson_r,
        "pearson_p": pearson_p,
        "spearman_r": spearman_r,
        "spearman_p": spearman_p
    })

pc_stiffness_df = pd.DataFrame(
    pc_results
)

pc_stiffness_df["abs_pearson"] = (
    pc_stiffness_df["pearson_r"].abs()
)

# Top 10 PCs by absolute Pearson correlation
top10 = (
    pc_stiffness_df
    .sort_values(
        "abs_pearson",
        ascending=False
    )
    .head(10)
    .copy()
)

# Sort for bar chart
top10 = top10.sort_values(
    "pearson_r"
)

# -----------------------------
# Create Figure 7
# -----------------------------

fig, axes = plt.subplots(
    1,
    2,
    figsize=(13, 5.5)
)

# ------------------------------------------------------------------
# PANEL A - SCREE PLOT
# Variance explained by the first 20 principal components.
# ------------------------------------------------------------------

# ============================================
# Panel A: Scree plot
# ============================================

axes[0].plot(
    range(1, 21),
    explained_variance[:20],
    marker="o"
)

axes[0].set_xlabel(
    "Principal Component"
)

axes[0].set_ylabel(
    "Proportion of Variance Explained"
)

axes[0].set_title(
    "A   Transcriptomic Variance Explained",
    loc="left",
    fontweight="bold"
)

axes[0].set_xticks(
    range(1, 21)
)

# ------------------------------------------------------------------
# PANEL B - PC CORRELATIONS
# Top-10 PCs' correlation with stiffness, with significant bars outlined.
# ------------------------------------------------------------------

# ============================================
# Panel B: PC vs stiffness correlations
# ============================================

bars = axes[1].barh(
    top10["PC"],
    top10["pearson_r"]
)

# Highlight nominally significant PCs
for bar, p_value in zip(
    bars,
    top10["pearson_p"]
):
    if p_value < 0.05:
        bar.set_edgecolor("black")
        bar.set_linewidth(2)

axes[1].axvline(
    0,
    linewidth=1
)

axes[1].set_xlabel(
    "Pearson correlation with tissue stiffness (r)"
)

axes[1].set_ylabel(
    "Principal Component"
)

axes[1].set_title(
    "B   Association with Tissue Stiffness",
    loc="left",
    fontweight="bold"
)

plt.tight_layout()

# ------------------------------------------------------------------
# SAVE FIGURE 7
# Saves the figure to results/ at thesis-quality resolution.
# ------------------------------------------------------------------

# -----------------------------
# Save high-resolution image
# -----------------------------

output_path = (
    results_dir /
    "Figure_7_PCA_stiffness.png"
)

plt.savefig(
    output_path,
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print(
    f"Figure 7 saved to: {output_path}"
)

# ------------------------------------------------------------------
# FIGURE 8 - MOLECULAR CORRELATIONS
# Top-10 gene and protein features by absolute Pearson correlation.
# ------------------------------------------------------------------

# ============================================
# FIGURE 8
# Strongest gene- and protein-level correlations
# ============================================

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

RESULTS_DIR = Path("results")

# ------------------------------------------------------------------
# LOAD GENE CORRELATIONS
# Loads gene-vs-stiffness correlations and keeps the top 10 by magnitude.
# ------------------------------------------------------------------

# --------------------------------------------------
# Load gene correlation results
# --------------------------------------------------

gene_path = RESULTS_DIR / "final_genes_balanced.csv"

gene_df = pd.read_csv(gene_path)

# Rank by absolute Pearson correlation
gene_top10 = (
    gene_df
    .assign(abs_r=lambda x: x["pearson_r"].abs())
    .sort_values("abs_r", ascending=False)
    .head(10)
    .sort_values("pearson_r")
)

# ------------------------------------------------------------------
# LOAD PROTEIN CORRELATIONS
# Tries several candidate filenames and raises if none are found.
# ------------------------------------------------------------------

# --------------------------------------------------
# Load protein correlation results
# --------------------------------------------------
# Change this filename if your actual protein-correlation
# output has a different name.

possible_protein_files = [
    RESULTS_DIR / "protein_correlations.csv",
    RESULTS_DIR / "protein_correlation_results.csv",
    RESULTS_DIR / "protein_matrix_index_correlations.csv",
    RESULTS_DIR / "neo4j_protein_correlations.csv"
]

protein_path = None

for path in possible_protein_files:
    if path.exists():
        protein_path = path
        break

if protein_path is None:
    raise FileNotFoundError(
        "Could not find the protein-correlation CSV in results/. "
        "Update possible_protein_files with the correct filename."
    )

protein_df = pd.read_csv(protein_path)

print("Using protein file:", protein_path)
print("Protein columns:", protein_df.columns.tolist())

# ------------------------------------------------------------------
# DETECT PROTEIN COLUMNS
# Identifies which columns hold the protein name and correlation value.
# ------------------------------------------------------------------

# --------------------------------------------------
# Detect likely protein-name and correlation columns
# --------------------------------------------------

protein_name_candidates = [
    "protein",
    "symbol",
    "protein_symbol",
    "gene",
    "name"
]

protein_name_col = next(
    (c for c in protein_name_candidates if c in protein_df.columns),
    None
)

if protein_name_col is None:
    raise ValueError(
        "Could not identify the protein-name column. "
        f"Available columns: {protein_df.columns.tolist()}"
    )

protein_r_candidates = [
    "pearson_r",
    "correlation",
    "r"
]

protein_r_col = next(
    (c for c in protein_r_candidates if c in protein_df.columns),
    None
)

if protein_r_col is None:
    raise ValueError(
        "Could not identify the protein Pearson-correlation column. "
        f"Available columns: {protein_df.columns.tolist()}"
    )

# Top 10 by absolute Pearson correlation
protein_top10 = (
    protein_df
    .assign(abs_r=lambda x: x[protein_r_col].abs())
    .sort_values("abs_r", ascending=False)
    .head(10)
    .sort_values(protein_r_col)
)

# ------------------------------------------------------------------
# BUILD FIGURE 8 LAYOUT
# Builds the two-panel figure layout.
# ------------------------------------------------------------------

# --------------------------------------------------
# Create Figure 8
# --------------------------------------------------

fig, axes = plt.subplots(
    1,
    2,
    figsize=(13, 6)
)

# ------------------------------------------------------------------
# PANEL A - GENES VS STIFFNESS
# Top-10 genes by Pearson correlation with sqrt(stiffness).
# ------------------------------------------------------------------

# --------------------------------------------------
# Panel A: genes vs sqrt stiffness
# --------------------------------------------------

axes[0].barh(
    gene_top10["gene"],
    gene_top10["pearson_r"]
)

axes[0].axvline(
    0,
    linewidth=1
)

axes[0].set_xlabel(
    "Pearson correlation with √stiffness (r)"
)

axes[0].set_ylabel(
    "Gene"
)

axes[0].set_title(
    "A   Gene Expression vs Tissue Stiffness",
    loc="left",
    fontweight="bold"
)

# ------------------------------------------------------------------
# PANEL B - PROTEINS VS MATRIX INDEX
# Top-10 proteins by Pearson correlation with matrix index.
# ------------------------------------------------------------------

# --------------------------------------------------
# Panel B: proteins vs matrix index
# --------------------------------------------------

axes[1].barh(
    protein_top10[protein_name_col],
    protein_top10[protein_r_col]
)

axes[1].axvline(
    0,
    linewidth=1
)

axes[1].set_xlabel(
    "Pearson correlation with matrix index (r)"
)

axes[1].set_ylabel(
    "Protein"
)

axes[1].set_title(
    "B   Protein Abundance vs Matrix Index",
    loc="left",
    fontweight="bold"
)

plt.tight_layout()

output_path = RESULTS_DIR / "Figure_8_Molecular_Correlations.png"

plt.savefig(
    output_path,
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print(f"Figure 8 saved to: {output_path}")
# ------------------------------------------------------------------
# TABLE 10 - BENCHMARK PERFORMANCE
# Summary-statistics table of chatbot runtime and result-set size.
# ------------------------------------------------------------------

# ============================================================
# TABLE 10 — BENCHMARK EXECUTION PERFORMANCE
# ============================================================

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Load question-level benchmark output
benchmark_path = Path(
    "chatbot/evaluation/outputs/chatbot_batch_execution_summary.csv"
)

df = pd.read_csv(benchmark_path)

# Calculate summary statistics
n_questions = len(df)
n_success = df["Success"].sum()

mean_runtime = df["Runtime_Seconds"].mean()
median_runtime = df["Runtime_Seconds"].median()
min_runtime = df["Runtime_Seconds"].min()
max_runtime = df["Runtime_Seconds"].max()

mean_rows = df["Result_Rows"].mean()
median_rows = df["Result_Rows"].median()
min_rows = df["Result_Rows"].min()
max_rows = df["Result_Rows"].max()

table_df = pd.DataFrame({
    "Performance metric": [
        "Questions evaluated",
        "Successful executions",
        "Mean runtime",
        "Median runtime",
        "Runtime range",
        "Mean rows returned",
        "Median rows returned",
        "Result-set range"
    ],
    "Result": [
        f"{n_questions}",
        f"{n_success}/{n_questions} ({100*n_success/n_questions:.0f}%)",
        f"{mean_runtime:.2f} s",
        f"{median_runtime:.2f} s",
        f"{min_runtime:.2f}-{max_runtime:.2f} s",
        f"{mean_rows:.1f}",
        f"{median_rows:.0f}",
        f"{min_rows:.0f}-{max_rows:.0f}"
    ]
})

print(table_df)

# Plot as thesis-ready table
fig, ax = plt.subplots(figsize=(8, 4.8))
ax.axis("off")

table = ax.table(
    cellText=table_df.values,
    colLabels=table_df.columns,
    cellLoc="left",
    colLoc="left",
    loc="center",
    colWidths=[0.62, 0.38]
)

table.auto_set_font_size(False)
table.set_fontsize(11)
table.scale(1, 1.65)

# Bold header
for col in range(len(table_df.columns)):
    table[(0, col)].set_text_props(weight="bold")

plt.tight_layout()

output_dir = Path("figures")
output_dir.mkdir(exist_ok=True)

plt.savefig(
    output_dir / "table_benchmark_execution_performance.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

# ------------------------------------------------------------------
# FIGURE 11 - BENCHMARK OUTCOMES
# Bar chart of the percentage of questions meeting each correctness criterion.
# ------------------------------------------------------------------

# ============================================================
# FIGURE 11 — CHATBOT BENCHMARK OUTCOMES
# ============================================================

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

evaluation_path = Path(
    "chatbot/evaluation/outputs/master_evaluation_table.csv"
)

df = pd.read_csv(evaluation_path)

# ------------------------------------------------------------------
# TO_BOOL HELPER
# Normalises the evaluation CSV's mixed yes/no values into booleans.
# ------------------------------------------------------------------
# Convert tick marks / boolean-like values to True or False
def to_bool(series):
    return (
        series.astype(str)
        .str.strip()
        .str.lower()
        .isin(["true", "1", "yes", "y", "✓"])
    )

# Calculate metrics directly from the evaluation file
metrics = {
    "Schema-use\ncorrectness":
        to_bool(df["Schema_Correct"]).mean() * 100,

    "Row-count\nagreement":
        to_bool(df["Row_Count_Match"]).mean() * 100,

    "Logical\nequivalence":
        to_bool(df["Logic_Correct"]).mean() * 100,

    "Result\nequivalence":
        to_bool(df["Result_Equivalent"]).mean() * 100,

    "Overall\ncorrectness":
        to_bool(df["Overall_Correct"]).mean() * 100
}

labels = list(metrics.keys())
values = list(metrics.values())

# Print values first so you can verify them
print("\nFigure 11 benchmark metrics:")
for label, value in metrics.items():
    count = round(value / 100 * len(df))
    print(f"{label.replace(chr(10), ' ')}: {value:.0f}% ({count}/{len(df)})")

# Create figure
fig, ax = plt.subplots(figsize=(9, 5.5))

bars = ax.bar(labels, values)

ax.set_ylabel("Questions meeting criterion (%)")
ax.set_ylim(0, 110)
ax.set_title("GraphRAG Chatbot Benchmark Outcomes (n = 25)")

# Add percentages and counts
for bar, value in zip(bars, values):

    count = round(value / 100 * len(df))

    ax.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 2,
        f"{value:.0f}%\n({count}/{len(df)})",
        ha="center",
        va="bottom",
        fontsize=10
    )

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

plt.tight_layout()

output_dir = Path("figures")
output_dir.mkdir(exist_ok=True)

plt.savefig(
    output_dir / "figure11_chatbot_benchmark_outcomes.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

# ------------------------------------------------------------------
# KNOWLEDGE GRAPH COMPOSITION
# Loads the live graph node/relationship counts and prints them for inspection.
# ------------------------------------------------------------------

# ============================================================
# KNOWLEDGE GRAPH COMPOSITION
# ============================================================

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ------------------------------------------------------------
# Load live graph audit counts
# ------------------------------------------------------------

path = Path(
    "chatbot/evaluation/outputs/graph_validation_counts.csv"
)

df = pd.read_csv(path)

print("\nGraph validation file:")
print(df)
print("\nColumns:")
print(df.columns.tolist())