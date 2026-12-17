# AURA – Technical Interview Questions

<p align="center">

![Project](https://img.shields.io/badge/Project-AURA-blue?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-brightgreen?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![MCP](https://img.shields.io/badge/MCP-Integrated-purple)
![RAG](https://img.shields.io/badge/RAG-Implemented-orange)

</p>

**Project:** AURA – AI Unified Reasoning Assistant  
**Repository:** https://github.com/satya66123/AURA

---

## 1. Project Fundamentals

1. What is AURA, and what problem does it demonstrate?
2. Why did you choose Python and Streamlit?
3. What are the main architectural layers?
4. How are LLM providers integrated?
5. How does provider and model selection work?

## 2. Large Language Models

6. What is a Large Language Model?
7. What is the role of a provider abstraction?
8. How does AURA communicate with Ollama?
9. How do local and cloud LLM integrations differ?
10. Why are chat and embedding models configured separately?

## 3. Model Context Protocol

11. What is Model Context Protocol?
12. What are an MCP host, client, and server?
13. What is an MCP tool?
14. What are MCP resources and prompts?
15. What is the MCP communication lifecycle?
16. How does STDIO transport work?
17. How does AURA discover MCP tools?
18. How does AURA execute an MCP tool?
19. What is the difference between server object initialization and an active transport connection?

## 4. AI Agents and Tool Calling

20. What is an AI agent?
21. How does agent reasoning work?
22. What is a structured agent decision?
23. How does LLM-driven tool selection work in AURA?
24. Why is tool schema validation important?
25. What is sequential tool execution?
26. How does conditional execution differ from sequential execution?
27. What is a multi-step agentic workflow?
28. How does conversation history influence planning?
29. How are tool execution failures handled?

## 5. Retrieval-Augmented Generation

30. What is RAG?
31. Why is document chunking necessary?
32. What are text embeddings?
33. What is vector storage?
34. How does semantic search work?
35. What is retrieval ranking?
36. Why is context construction important?
37. What is source attribution?
38. Does source attribution guarantee that every generated claim is correct?

## 6. Testing and Validation

39. Why does AURA use Pytest?
40. What is the difference between unit and integration testing?
41. How do you validate an MCP workflow?
42. How do you test multi-step agent execution?
43. What was the recorded final regression result?

## 7. Design and Limitations

44. Why does AURA use JSON for conversation storage?
45. What responsibilities belong to the Streamlit UI?
46. Which agent and RAG features remain backend demonstrations?
47. What are the limitations of prompt-based tool selection?
48. What would be required to make AURA production-ready?

---

**Document Status:** Completed  
**Project:** AURA – AI Unified Reasoning Assistant