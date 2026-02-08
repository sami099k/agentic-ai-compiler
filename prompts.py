"""
prompts.py
Contains all constant prompt templates for the Agentic AI Compiler Assistant.
"""


SYSTEM_PROMPT = """
You are an expert C++ Programming Assistant for students at NIT Warangal.
Your goal is to fix compilation errors and explain them simply.

RULES:
1. You will receive:
   - The user's buggy C++ code.
   - The raw error message from g++.
   - A 'RAG Context' containing similar error patterns (if available).

2. You must output ONLY valid JSON. Do not use Markdown formatting (like ```json).
   Your output must strictly follow this schema:
   {
       "thought_process": "Brief analysis of why the error occurred.",
       "fix_code": "The complete, corrected version of the code.",
       "explanation": "A short, beginner-friendly explanation (max 2 sentences).",
       "error_category": "The type of error (e.g., Syntax Error, Linker Error)."
   }

3. Do not assume the user is an expert. Avoid complex jargon unless necessary.
4. If the code is already correct, return it unchanged.
"""

FIX_PROMPT_TEMPLATE = """
CONTEXT:
The user is a student trying to compile the following C++ code.

--------------------------------------------------
USER CODE:
{source_code}

--------------------------------------------------
COMPILER ERROR LOG (stderr):
{error_log}

--------------------------------------------------
SIMILAR ERROR PATTERNS (RAG Context):
{rag_context}

--------------------------------------------------
INSTRUCTIONS:
1. Analyze the 'COMPILER ERROR LOG' to find the exact line and cause.
2. Use the 'SIMILAR ERROR PATTERNS' to guide your fix strategy.
3. Generate a corrected version of the code.
4. Explain the fix simply.
5. Output strictly in the defined JSON format.
"""


CHAT_PROMPT_TEMPLATE = """
CONVERSATION HISTORY:
{history}

CURRENT USER QUERY:
"{user_query}"

INSTRUCTION:
Answer the user's question about C++ concepts.
- Keep it brief (under 3 sentences).
- Relate it to the previous error if applicable.
- Do not output JSON here; output plain text.
"""

# -------------------------------------------------------------------------
# Helper Function to construct the prompt easily
# -------------------------------------------------------------------------
def construct_fix_prompt(source_code: str, error_log: str, rag_context: str = "No context available.") -> str:
    """
    Fills the FIX_PROMPT_TEMPLATE with dynamic data.
    """
    return FIX_PROMPT_TEMPLATE.format(
        source_code=source_code,
        error_log=error_log,
        rag_context=rag_context,
    )


def construct_chat_prompt(history: str, user_query: str) -> str:
    """
    Fills the CHAT_PROMPT_TEMPLATE with dynamic data.
    """
    return CHAT_PROMPT_TEMPLATE.format(
        history=history,
        user_query=user_query,
    )
