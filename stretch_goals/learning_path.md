# Challenge 1: Personalized Learning Path

Design document for a system that creates adaptive, personalized learning experiences for financial metrics education.

---

## Overview

A personalized learning path feature that assesses user knowledge, identifies gaps based on their role, and creates a tailored curriculum that evolves with their progress.

---

## 1. Knowledge Level Assessment

### Initial Assessment Approach

**Quick Quiz (5-7 questions)**

Rather than lengthy tests, use a branching quiz that adapts based on answers:

```
Q1: "What does MRR stand for?"
    ├── Correct → Skip basic revenue questions, ask about calculation
    └── Incorrect → Start with revenue fundamentals

Q2: "If CAC is $500 and LTV is $1,500, is this healthy?"
    ├── Correct with reasoning → Advanced user track
    ├── Correct without reasoning → Intermediate track
    └── Incorrect → Beginner track
```

**Assessment Dimensions:**

| Dimension | How to Assess |
|-----------|---------------|
| Terminology familiarity | Multiple choice definitions |
| Calculation ability | Given inputs, calculate outputs |
| Interpretation skills | "What does this number mean?" |
| Strategic thinking | "What would you do to improve?" |

### Scoring Model

```python
assessment_result = {
    "overall_level": "beginner|intermediate|advanced",
    "category_scores": {
        "revenue": 0.7,        # 70% proficient
        "profitability": 0.3,  # 30% - gap identified
        "unit_economics": 0.8,
        "cash_flow": 0.2       # Major gap
    },
    "strengths": ["unit_economics", "revenue"],
    "gaps": ["cash_flow", "profitability"]
}
```

---

## 2. User Information Collection

### User Profile Data

**Essential (collected at onboarding):**

| Field | Options | Purpose |
|-------|---------|---------|
| Role | Founder, CFO, Operator, Investor | Determines metric priority |
| Experience | First-time founder, Serial entrepreneur, Corporate background | Adjusts complexity |
| Company Stage | Idea, Pre-revenue, Early, Growth, Mature | Relevance filtering |
| Industry | SaaS, E-commerce, Marketplace, Services | Benchmark customization |

**Progressive (collected through interaction):**

- Questions asked -> Topic interest signals
- Time spent on explanations -> Comprehension indicators
- Follow-up question patterns -> Confusion detection
- Quiz performance -> Knowledge validation

### Role-Based Metric Priority

```yaml
Founder:
  must_know:
    - MRR, ARR, Growth Rate
    - Burn Rate, Runway
    - CAC, LTV
  should_know:
    - Gross Margin, EBITDA
    - Payback Period
  nice_to_know:
    - Working Capital

CFO:
  must_know:
    - All metrics at deep level
    - Calculation methodology
    - Benchmark comparisons
  focus:
    - Accuracy and precision
    - Board-ready explanations
```

---

## 3. Curriculum Structure

### Learning Modules

**Module Template:**

```yaml
module:
  id: "unit_economics_101"
  title: "Understanding Unit Economics"
  prerequisites: ["revenue_basics"]
  metrics: ["cac", "ltv", "ltv_cac_ratio", "payback_period"]
  lessons:
    - concept: "What is CAC?"
      type: definition
      duration: 3min
    - concept: "Calculating CAC"
      type: interactive_calculation
      duration: 5min
    - concept: "CAC by Channel"
      type: advanced_concept
      duration: 4min
    - concept: "Practice"
      type: quiz
      duration: 5min
  completion_criteria:
    quiz_score: 0.7
    all_concepts_viewed: true
```

### Adaptive Path Algorithm

```python
def generate_learning_path(user_profile, assessment):
    path = []
    
    # 1. Start with biggest gaps relevant to role
    priority_gaps = prioritize_by_role(
        assessment['gaps'], 
        user_profile['role']
    )
    
    # 2. Add prerequisite modules
    for gap in priority_gaps:
        prereqs = get_prerequisites(gap)
        path.extend(prereqs)
        path.append(gap)
    
    # 3. Interleave practice and new content
    path = add_spaced_repetition(path)
    
    # 4. Adjust complexity based on level
    path = adjust_complexity(path, assessment['overall_level'])
    
    return deduplicate(path)
```

