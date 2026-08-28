install.packages(c(
  "dplyr",
  "readr",
  "tidyr"
))

if (!requireNamespace("BiocManager", quietly = TRUE))
  install.packages("BiocManager")

install.packages("msigdbr")