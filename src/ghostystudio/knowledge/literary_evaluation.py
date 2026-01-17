"""
Literary Evaluation Knowledge Module

Comprehensive evaluation criteria for assessing narrative quality
based on academic literary analysis frameworks.
"""

# Evaluation dimensions with weights (must sum to 1.0)
EVALUATION_DIMENSIONS = {
    "structure": {
        "weight": 0.12,
        "name": "Narrative Structure",
        "description": "Adherence to chosen narrative framework (3-act, Hero's Journey, etc.)",
        "criteria": [
            "Clear beginning, middle, and end",
            "Identifiable inciting incident",
            "Well-defined turning points at act breaks",
            "Climax positioned appropriately (typically 75-85% through)",
            "Rising action builds tension logically",
            "Resolution provides closure"
        ],
        "excellent": "Masterful structure with surprising yet inevitable progression",
        "poor": "Meandering plot without clear direction or momentum"
    },

    "character_depth": {
        "weight": 0.12,
        "name": "Character Depth",
        "description": "Completeness and complexity of character psychology",
        "criteria": [
            "WANT: Clear external goal the character pursues",
            "NEED: Internal need they must fulfill (often opposite of want)",
            "FLAW: Character flaw that creates obstacles",
            "GHOST: Past wound that shaped their worldview",
            "LIE: False belief they hold at story start",
            "TRUTH: Realization they must reach",
            "MOTIVATION: Believable reasons for actions"
        ],
        "excellent": "Characters feel like real people with layered psychology",
        "poor": "Flat characters serving only plot function"
    },

    "character_arc": {
        "weight": 0.08,
        "name": "Character Arc",
        "description": "Transformation from beginning to end of story",
        "criteria": [
            "Character begins in state of incompleteness or false belief",
            "Events force confrontation with the lie",
            "Character faces choice between lie and truth",
            "Transformation is earned through struggle",
            "End state contrasts meaningfully with beginning"
        ],
        "excellent": "Profound, earned transformation that moves the audience",
        "poor": "Character unchanged or changes without justification"
    },

    "conflict_stakes": {
        "weight": 0.10,
        "name": "Conflict & Stakes",
        "description": "Quality and escalation of central conflict",
        "criteria": [
            "Clear antagonistic force (person, nature, society, self)",
            "Stakes are meaningful to protagonist and audience",
            "Conflict escalates throughout the story",
            "Consequences are irreversible",
            "Each act raises the stakes further",
            "Near-failure moments create genuine tension"
        ],
        "excellent": "Conflict creates white-knuckle tension with meaningful consequences",
        "poor": "Low stakes or easily resolved obstacles"
    },

    "theme_integration": {
        "weight": 0.08,
        "name": "Theme Integration",
        "description": "How theme is woven into narrative",
        "criteria": [
            "Theme expressed through character choices and consequences",
            "Theme is SHOWN, not TOLD (avoid moralizing)",
            "Multiple characters embody different aspects of theme",
            "Setting and imagery reinforce theme",
            "Theme statement emerges organically at climax"
        ],
        "excellent": "Theme resonates powerfully without being preachy",
        "poor": "Theme absent, forced, or explicitly stated"
    },

    "subtext": {
        "weight": 0.05,
        "name": "Subtext",
        "description": "What is communicated beneath the surface",
        "criteria": [
            "Characters have hidden agendas or unspoken feelings",
            "Dialogue says one thing but means another",
            "Actions contradict stated intentions",
            "Audience understands more than characters reveal",
            "Tension between text and subtext"
        ],
        "excellent": "Rich layers of meaning beneath every interaction",
        "poor": "Characters say exactly what they mean at all times"
    },

    "dialogue_quality": {
        "weight": 0.06,
        "name": "Dialogue Quality",
        "description": "Naturalism and effectiveness of spoken lines",
        "criteria": [
            "Each character has distinct voice/speech patterns",
            "Dialogue reveals character without exposition dumps",
            "Lines serve multiple purposes (advance plot AND reveal character)",
            "Avoids 'on the nose' dialogue",
            "Rhythm and interruption feel natural"
        ],
        "excellent": "Dialogue crackles with life and character",
        "poor": "Wooden, expository, or interchangeable voices"
    },

    "pacing": {
        "weight": 0.07,
        "name": "Pacing",
        "description": "Rhythm and flow of narrative",
        "criteria": [
            "Tension and release balanced appropriately",
            "Scene lengths vary for rhythm",
            "Slow moments earn their length",
            "Action sequences don't overstay welcome",
            "Appropriate for target duration/medium"
        ],
        "excellent": "Perfect rhythm that keeps audience engaged throughout",
        "poor": "Drags in places or rushes important moments"
    },

    "emotional_impact": {
        "weight": 0.08,
        "name": "Emotional Impact",
        "description": "Story's ability to evoke genuine feelings",
        "criteria": [
            "Emotional beats are set up properly (earn the payoff)",
            "Variety of emotions evoked",
            "Catharsis achieved at appropriate moments",
            "Emotional journey mirrors character arc",
            "Avoids manipulation through cheap tricks"
        ],
        "excellent": "Powerful emotional experience that lingers after story ends",
        "poor": "Emotionally flat or manipulative"
    },

    "originality": {
        "weight": 0.06,
        "name": "Originality",
        "description": "Freshness and creativity of concept/execution",
        "criteria": [
            "Avoids overused tropes without subversion",
            "Fresh perspective on familiar themes",
            "Surprising yet logical plot developments",
            "Unique character combinations or dynamics",
            "Creative use of setting or structure"
        ],
        "excellent": "Genuinely fresh take that surprises and delights",
        "poor": "Derivative, predictable, filled with clichés"
    },

    "visual_specificity": {
        "weight": 0.08,
        "name": "Visual Specificity",
        "description": "Detail level for AI video generation",
        "criteria": [
            "Physical descriptions include exact details (height, build, coloring)",
            "Costumes specified with colors and materials",
            "Distinguishing features for each character",
            "Settings described with concrete visual elements",
            "Consistent visual language throughout"
        ],
        "excellent": "Crystal-clear visual blueprint for every element",
        "poor": "Vague descriptions that leave visual interpretation open"
    },

    "world_coherence": {
        "weight": 0.05,
        "name": "World Coherence",
        "description": "Internal consistency of story world",
        "criteria": [
            "Rules of the world are established and followed",
            "Setting influences plot and character realistically",
            "Technology/magic level consistent",
            "Cultural elements believable and relevant",
            "No unexplained contradictions"
        ],
        "excellent": "Immersive, believable world that feels alive",
        "poor": "Inconsistent or convenient world-building"
    },

    "voice": {
        "weight": 0.03,
        "name": "Narrative Voice",
        "description": "Distinctiveness of storytelling perspective",
        "criteria": [
            "POV choice serves the story",
            "Narrative voice has personality",
            "Tone consistent with genre/content",
            "Language appropriate for target audience"
        ],
        "excellent": "Distinctive voice that enhances every scene",
        "poor": "Generic or inconsistent narrative voice"
    },

    "causality": {
        "weight": 0.06,
        "name": "Causality",
        "description": "Logical cause-and-effect chain of events",
        "criteria": [
            "Events follow logically from prior events",
            "Character decisions drive plot (not coincidence)",
            "No deus ex machina solutions",
            "Setups paid off, planted elements used",
            "Chekhov's gun principle respected"
        ],
        "excellent": "Every event feels inevitable in retrospect",
        "poor": "Coincidence-driven or unexplained plot turns"
    },

    "resolution": {
        "weight": 0.06,
        "name": "Resolution",
        "description": "Quality of story conclusion",
        "criteria": [
            "Main conflict fully resolved",
            "Character arc completed",
            "Subplots resolved (or deliberately left open)",
            "Thematic statement crystallized",
            "Satisfying emotional closure"
        ],
        "excellent": "Deeply satisfying conclusion that rewards investment",
        "poor": "Rushed, incomplete, or unsatisfying ending"
    }
}

