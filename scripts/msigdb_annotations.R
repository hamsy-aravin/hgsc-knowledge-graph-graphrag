library(msigdbr)
library(dplyr)
library(readr)
library(tidyr)

# ------------------------------------------------------------------
# MSIGDB GO ANNOTATIONS
# Annotates genes with GO Cellular Component terms and merges them into gene properties.
# ------------------------------------------------------------------

# ------------------------------------------------------------------
# LOAD GENE LIST
# Loads the gene list to annotate from the upstream correlation results.
# ------------------------------------------------------------------
# Load gene properties
gene_properties <- read_csv(
  "results/gene_properties.csv",
  show_col_types = FALSE
)

# Extract gene list
genes <- gene_properties$gene

print(length(genes))

# ------------------------------------------------------------------
# FETCH MSIGDB C5 COLLECTION
# Downloads the full GO ontology collection via msigdbr.
# ------------------------------------------------------------------
# Download MSigDB C5 ontology collection
msig_c5 <- msigdbr(
  species = "Homo sapiens",
  collection = "C5"
)

# Check available subcollections
print(unique(msig_c5$gs_subcollection))

# ------------------------------------------------------------------
# FILTER TO GO:CC SUBCOLLECTION
# Narrows the C5 collection down to GO Cellular Component terms only.
# ------------------------------------------------------------------
# Keep GO Cellular Component ontology only
msig_c5_cc <- msig_c5 %>%
  filter(gs_subcollection == "GO:CC")

# Check dimensions
print(dim(msig_c5_cc))

# ------------------------------------------------------------------
# MATCH GENES TO GO TERMS
# Filters GO:CC gene sets to the genes of interest, one row per pair.
# ------------------------------------------------------------------
# Match your genes to GO terms
gene_go_cc <- msig_c5_cc %>%
  filter(gene_symbol %in% genes) %>%
  select(
    gene = gene_symbol,
    go_term = gs_name
  ) %>%
  distinct()

# Check match results
print(nrow(gene_go_cc))
print(head(gene_go_cc))

# ------------------------------------------------------------------
# EXPORT GENE-GO RELATIONSHIPS
# Saves the long-format gene-to-GO-term mapping as its own CSV.
# ------------------------------------------------------------------
# Export Gene ↔ GO relationships
write_csv(
  gene_go_cc,
  "results/gene_go_cc_annotations.csv"
)

# ------------------------------------------------------------------
# COLLAPSE GO TERMS PER GENE
# Combines each gene's GO:CC terms into a single semicolon-separated string.
# ------------------------------------------------------------------
# Collapse GO terms into one property per gene
gene_go_cc_collapsed <- gene_go_cc %>%
  group_by(gene) %>%
  summarise(
    go_cc_terms = paste(
      unique(go_term),
      collapse = "; "
    ),
    .groups = "drop"
  )

# ------------------------------------------------------------------
# MERGE GO ANNOTATIONS
# Joins the collapsed GO:CC terms onto the gene properties table.
# ------------------------------------------------------------------
# Merge GO annotations into gene properties
ggene_properties_updated <- gene_properties %>%
  left_join(
    gene_go_cc_collapsed,
    by = "gene"
  )

# If column exists, fill missing values
if ("go_cc_terms" %in% colnames(gene_properties_updated)) {

  gene_properties_updated$go_cc_terms[
    is.na(gene_properties_updated$go_cc_terms)
  ] <- "None"

} else {

  gene_properties_updated$go_cc_terms <- "None"

}

# ------------------------------------------------------------------
# SAVE UPDATED GENE PROPERTIES
# Overwrites gene_properties.csv with the go_cc_terms column added.
# ------------------------------------------------------------------
# Save updated gene properties
write_csv(
  gene_properties_updated,
  "results/gene_properties.csv"
)

# Final checks
print(dim(gene_properties_updated))

head(gene_properties_updated)