- [x] Verify that the copilot-instructions.md file in the .github directory is created.

- [x] Clarify Project Requirements
- [x] Scaffold the Project
- [x] Customize the Project
- [x] Install Required Extensions
- [x] Compile the Project
- [x] Create and Run Task
- [x] Launch the Project
- [x] Ensure Documentation is Complete

## Workspace Instructions

- Build a production-ready Python FastAPI HR-policy RAG application.
- Use PyMuPDF for PDF parsing, section-aware chunking, metadata, and 10-15% overlap.
- Use FAISS for vector retrieval and BM25 for keyword retrieval with reciprocal-rank fusion.
- Answers must be grounded only in retrieved indexed policy content.
- When no sufficiently relevant evidence exists, respond that the policy or content is unavailable.
- Do not add media or external integrations not explicitly requested.
