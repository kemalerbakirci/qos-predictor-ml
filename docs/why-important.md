# Why this project is important

This repository demonstrates a compact, practical pipeline that connects domain knowledge, synthetic data, explainable rules, and machine learning for IoT message reliability. It is valuable for several reasons:

1. Educational bridge between theory and practice

- Shows how simple, explainable rules can act as a strong baseline and labeling oracle for supervised learning.
- Demonstrates the full ML lifecycle: data generation, labeling, training, evaluation, and deployment (recommendation API).

2. Relevance to IoT and distributed systems

- MQTT QoS choices directly affect message delivery reliability, latency, bandwidth usage, and device power consumption.
- Embedded and IoT systems often have constrained resources; choosing the right QoS is a cost/benefit trade-off.

3. Interpretability and trust

- Using a Decision Tree enables simple human-readable explanations for decisions (the `ml_path` output).
- For safety-critical or cost-sensitive systems (e.g., sensor networks, industrial IoT), interpretability helps operators trust model outputs.

4. Reproducible experiments

- Synthetic generation ensures experiments are repeatable and parameterizable (sample counts, ranges, seeds).
- The repository layout encourages saving artifacts (models + metrics) for audit and analysis.

5. Rapid prototyping for research and productization

- Teams can swap the model, add more features, or connect to real telemetry with minimal changes.
- The repository is intentionally small so its easy to extend: add streaming inputs, online learning, or richer feature engineering.

How to use this as a learning resource

- Start with the rules engine (`src/qos_predictor/rules.py`) to understand the labeling logic.
- Use `src/qos_predictor/synth.py` to create datasets and experiment with edge cases.
- Train models and inspect `models/reports/metrics.json` to measure how well ML approximates the rule oracle.
- Use `recommend` to see both model output and an explanation path for single-sample diagnostics.

Possible real-world extensions

- Integrate with a message broker (MQTT) to run live A/B tests comparing rule vs ML routing.
- Add telemetry-based features (time-of-day, link-layer stats) and history windows per device.
- Implement model monitoring and drift detection for production deployments.

In short: this repo is a focused, practical example of applying explainable ML to an important IoT decision problem — its compact enough for teaching and robust enough for prototyping.
