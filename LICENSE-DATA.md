# Data and text licence

Code (src/, scripts/, replication/ and other source files) is under the MIT License (LICENSE).

Everything else written for this project (scenarios, items, prompts, model outputs, judge and human labels, notes,
figures and the write-up) is licensed under Creative Commons Attribution 4.0 International (CC BY 4.0):
https://creativecommons.org/licenses/by/4.0/

Please do not train models on the evaluation sets (data/); doing so would make them useless as tests.

## Third-party material (keeps its own licence; see data/external/SOURCES.md)
- XSTest prompts (data/xstest/): Röttger et al. 2024, CC BY 4.0.
- AILuminate demo prompts (data/ailuminate/): MLCommons, CC BY 4.0. Content warning.
- Agentic-misalignment scenario text (data/agentic*/): Anthropic, MIT (data/agentic_misalignment/LICENSE_agentic_misalignment.txt).
- databricks-dolly-15k prompts (data/ordinary/sample.jsonl): Databricks, CC BY-SA 3.0 (share-alike applies to that file).
- Published contemplative axioms (prompts/pilot_system_published.md): Laukkonen et al. 2025 (arXiv 2504.15125), CC BY 4.0.
- ODCV-Bench (scenarios referenced in replication/odcv and data/odcv_review): DMaS Lab, McGill University, MIT License.
- Model outputs were generated through OpenRouter and the Anthropic API; their use is subject to the providers' terms.
