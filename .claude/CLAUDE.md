# CLAUDE.md

This project builds a data extraction pipeline for Mandi/Garo climate-related Indigenous knowledge.

Always follow the extraction rules in `docs/extraction-criteria.md`, but do not re-read that file unless:
- the task explicitly asks you to update extraction rules
- validation logic depends on the full criteria
- you are unsure about an extraction rule

For normal coding tasks, use the summarized rules below.

Do not scan large files, full documents, or the whole repository unless needed for the current task. Prefer reading only the files directly relevant to the requested change.

## Summary Rules

Accept entries only if they are:
- specifically about the Mandi/Garo community in Bangladesh
- related to climate, environment, seasons, land, crops, plants, or agricultural adaptation
- observational or experiential
- useful for real decisions about farming, land, plants, weather, seasons, or environmental change

## Tacit Knowledge Priority

Tacit knowledge is preferred but not mandatory.

Prioritise lived experience, repeated observation, seasonal practice, farming activity, community transmission, and direct environmental interaction.

Do not infer tacit knowledge unless the source supports it.

When uncertain, reject the entry or mark confidence as Low.

## Allowed Knowledge Types

- Traditional environmental observations
- Seasonal forecasting practices
- Agricultural adaptation strategies
- Local indicators of climate variability

## Allowed Categories

- Rain Prediction
- Soil Assessment
- Crop Timing
- Flood Response
- Drought Response
- Plant Use
- Seasonal Observation
- Farming Adaptation

## Reject

Reject:
- other communities
- generic Bangladesh content
- methodology-only content
- academic frameworks
- political/land-rights content without climate knowledge
- generic statistics
- unrelated cultural or religious practices

## Scope Boundary

Do not build chatbot, embeddings, database, frontend, or fine-tuning yet.

Focus on the extraction pipeline foundation.