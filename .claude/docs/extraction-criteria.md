# Extraction Criteria

## Project Focus

This pipeline extracts climate-related Indigenous knowledge from source documents about the Mandi/Garo community in Bangladesh.

The goal is to produce clean, source-grounded JSON entries that can later support retrieval, evaluation, and chatbot responses.

The pipeline should be conservative. It is better to reject weak or vague content than to accept unsupported or hallucinated knowledge.

---

## Accepted Knowledge Types

The project accepts exactly four types of knowledge:

1. Traditional environmental observations
2. Seasonal forecasting practices
3. Agricultural adaptation strategies
4. Local indicators of climate variability

Do not create extra knowledge types.

---

## Acceptance Criteria

A knowledge entry must match **all** of the following:

1. The knowledge comes directly from or about the Mandi/Garo community in Bangladesh.
2. It relates to climate, environment, seasons, land, crops, plants, or agricultural adaptation.
3. It is experiential or observational — something the community knows, does, observes, practises, or uses.
4. It could help a community member make a real decision about farming, land, crops, plants, seasons, weather, or responding to environmental change.
5. It is specific enough to be meaningful as a standalone entry.

Preference: entries involving lived experience, observation, practice, or community transmission should be prioritised over general background facts.

---

## Tacit Knowledge Priority

Tacit knowledge is preferred but not mandatory.

The extractor should prioritise entries that show knowledge learned through lived experience, observation, practice, seasonal repetition, farming activity, elder/community transmission, or environmental interaction.

However, the extractor must not label something as tacit knowledge unless the source supports that interpretation.

If the source only states a fact about the community but does not show practice, observation, decision-making, or transmission, classify it as general traditional environmental knowledge rather than tacit knowledge.

Do not force vague content into the dataset just because tacit knowledge is rare.
When uncertain, mark the confidence as Low or reject the entry.

---

## Rejection Criteria

Remove or reject content that is:

- About any other community, such as fisherfolk, Hajong, Chakma, or general Bangladesh
- Pure taxonomy
- Pure methodology
- Pure academic framework
- Political or land-rights discussion with no climate/environment/agricultural knowledge content
- Generic national statistics
- Cultural practices unrelated to climate, agriculture, plants, land, seasons, or environmental change
- Purely religious rituals or celebrations with no environmental or agricultural relevance
- Literature review material
- Introductory background with no specific community knowledge
- Repetitive academic filler
- Vague generalisations that cannot stand alone

---

## Reading Priority

When processing a paper, prioritise:

- Results
- Findings
- Discussion
- Community observations
- Directly reported practices
- Reported knowledge from community members

Skip or deprioritise:

- Introduction
- Literature review
- Methodology
- Theoretical framework
- Conclusion, unless it contains specific extractable knowledge

---

## Checklist for Every Candidate Paragraph

For every paragraph or chunk, ask:

### 1. Community Specificity

Is this knowledge held, practised, observed, or used by the Mandi/Garo community specifically?

Reject if it is about:

- another community
- general Bangladesh
- Indigenous communities generally without specific Mandi/Garo connection

### 2. Domain Relevance

Does it relate to:

- environment
- climate
- seasons
- land
- crops
- plants
- agriculture
- rainfall
- drought
- floods
- soil
- farming adaptation
- environmental change

Reject if it is purely:

- social
- political
- economic
- religious
- methodological
- theoretical

### 3. Experiential or Observational Knowledge

Is it something the community:

- observes
- knows
- does
- practises
- predicts
- selects
- avoids
- adapts to
- responds to

Reject if it is only academic analysis about the community.

### 4. Practical Decision Value

Could a community member use this knowledge to make a real decision?

Examples:

- when to plant
- where to cultivate
- what crops or plants to use
- how to respond to drought
- how to respond to flood
- how to assess soil
- how to interpret weather or seasonal signs
- how to adapt farming practices

Reject if it has no practical decision value.

### 5. Standalone Specificity

Is the entry specific enough to be meaningful by itself?

Reject if it is vague, broad, or dependent on too much missing context.

---

## Observe-and-Respond Rule

For each accepted entry, ask:

> Does this knowledge describe something a person observes and then responds to?

If **yes**, fill:

- `context_of_use`
- `action_taken`
- `exceptions`

If **no**, write:

```json
"context_of_use": "not_applicable",
"action_taken": "not_applicable",
"exceptions": "not_applicable"