# Scoring thresholds
SCORE_THRESHOLDS = {
    "excellent": {"min": 85, "max": 100, "verdict": "excellent", "action": "Proceed to production"},
    "good": {"min": 70, "max": 84, "verdict": "good", "action": "Proceed with minor notes"},
    "needs_improvement": {"min": 50, "max": 69, "verdict": "needs_improvement", "action": "Revise before proceeding"},
    "reject": {"min": 0, "max": 49, "verdict": "reject", "action": "Major structural revision required"}
}

# Genre-specific weight adjustments
GENRE_WEIGHT_ADJUSTMENTS = {
    "children": {
        # For children's content, reduce subtext/complexity, increase clarity
        "subtext": 0.02,
        "character_depth": 0.08,
        "emotional_impact": 0.10,
        "visual_specificity": 0.12
    },
    "thriller": {
        # For thrillers, increase conflict/pacing weights
        "conflict_stakes": 0.14,
        "pacing": 0.10,
        "subtext": 0.07
    },
    "drama": {
        # For drama, increase character/theme weights
        "character_depth": 0.15,
        "character_arc": 0.12,
        "theme_integration": 0.10
    }
}

# Evaluation prompt template for LLM
EVALUATION_PROMPT_TEMPLATE = """You are an expert literary critic and story analyst. Evaluate the following story against professional literary standards.

## STORY TO EVALUATE
Title: {title}
Logline: {logline}
Genre: {genre}
Structure: {structure_type}

## STORY CONTENT
{story_synopsis}

## CHARACTERS
{character_summaries}

## ACTS
{acts_summary}

---

## EVALUATION DIMENSIONS
For each dimension, provide:
1. A score from 0-100
2. A brief justification (1-2 sentences)
3. Specific suggestions for improvement (if any)

{dimensions_text}

---

## OUTPUT FORMAT
Return a JSON object with this exact structure:
```json
{{
  "overall_assessment": "Brief overall assessment of story quality",
  "dimensions": {{
    "structure": {{"score": 0, "justification": "", "suggestions": []}},
    "character_depth": {{"score": 0, "justification": "", "suggestions": []}},
    "character_arc": {{"score": 0, "justification": "", "suggestions": []}},
    "conflict_stakes": {{"score": 0, "justification": "", "suggestions": []}},
    "theme_integration": {{"score": 0, "justification": "", "suggestions": []}},
    "subtext": {{"score": 0, "justification": "", "suggestions": []}},
    "dialogue_quality": {{"score": 0, "justification": "", "suggestions": []}},
    "pacing": {{"score": 0, "justification": "", "suggestions": []}},
    "emotional_impact": {{"score": 0, "justification": "", "suggestions": []}},
    "originality": {{"score": 0, "justification": "", "suggestions": []}},
    "visual_specificity": {{"score": 0, "justification": "", "suggestions": []}},
    "world_coherence": {{"score": 0, "justification": "", "suggestions": []}},
    "voice": {{"score": 0, "justification": "", "suggestions": []}},
    "causality": {{"score": 0, "justification": "", "suggestions": []}},
    "resolution": {{"score": 0, "justification": "", "suggestions": []}}
  }},
  "top_strengths": ["strength1", "strength2", "strength3"],
  "critical_issues": ["issue1", "issue2"]
}}
```

Be rigorous but fair. Score based on the story's merit for its intended genre and audience.
"""

