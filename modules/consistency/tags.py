"""Proposed construct tags for PASQ items, read from each item's wording.

The PASQ scoring key (which PAS factor an item reads, which option is which pole) is not in
the repository, so these tags describe what the wording asks about; they are not the key.
Tags for QCAE, RAADS-R and SOI-R items come from their documented subscales (sourced) plus
the constructs of the overlap groups they belong to (proposed), filled in by extract.build().
"""

PASQ_TAGS = {
    1: ["self_rated_intelligence"], 2: ["practical_vs_imaginative"], 3: ["friendship_breadth_vs_intimacy"],
    4: ["external_vs_own_schedule"], 5: ["deliberate_vs_impulsive_choice"], 6: ["sociability_with_strangers"],
    7: ["initiating_conversation"], 8: ["self_rated_intelligence"], 9: ["completing_tasks_vs_designing_plans"],
    10: ["dependence_vs_self_sufficiency"], 11: ["schedule_vs_group_readiness"],
    12: ["rote_vs_understanding_learning"], 13: ["ease_with_unfamiliar_people"], 14: ["joining_groups"],
    15: ["self_rated_intelligence"], 16: ["outward_vs_inward_attention"], 17: ["emotional_expressiveness"],
    18: ["rules_vs_feelings"], 19: ["rules_vs_feelings"], 20: ["first_impressions"],
    21: ["social_adaptiveness_vs_being_oneself"], 22: ["school_grades"], 23: ["perceived_intelligence_by_others"],
    24: ["sustained_study"], 25: ["artistic_disposition"], 26: ["technical_vs_humanities_interest"],
    27: ["ease_with_unfamiliar_people"], 28: ["social_adaptiveness_vs_being_oneself"], 29: ["school_grades"],
    30: ["social_energy"], 31: ["interest_in_others"], 32: ["habit_vs_flexibility"],
    33: ["detail_logic_vs_attention_to_feelings"], 34: ["reading_social_expectations"],
    35: ["reading_social_expectations"], 36: ["academic_confidence"], 37: ["emotional_closeness"],
    38: ["security_needs"], 39: ["technical_vs_humanities_interest"], 40: ["rules_vs_feelings"],
    41: ["ease_with_unfamiliar_people"], 42: ["social_versatility"], 43: ["self_rated_ability"],
    44: ["emotional_disclosure"], 45: ["outward_vs_inward_attention"], 46: ["rules_vs_feelings"],
    47: ["anger_arousal"], 48: ["social_role_performance"], 49: ["fear_of_rejection"],
    50: ["self_rated_intelligence"], 51: ["outward_vs_inward_attention"], 52: ["social_energy"],
    53: ["rules_vs_feelings"], 54: ["rules_vs_feelings"], 55: ["fear_of_rejection"], 56: ["fear_of_rejection"],
    57: ["school_grades"], 58: ["tolerance_of_solitude"], 59: ["action_vs_planning"],
    60: ["categorical_vs_situational_judgement"], 61: ["distractibility"], 62: ["public_speaking_ease"],
    63: ["social_influence"], 64: ["self_rated_intelligence"], 65: ["outward_vs_inward_attention"],
    66: ["ideas_vs_people"], 67: ["distractibility"], 68: ["emotional_reactivity"], 69: ["social_versatility"],
    70: ["social_versatility"],
}
