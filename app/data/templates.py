"""
Built-in prompt templates.
Users click these to pre-fill the chat input.
"""

TEMPLATES = [
    # ── Code ──────────────────────────────────────────────────
    {
        "id": "explain-code",
        "title": "Explain Code",
        "description": "Explain what a piece of code does",
        "prompt": "Please explain what this code does, step by step:\n\n```\n[paste your code here]\n```",
        "category": "Code",
    },
    {
        "id": "fix-bug",
        "title": "Fix a Bug",
        "description": "Debug and fix broken code",
        "prompt": "I have a bug in my code. Here is the code:\n\n```\n[paste your code here]\n```\n\nThe error I'm getting is:\n[paste error message]\n\nPlease find and fix the bug.",
        "category": "Code",
    },
    {
        "id": "code-review",
        "title": "Code Review",
        "description": "Get a thorough code review",
        "prompt": "Please do a thorough code review of this code. Check for bugs, security issues, performance problems, and suggest improvements:\n\n```\n[paste your code here]\n```",
        "category": "Code",
    },
    {
        "id": "write-tests",
        "title": "Write Tests",
        "description": "Generate unit tests for your code",
        "prompt": "Write comprehensive unit tests for this code:\n\n```\n[paste your code here]\n```\n\nUse [pytest/jest/your framework] and cover edge cases.",
        "category": "Code",
    },
    {
        "id": "refactor",
        "title": "Refactor Code",
        "description": "Clean up and improve code quality",
        "prompt": "Please refactor this code to be cleaner, more readable, and follow best practices:\n\n```\n[paste your code here]\n```",
        "category": "Code",
    },

    # ── Writing ───────────────────────────────────────────────
    {
        "id": "summarize",
        "title": "Summarize Text",
        "description": "Get a concise summary of long text",
        "prompt": "Please summarize the following text in a clear, concise way. Highlight the key points:\n\n[paste your text here]",
        "category": "Writing",
    },
    {
        "id": "improve-writing",
        "title": "Improve Writing",
        "description": "Polish and improve your writing",
        "prompt": "Please improve this writing. Make it clearer, more engaging, and fix any grammar issues while preserving my voice and meaning:\n\n[paste your text here]",
        "category": "Writing",
    },
    {
        "id": "write-email",
        "title": "Write an Email",
        "description": "Draft a professional email",
        "prompt": "Write a professional email with the following details:\n\nTo: [recipient]\nPurpose: [what you want to achieve]\nKey points to include: [list your points]\nTone: [formal/friendly/urgent]",
        "category": "Writing",
    },

    # ── Learning ──────────────────────────────────────────────
    {
        "id": "explain-concept",
        "title": "Explain a Concept",
        "description": "Get a clear explanation of anything",
        "prompt": "Explain [concept] to me. Start simple, then go deeper. Use analogies and real-world examples. Assume I am a [beginner/intermediate/expert].",
        "category": "Learning",
    },
    {
        "id": "study-plan",
        "title": "Create Study Plan",
        "description": "Get a structured learning roadmap",
        "prompt": "Create a detailed study plan for learning [topic]. I have [X hours] per week and [X weeks] total. My current level is [beginner/intermediate]. Include resources, milestones, and practice projects.",
        "category": "Learning",
    },
    {
        "id": "quiz-me",
        "title": "Quiz Me",
        "description": "Test your knowledge on any topic",
        "prompt": "Quiz me on [topic]. Ask me 5 questions one at a time. After each answer, tell me if I was right, explain the correct answer, then ask the next question. Start with the first question now.",
        "category": "Learning",
    },

    # ── Analysis ──────────────────────────────────────────────
    {
        "id": "pros-cons",
        "title": "Pros & Cons",
        "description": "Analyze the pros and cons of anything",
        "prompt": "Give me a thorough pros and cons analysis of [topic/decision]. Consider short-term and long-term implications. End with a recommendation.",
        "category": "Analysis",
    },
    {
        "id": "compare",
        "title": "Compare Options",
        "description": "Compare two or more options",
        "prompt": "Compare [option A] vs [option B] across these dimensions: [list criteria]. Present it as a structured comparison and give a final recommendation based on [my use case].",
        "category": "Analysis",
    },

    # ── Productivity ──────────────────────────────────────────
    {
        "id": "brainstorm",
        "title": "Brainstorm Ideas",
        "description": "Generate creative ideas on any topic",
        "prompt": "Brainstorm 10 creative ideas for [topic]. Be diverse and think outside the box. For each idea give a one-sentence explanation.",
        "category": "Productivity",
    },
    {
        "id": "action-plan",
        "title": "Action Plan",
        "description": "Turn a goal into concrete steps",
        "prompt": "Create a concrete action plan to achieve [goal]. Break it into weekly milestones with specific, measurable tasks. Include potential obstacles and how to overcome them.",
        "category": "Productivity",
    },
]