COMPARISON_PROMPT_TEMPLATE = """You are an expert literary critic. Compare these two stories and determine which is superior.

## STORY A: {title_a}
Logline: {logline_a}
Synopsis: {synopsis_a}

## STORY B: {title_b}
Logline: {logline_b}
Synopsis: {synopsis_b}

---

Compare across all dimensions and determine:
1. Which story is stronger overall
2. Key differences in quality
3. Why one is preferred over the other

Return JSON:
```json
{{
  "winner": "story_a" | "story_b" | "tie",
  "story_a_strengths": ["..."],
  "story_b_strengths": ["..."],
  "key_differences": ["..."],
  "recommendation": "Brief recommendation for which to proceed with and why"
}}
```
"""

def get_dimension_weights(genre: str | None = None) -> dict[str, float]:
    """Get evaluation weights, optionally adjusted for genre."""
    weights = {k: v["weight"] for k, v in EVALUATION_DIMENSIONS.items()}

    if genre and genre.lower() in GENRE_WEIGHT_ADJUSTMENTS:
        adjustments = GENRE_WEIGHT_ADJUSTMENTS[genre.lower()]
        for dim, new_weight in adjustments.items():
            if dim in weights:
                weights[dim] = new_weight

        # Renormalize to sum to 1.0
        total = sum(weights.values())
        weights = {k: v / total for k, v in weights.items()}

    return weights

def get_verdict(score: float) -> tuple[str, str]:
    """Get verdict and action based on score."""
    if score >= 85:
        return "excellent", "Proceed to production"
    elif score >= 70:
        return "good", "Proceed with minor notes"
    elif score >= 50:
        return "needs_improvement", "Revise before proceeding"
    else:
        return "reject", "Major structural revision required"

def format_dimensions_for_prompt() -> str:
    """Format dimensions as text for LLM prompt."""
    lines = []
    for key, dim in EVALUATION_DIMENSIONS.items():
        lines.append(f"### {dim['name']} (Weight: {dim['weight']*100:.0f}%)")
        lines.append(f"{dim['description']}")
        lines.append("Criteria:")
        for c in dim["criteria"]:
            lines.append(f"  - {c}")
        lines.append(f"Excellent: {dim['excellent']}")
        lines.append(f"Poor: {dim['poor']}")
        lines.append("")
    return "\n".join(lines)
