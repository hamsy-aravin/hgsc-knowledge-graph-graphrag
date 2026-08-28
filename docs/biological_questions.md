# HGSOC Knowledge Graph Biological Question Set

## Purpose

This document defines the benchmark biological questions that the knowledge graph and GraphRAG system should be able to answer.

These questions will later be used to evaluate:
- Cypher query correctness
- LLM-generated query accuracy
- Biological relevance of responses
- Explainability of retrieved evidence

---

# Gene–Stiffness Questions

Q1. Which genes are most strongly correlated with tumour stiffness?

Q2. Which genes are most strongly negatively correlated with tumour stiffness?

Q3. Which proteins are associated with stiffness-related metrics?

Q4. Which genes are associated with tissue relaxation measurements?

Q5. Which genes are associated with high-stiffness tumours?

Q6. Which genes are associated with low-stiffness tumours?

---

# GO Annotation Questions

Q7. Which GO terms are associated with stiffness-related genes?

Q8. Which biological processes occur most frequently among stiffness-associated genes?

Q9. Which cellular components are associated with stiffness-related genes?

Q10. Which molecular functions are associated with stiffness-related genes?

---

# Clinical Outcome Questions

Q11. Which tumour samples experienced relapse?

Q12. Which tumour samples achieved survival outcomes?

Q13. What is the average stiffness of relapse samples?

Q14. What is the average stiffness of non-relapse samples?

Q15. Which genes are associated with relapse samples?

---

# Treatment Questions

Q16. Which drugs were administered to relapse samples?

Q17. Which drugs were administered to non-relapse samples?

Q18. Which treatment statuses are associated with high stiffness?

---

# Immune Microenvironment Questions

Q19. Which cytokines are associated with high stiffness?

Q20. Which leukocytes are associated with high stiffness?

Q21. Which cytokines are associated with relapse?

Q22. Which leukocyte populations are associated with relapse?

---

# Multi-hop Questions

Q23. Which stiffness-associated genes are linked to relapse?

Q24. Which GO terms occur among relapse-associated genes?

Q25. Which proteins correlate with metrics associated with relapse?

Q26. Which pathways connect stiffness-associated genes to clinical outcomes?

Q27. Which cytokines are linked to stiffness-associated genes?

Q28. Which drugs are associated with tumours containing stiffness-associated genes?

Q29. Which GO terms occur among genes associated with both stiffness and relapse?

Q30. Which biological mechanisms may explain the relationship between stiffness and relapse?

