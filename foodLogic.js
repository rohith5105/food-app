export const checkCompatibility = (inputData) => {
    const { food1, food2, age, season, time } = inputData;

    // Normalize inputs
    const f1 = food1.toLowerCase().trim();
    const f2 = food2.toLowerCase().trim();
    const s = season.toLowerCase().trim();
    const t = time.toLowerCase().trim();
    // Age could be used for minor adjustments if needed
    // const a = parseInt(age, 10);

    let score = 5; // 0 to 10 scale
    let reasonsWhy = [];
    let reasonsWhyNot = [];
    let alternatives = [];
    let status = "Medium";

    // --- Hardcoded Incompatible Combinations (Ayurveda/General Science inspiration) ---
    const badCombos = [
        { foods: ['milk', 'fish'], reason: "According to traditional Ayurveda, this combination is viruddha ahara (incompatible) and may cause skin issues.", impact: -5 },
        { foods: ['honey', 'ghee'], reason: "Equal quantities of honey and ghee are considered toxic in Ayurveda.", impact: -5 },
        { foods: ['milk', 'citrus'], reason: "Citrus curdles milk in the stomach, potentially causing digestive issues.", impact: -4 },
        { foods: ['fruit', 'yogurt'], reason: "Fruits generally digest faster than yogurt; combining them can cause fermentation.", impact: -2 },
        { foods: ['banana', 'milk'], reason: "This combo is heavy to digest and can dampen digestive fire (Agni).", impact: -2 },
        { foods: ['melon', 'water'], reason: "Melons should be eaten alone due to rapid digestion.", impact: -3 },
        { foods: ['tea', 'curd'], reason: "Tea and curd together can disrupt digestion due to conflicting potencies.", impact: -3 }
    ];

    // Check Bad Combos
    badCombos.forEach(combo => {
        if ((f1.includes(combo.foods[0]) && f2.includes(combo.foods[1])) ||
            (f1.includes(combo.foods[1]) && f2.includes(combo.foods[0]))) {
            score += combo.impact;
            reasonsWhyNot.push(combo.reason);
        }
    });

    // --- Time Based Rules ---
    if (t === 'night') {
        if (f1.includes('curd') || f2.includes('curd') || f1.includes('yogurt') || f2.includes('yogurt')) {
            score -= 3;
            reasonsWhyNot.push("Curd/Yogurt contributes to mucus formation and is hard to digest at night.");
            alternatives.push("Buttermilk (diluted) is a better option if you crave dairy.");
        }
        if (f1.includes('apple') || f2.includes('apple') || f1.includes('banana') || f2.includes('banana')) {
            score -= 1;
            reasonsWhyNot.push("Raw fruits at night can cause bloating or coldness depending on body type.");
        }
    }

    // --- Season Based Rules ---
    if (s === 'winter') {
        if (f1.includes('ice cream') || f2.includes('ice cream') || f1.includes('cold') || f2.includes('cold')) {
            score -= 3;
            reasonsWhyNot.push("Cold foods dampen the body's internal heat during winter.");
            alternatives.push("Hot chocolate or Warm Turmeric Milk.");
        }
    }
    if (s === 'summer') {
        if (f1.includes('spicy') || f2.includes('spicy') || f1.includes('chili') || f2.includes('chili')) {
            score -= 2;
            reasonsWhyNot.push("Excessively spicy food increases body heat, which is already high in summer.");
        }
    }

    // --- General Good Combos ---
    const goodCombos = [
        { foods: ['rice', 'dal'], reason: "A perfect complete protein combination.", impact: 3 },
        { foods: ['rice', 'lentil'], reason: "Complementary amino acids make this a complete protein.", impact: 3 },
        { foods: ['tomato', 'oil'], reason: "Fat (oil/butter) increases the absorption of Lycopene from tomatoes.", impact: 2 },
        { foods: ['turmeric', 'pepper'], reason: "Black pepper increases curcumin absorption by 2000%.", impact: 4 },
        { foods: ['iron', 'vitamin c'], reason: "Vitamin C helps engage iron absorption.", impact: 3 },
    ];

    goodCombos.forEach(combo => {
        if ((f1.includes(combo.foods[0]) && f2.includes(combo.foods[1])) ||
            (f1.includes(combo.foods[1]) && f2.includes(combo.foods[0]))) {
            score += combo.impact;
            reasonsWhy.push(combo.reason);
        }
    });

    // --- Default / Fallback ---
    if (reasonsWhy.length === 0 && reasonsWhyNot.length === 0) {
        if (score === 5) {
            // Neutral/Unknown
            score = 6;
            reasonsWhy.push("These foods are generally safe to consume together.");
        }
    }

    // --- Alternatives Logic (Simple) ---
    if (score < 4 && alternatives.length === 0) {
        alternatives.push("Fresh Fruits", "Green Salad", "Grilled Vegetables");
    }

    // Cap Score
    if (score > 10) score = 10;
    if (score < 0) score = 0;

    // Determine Level
    if (score >= 7) status = "High Compatibility";
    else if (score >= 4) status = "Medium Compatibility";
    else status = "Low Compatibility";

    return {
        level: status,
        score: score,
        pros: reasonsWhy,
        cons: reasonsWhyNot,
        alternatives: alternatives
    };
};

export const getFoodSuggestions = (criteria) => {
    const { season, time } = criteria;

    // Simple logic for demonstration
    // In a real app, this would be a much larger database

    let suggestions = [];
    let reason = "";

    if (season === 'summer') {
        if (time === 'day') {
            suggestions = ["Watermelon", "Cucumber Salad", "Coconut Water", "Mint Lemonade", "Curd Rice"];
            reason = "Hydrating and cooling foods are essential to beat the summer heat.";
        } else {
            suggestions = ["Light Khichdi", "Moong Dal Soup", "Steamed Vegetables", "Sweet milk at bedtime"];
            reason = "Easily digestible foods help cool the body down after a hot day.";
        }
    } else if (season === 'winter') {
        if (time === 'day') {
            suggestions = ["Sesame Seeds (Til)", "Jaggery (Gud)", "Bajra Roti", "Dates", "Ginger Tea"];
            reason = "Warming foods high in energy act as fuel against the cold.";
        } else {
            suggestions = ["Tomato Soup", "Turmeric Milk", "Roasted Root Vegetables", "Hot Almond Milk"];
            reason = "Warm, grounding fluids help maintain body temperature during cold nights.";
        }
    } else if (season === 'rainy') {
        suggestions = ["Ginger Tea", "Corn", "Roasted Chickpeas", "Light Soups (No leafy greens)"];
        reason = "Digestion is weakest in monsoon; avoid raw leafy greens and heavy oily foods.";
    } else {
        // Spring / Autumn - Balanced
        suggestions = ["Fresh Seasonal Fruits", "Sprouted Salads", "Whole Grains", "Honey water"];
        reason = "A balanced diet works best for transitional seasons.";
    }

    return {
        suggestions,
        reason
    };
};
