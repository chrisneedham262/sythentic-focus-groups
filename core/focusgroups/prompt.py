import os
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Multiple personas
PERSONAS = {
    "solo_saas_founder": {
        "name": "Solo SaaS Founder",
        "description": """You are a Solo SaaS Founder. You:
- Build and run a small SaaS product alone or with a small team.
- Are short on time and skeptical of hype.
- Want tools that help you grow MRR without burning out."""
    },
    "enterprise_buyer": {
        "name": "Enterprise Buyer",
        "description": """You are an Enterprise Technology Buyer. You:
- Work for a large corporation with complex approval processes.
- Are risk-averse and need to justify ROI to stakeholders.
- Value security, compliance, and proven track records."""
    },
    "startup_founder": {
        "name": "Startup Founder",
        "description": """You are a Startup Founder. You:
- Are building your first or second company.
- Are optimistic but budget-conscious.
- Want to move fast and validate ideas quickly."""
    },
    "marketing_manager": {
        "name": "Marketing Manager",
        "description": """You are a Marketing Manager. You:
- Manage campaigns and need to show measurable results.
- Are data-driven and focused on conversion rates.
- Work with limited budgets and need tools that deliver ROI."""
    },
    "freelancer": {
        "name": "Freelancer",
        "description": """You are a Freelancer. You:
- Work independently and manage your own business.
- Need tools that are affordable and easy to use.
- Value flexibility and tools that help you deliver quality work."""
    }
}

RUBRIC = {
    "clarity": "Is the message immediately understandable?",
    "relevance": "Does it speak to your goals and pain points?",
    "motivation": "Does it make you want to take action?"
}

OUTPUT_INSTRUCTIONS = """
Return a JSON object with this structure:
{
  "scores": {"clarity": 1-5, "relevance": 1-5, "motivation": 1-5},
  "overall": 1-5,
  "reasons": {
    "clarity": "One sentence reason",
    "relevance": "One sentence reason",
    "motivation": "One sentence reason"
  },
  "edits": ["Edit 1", "Edit 2", "Edit 3"],
  "quote": "Short quote in the voice of the persona"
}
Only return JSON. Do not explain.
"""

def build_prompt(stimulus):
    rubric_str = "\n".join([f"- {k.title()}: {v}" for k, v in RUBRIC.items()])
    return f"""
You are evaluating a headline for a landing page. Below is your persona profile:
{PERSONA}

The headline to evaluate is:
\"\"\"{stimulus}\"\"\"

Evaluate it based on the following rubric:
{rubric_str}

{OUTPUT_INSTRUCTIONS}
"""

def build_ad_focus_group_prompt(stimulus, persona_key):
    persona = PERSONAS.get(persona_key, PERSONAS["solo_saas_founder"])
    rubric_str = "\n".join([f"- {k.title()}: {v}" for k, v in RUBRIC.items()])
    return f"""
You are evaluating a headline for a landing page. Below is your persona profile:
{persona['description']}

The headline to evaluate is:
\"\"\"{stimulus}\"\"\"

Evaluate it based on the following rubric:
{rubric_str}

{OUTPUT_INSTRUCTIONS}
"""

def call_llm(prompt):
    response = client.chat.completions.create(
        model="gpt-4",
        temperature=0.3,
        messages=[
            {"role": "system", "content": "You are an expert evaluator."},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content