### Sample Path for "Pre-Revenue Founder"

```
Week 1: Revenue Foundations
  ├── What is MRR? (definition + analogy)
  ├── MRR vs ARR (comparison)
  ├── Quiz: Revenue Basics
  └── Real-world example: Tracking your first revenue

Week 2: Survival Metrics
  ├── Understanding Burn Rate
  ├── Calculating Runway
  ├── Quiz: Cash Management
  └── Interactive: "How long can you survive?"

Week 3: Customer Economics
  ├── CAC Deep Dive
  ├── LTV and Why It Matters
  ├── The Golden Ratio: LTV:CAC
  ├── Quiz: Unit Economics
  └── Case Study: When CAC Goes Wrong

Week 4: Putting It Together
  ├── Metrics Dashboard Review
  ├── Identifying Your Weak Spots
  ├── Final Assessment
  └── Personalized Next Steps
```

---

## 4. Learning Effectiveness Metrics

### Tracking Metrics

| Metric | Definition | Target |
|--------|------------|--------|
| **Completion Rate** | % of started modules completed | > 70% |
| **Quiz Pass Rate** | % passing with ≥70% score | > 80% |
| **Retention Score** | Performance on spaced repetition quizzes | > 60% |
| **Time to Mastery** | Days from start to proficiency | < 30 days |
| **Engagement Score** | (questions asked + time spent) / sessions | Improving trend |
| **Applied Learning** | Correct answers using real context | > 50% |

### Progress Visualization

```
Your Learning Journey
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Revenue Metrics     ████████████░░ 85%
Profitability       ████████░░░░░░ 60%
Unit Economics      ██████████████ 100% ✓
Cash Flow           ██████░░░░░░░░ 45%

Current Module: Understanding Burn Rate
Next Up: Runway Calculation

5-day streak! Keep it up!
```

### Adaptive Adjustments

**If struggling (< 50% quiz score):**
1. Offer simpler analogies
2. Reduce content complexity
3. Add more practice problems
4. Slow down pacing

**If excelling (> 90% quiz score):**
1. Skip basic modules
2. Introduce edge cases
3. Add cross-metric challenges
4. Accelerate pacing

---

## 5. Implementation Architecture

### Database Schema

```sql
-- User learning state
CREATE TABLE user_learning_state (
    user_id UUID PRIMARY KEY,
    current_level VARCHAR(20),
    category_scores JSONB,
    completed_modules TEXT[],
    current_module_id VARCHAR(50),
    streak_days INT,
    last_activity TIMESTAMP
);

-- Module progress
CREATE TABLE module_progress (
    user_id UUID,
    module_id VARCHAR(50),
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    quiz_scores FLOAT[],
    time_spent_seconds INT,
    PRIMARY KEY (user_id, module_id)
);

-- Spaced repetition schedule
CREATE TABLE review_schedule (
    user_id UUID,
    metric_id VARCHAR(50),
    next_review_at TIMESTAMP,
    interval_days INT,
    ease_factor FLOAT
);
```

### API Endpoints

```
POST /api/assessment/start      # Begin initial assessment
POST /api/assessment/answer     # Submit quiz answer
GET  /api/learning/path         # Get personalized path
GET  /api/learning/next-lesson  # Get next content
POST /api/learning/complete     # Mark lesson complete
GET  /api/progress/dashboard    # Get progress summary
POST /api/review/check          # Spaced repetition check-in
```

---

## 6. Key Success Factors

1. **Quick Time-to-Value**: First lesson completed in < 5 minutes
2. **Low Friction**: Skip obvious content, focus on gaps
3. **Practical Application**: Real examples from user's industry
4. **Gamification**: Streaks, badges, progress bars
5. **Flexible Pacing**: Learn in 5-minute chunks or deep dives

---

## Technical Requirements

- **Storage**: User progress, quiz scores, learning history
- **Scheduling**: Spaced repetition notifications
- **Analytics**: Learning effectiveness tracking
- **A/B Testing**: Compare curriculum variations
