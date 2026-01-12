# Character Backstory Causal Validation

## Overview

The model takes as input a **complete long-form novel** (100k+ words) and a **newly written hypothetical backstory** for one of its main characters. The novel is ingested in full without summarization and stored using Pathway, split into overlapping semantic chunks and indexed in vector memory. The backstory is broken into structured claims about early life, beliefs, fears, motivations, and assumptions. For each claim, the system retrieves evidence from across the entire novel and analyzes whether the character's later actions, decisions, and outcomes can **logically arise from that proposed past**.

Using constraint-based and causal reasoning, the model checks not just for direct contradictions but for **deeper narrative incompatibilities**—such as whether the future behavior would require a different past.

## Core Principle: Deep Narrative Incompatibility vs Surface Similarity

**Traditional Approach (Avoided):**
- Match keywords between backstory and story
- Look for local semantic similarity
- Surface-level plausibility checks
- Miss long-range causal dependencies

**Our Approach (Implemented):**
- Decompose backstory into structured causal claims
- Retrieve evidence from across the **entire novel** (no summarization)
- Check if character's later actions, decisions, and outcomes can **logically arise** from proposed past
- Detect **deep narrative incompatibilities**: whether future behavior would require a different past
- Binary decision grounded in **actual narrative**, not surface plausibility

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  INPUT: Full Novel + Hypothetical Character Backstory      │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 1: Novel Ingestion via Pathway                       │
│  • Overlapping semantic chunks                             │
│  • Preserves paragraph structure                           │
│  • Creates vector memory for retrieval                     │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 2: Atomic Claim Decomposition                        │
│  • Early life events (formative experiences)               │
│  • Beliefs (worldviews, convictions)                       │
│  • Fears (anxieties, traumas)                              │
│  • Motivations (driving goals, desires)                    │
│  • Assumptions (implicit expectations)                     │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 3: Cross-Novel Retrieval                             │
│  • For each claim, retrieve relevant story passages        │
│  • Search spans entire narrative (not just local context)  │
│  • Top-k retrieval with semantic similarity                │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 4: Constraint-Based Causal Evaluation                │
│  • Check behavioral compatibility                          │
│  • Validate decision consistency                           │
│  • Verify outcome plausibility                             │
│  • Assess temporal causality                               │
│  Score: -1 (impossible) to +1 (compatible)                 │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 5: Global Aggregation with Contradiction Veto        │
│  • Strong conflicts → Backstory is causally IMPOSSIBLE     │
│  • No conflicts → Story remains causally CONSISTENT        │
│  • Weighted aggregation (contradictions weighted 3x)       │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│  OUTPUT: Binary Consistency (0/1) + Verbatim Evidence      │
│  • 1 = Backstory can produce observed events               │
│  • 0 = Backstory contradicts character behavior/outcomes   │
│  • Evidence: Exact story excerpts justifying decision      │
└─────────────────────────────────────────────────────────────┘
```

## Example: Deep Narrative Incompatibility Detection

### Hypothetical Backstory Claim
> "Sarah grew up in a wealthy family and never experienced financial hardship."

### Observed Novel Event  
> "Sarah worked three part-time jobs to pay for college, often skipping meals to save money."

### Deep Incompatibility Analysis
- **Question**: Can the character's later actions (extreme frugality, multiple jobs, skipping meals) logically arise from the proposed past (wealthy upbringing)?
- **Analysis**: This future behavior would **require a different past**—specifically, early financial struggle or trauma
- **Verdict**: **DEEP INCOMPATIBILITY** (-1.0 score)
- **Reasoning**: The observed survival-level frugality cannot logically arise from a wealthy background without intervening trauma (not mentioned in backstory). The future behavior requires formative experiences of scarcity.

### Alternative Backstory Claim
> "Sarah grew up in a struggling working-class family where money was always tight."

### Same Novel Event
> "Sarah worked three part-time jobs to pay for college, often skipping meals to save money."

### Causal Sufficiency Analysis
- **Question**: Can these later actions logically arise from this proposed past?
- **Analysis**: ✓ The future behavior can naturally arise from formative financial hardship
- **Verdict**: **LOGICALLY ARISES** (+0.8 score)
- **Reasoning**: Early experiences of scarcity causally explain learned frugality patterns, strong work ethic, and comfort with financial sacrifice.

## Key Differentiators

### 1. **Complete Novel Ingestion**
- Ingests entire novels (100k+ words) **without summarization**
- Full-text Pathway storage with overlapping semantic chunks
- Vector memory enables retrieval of any narrative moment

### 2. **Structured Claim Decomposition**
- Breaks backstory into structured claims
- Focus on: early life, beliefs, fears, motivations, assumptions about the world
- Each claim tested against evidence from across entire novel

### 3. **Deep Incompatibility Detection**
- Not just direct contradictions
- Checks if future behavior would **require a different past**
- Detects when observed actions cannot logically arise from proposed backstory
- Identifies missing causal prerequisites in the backstory

### 4. **Grounded in Actual Narrative**
- Decision justified with **short, verbatim evidence excerpts**
- Evidence drawn from actual novel text, not generated summaries
- Ensures reasoning is based on real narrative moments, not surface plausibility

## Claim Types and Causal Influence

| Claim Type | What It Captures | Causal Influence On |
|-----------|------------------|---------------------|
| **Event** | Early life experiences, formative moments | Skills, knowledge, worldview |
| **Belief** | Core convictions, worldviews | Decision-making, moral choices |
| **Fear** | Anxieties, traumas, phobias | Risk assessment, avoidance behaviors |
| **Motivation** | Driving goals, desires | Life choices, career paths |
| **Assumption** | Implicit expectations about the world | Surprise reactions, adaptability |
| **Relationship** | Key formative relationships | Trust patterns, social behaviors |
| **Ability** | Training, skills, capabilities | Success/failure in challenges |

## Validation Approach

The system validates compatibility through multiple constraint checks:

1. **Behavioral Compatibility**: Do actions align with beliefs/motivations?
2. **Temporal Causality**: Does the timeline make sense?
3. **Decision Consistency**: Do choices reflect stated fears/goals?
4. **Outcome Plausibility**: Do results match abilities/training?
5. **Contradiction Detection**: Any impossible conflicts?

## Output Format

### Binary Decision
- **1 (Consistent)**: Backstory can causally produce observed events
- **0 (Inconsistent)**: Backstory contradicts character behavior/outcomes

### Verbatim Evidence
- Exact excerpts from novel justifying decision
- 1-2 sentence excerpts, max 200 characters
- Supports traceability and interpretability

## Use Cases

- **Novel Consistency Checking**: Validate character arcs align with backstory
- **Fanfiction Validation**: Check if alternate backstories remain plausible
- **Narrative Design**: Test if character backgrounds produce desired story events
- **Plot Hole Detection**: Find causal inconsistencies in character development

## Technical Implementation

- **Framework**: Pathway for long-context ingestion
- **Embeddings**: sentence-transformers/all-MiniLM-L6-v2 (384-dim)
- **Retrieval**: Top-k semantic similarity with relevance scoring
- **Reasoning**: Rule-based constraint checking + optional LLM scoring
- **Aggregation**: Weighted averaging with contradiction veto (3x weight)

## Why This Matters

Traditional NLP systems struggle with:
- **Long-range dependencies** (events 50k words apart)
- **Causal reasoning** (not just similarity)
- **Narrative coherence** (story-level structure)

This system addresses these challenges by:
- ✅ Processing entire novels without truncation
- ✅ Reasoning over causal relationships, not keywords
- ✅ Validating long-term narrative consistency
- ✅ Providing evidence-grounded explanations
