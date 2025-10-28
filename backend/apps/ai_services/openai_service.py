"""
OpenAI GPT-4 Integration for Math Arcade Platform
Handles worksheet generation, tutoring, and feedback
"""
from openai import OpenAI
from django.conf import settings
import json
import re
import logging

logger = logging.getLogger(__name__)


class OpenAIService:
    """
    Service class for OpenAI GPT-4 API integration
    """

    def __init__(self):
        api_key = settings.OPENAI_API_KEY
        if not api_key:
            logger.warning("OPENAI_API_KEY not set - AI features will not work")
            raise ValueError("OPENAI_API_KEY is required for AI services")

        # Initialize OpenAI client with minimal configuration
        self.client = OpenAI(api_key=api_key)
        self.model = "gpt-4-turbo-preview"  # or "gpt-4" for stable version

    def generate_worksheet_questions(self, topic, subtopic, difficulty, num_questions, keyboard_type):
        """
        Generate custom worksheet questions using GPT-4
        Tier 2 Feature (Learning)

        Args:
            topic: str - Main topic (e.g., "Fractions")
            subtopic: str - Specific subtopic (e.g., "Adding Fractions")
            difficulty: str - KS3 or KS4 level
            num_questions: int - Number of questions to generate
            keyboard_type: str - Type of keyboard needed

        Returns:
            dict with questions array
        """
        prompt = f"""Generate {num_questions} mathematics questions for UK curriculum students.

Topic: {topic}
Subtopic: {subtopic}
Difficulty Level: {difficulty} (Foundation - for students aged 11-16)
Keyboard Type: {keyboard_type}

IMPORTANT: For each question, provide:
1. Question text (in LaTeX format for mathematical notation)
2. Correct answer (in LaTeX format)
3. Step-by-step worked solution
4. 2-3 progressive hints

Format your response as JSON:
{{
    "questions": [
        {{
            "question_text": "What is \\\\frac{{2}}{{5}} + \\\\frac{{3}}{{4}}?",
            "question_latex": "\\\\frac{{2}}{{5}} + \\\\frac{{3}}{{4}} = ?",
            "correct_answer": "1\\\\frac{{3}}{{20}}",
            "correct_answer_latex": "\\\\frac{{23}}{{20}} = 1\\\\frac{{3}}{{20}}",
            "hints": [
                "First, find a common denominator for 5 and 4",
                "The common denominator is 20",
                "Convert: 2/5 = 8/20 and 3/4 = 15/20"
            ],
            "worked_solution": "Step 1: Find common denominator (20)\\nStep 2: Convert fractions\\nStep 3: Add and simplify",
            "worked_solution_steps": [
                {{"step": 1, "description": "Find common denominator", "latex": "\\\\text{{LCD}}(5,4) = 20"}},
                {{"step": 2, "description": "Convert fractions", "latex": "\\\\frac{{2}}{{5}} = \\\\frac{{8}}{{20}}, \\\\frac{{3}}{{4}} = \\\\frac{{15}}{{20}}"}},
                {{"step": 3, "description": "Add fractions", "latex": "\\\\frac{{8}}{{20}} + \\\\frac{{15}}{{20}} = \\\\frac{{23}}{{20}}"}},
                {{"step": 4, "description": "Convert to mixed number", "latex": "\\\\frac{{23}}{{20}} = 1\\\\frac{{3}}{{20}}"}}
            ],
            "points_value": 10
        }}
    ]
}}

Make questions appropriate for foundation-level students. Keep language simple and clear."""

        try:
            logger.info(f"Generating {num_questions} questions: {topic}/{subtopic}/{difficulty}")

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert UK mathematics teacher creating questions for KS3/KS4 foundation students. Always respond with valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=4000
            )

            content = response.choices[0].message.content
            result = self._parse_json_response(content)

            logger.info(f"Successfully generated {len(result.get('questions', []))} questions")
            return result

        except Exception as e:
            logger.error(f"AI generation failed: {str(e)}", exc_info=True)
            raise Exception(f"AI generation failed: {str(e)}")

    def get_tutoring_help(self, question, student_context="", user_tier="learning"):
        """
        Provide tutoring/explanation for a question
        Tier 2 Feature (Learning)

        Args:
            question: str - The question text
            student_context: str - Additional context about student's work
            user_tier: str - User's subscription tier

        Returns:
            dict - Structured tutoring response with explanation, visual, next_step
        """
        prompt = f"""You are a patient mathematics tutor helping a KS3/KS4 foundation student.

Question: {question}

{student_context}

Provide your response as JSON with these fields:
1. "explanation" - A simple, clear explanation of what the question asks (2-3 sentences, NO markdown formatting)
2. "visual" - A visual representation using text/unicode to illustrate the concept. For fractions, show multiple filled/empty shapes (like circles or squares) to represent the fraction visually, not just one slice
3. "next_step" - Specific next step guidance without giving away the answer
4. "emoji" - One relevant emoji for the topic

IMPORTANT FORMATTING RULES:
- Do NOT use markdown symbols like **, __, or #
- For LaTeX math, use plain LaTeX without escaping backslashes (use \\frac not \\\\frac)
- Write numbers and fractions using proper LaTeX notation
- Keep all text clear and simple

Example response format:
{{
    "explanation": "This question is asking us to find out what we get when we add two fractions, 3/7 and 2/7, together. Imagine you have a pizza cut into 7 equal slices, and you take 3 slices out, and then you get another 2 slices. How many slices do you have now?",
    "visual": "Let's visualize 3/7 + 2/7:\\n\\n3/7: ███▢▢▢▢  (3 filled out of 7 slices)\\n2/7: ██▢▢▢▢▢  (2 filled out of 7 slices)\\nTotal: █████▢▢  (5 filled out of 7 slices) = 5/7",
    "next_step": "First, notice that both fractions have the same denominator (7). When adding fractions with the same denominator, you can simply add the numerators together and keep the denominator the same. Try adding 3 + 2 to get the numerator of your answer.",
    "emoji": "🍕"
}}

Keep language simple and friendly. Use visual representations that show the whole (all slices), not just the parts being used."""

        try:
            logger.info(f"Generating tutoring help for question: {question[:50]}...")

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a friendly, patient math tutor who explains concepts clearly to students aged 11-16. Always respond with valid JSON. Be encouraging and supportive. Never use markdown formatting inside JSON strings."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=1000
            )

            content = response.choices[0].message.content
            result = self._parse_json_response(content)
            logger.info("Successfully generated tutoring help")
            return result

        except Exception as e:
            logger.error(f"AI tutoring failed: {str(e)}", exc_info=True)
            raise Exception(f"AI tutoring failed: {str(e)}")

    def analyze_student_answer(self, question, correct_answer, student_answer, question_type):
        """
        Analyze incorrect answer and provide detailed feedback
        Tier 3 Feature (Premium)

        Args:
            question: str - The question text
            correct_answer: str - Correct answer
            student_answer: str - Student's answer
            question_type: str - Type of question

        Returns:
            str - Detailed feedback in markdown
        """
        prompt = f"""You are analyzing a student's mathematics answer to provide constructive feedback.

Question: {question}
Correct Answer: {correct_answer}
Student's Answer: {student_answer}
Question Type: {question_type}

Analyze the student's work and provide:

1. **What went wrong** 🔍: Identify the specific misconception or error
2. **Why it's a common mistake** 💭: Explain why students often make this error
3. **How to fix it** ✅: Clear guidance on the correct approach
4. **Practice suggestion** 📚: What type of problems should they practice next
5. **Encouragement** ⭐: A positive note about what they did right (if anything)

Format your response in markdown with clear sections and emojis.
Keep language supportive and age-appropriate for 11-16 year olds."""

        try:
            logger.info(f"Analyzing student answer for question: {question[:50]}...")

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a supportive math teacher providing constructive feedback to help students learn from mistakes. Be encouraging but honest about errors."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=2000
            )

            result = response.choices[0].message.content
            logger.info("Successfully generated feedback")
            return result

        except Exception as e:
            logger.error(f"AI feedback failed: {str(e)}", exc_info=True)
            raise Exception(f"AI feedback failed: {str(e)}")

    def generate_personalized_practice(self, user_stats, weak_topics):
        """
        Generate targeted practice questions based on weak areas
        Tier 3 Feature (Premium)

        Args:
            user_stats: dict - User performance statistics
            weak_topics: list - Topics where user struggles

        Returns:
            dict with personalized questions
        """
        prompt = f"""Based on a student's performance data, create 5 targeted practice questions.

Student Performance:
{json.dumps(user_stats, indent=2)}

Weak Areas: {', '.join(weak_topics)}

Generate 5 practice questions that address these weak areas.
Follow the same JSON format as the worksheet generation.
Focus on topics where they struggle most.
Make questions slightly easier than their failed attempts to build confidence."""

        try:
            logger.info(f"Generating personalized practice for weak topics: {weak_topics}")

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a math teacher creating personalized practice questions based on student performance data. Target weak areas but build confidence with achievable questions."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=4000
            )

            content = response.choices[0].message.content
            result = self._parse_json_response(content)

            logger.info(f"Successfully generated {len(result.get('questions', []))} practice questions")
            return result

        except Exception as e:
            logger.error(f"AI practice generation failed: {str(e)}", exc_info=True)
            raise Exception(f"AI practice generation failed: {str(e)}")

    def parse_corbett_maths_worksheet(self, worksheet_url, topic, difficulty):
        """
        Parse Corbett Maths worksheet URL and extract questions
        Note: This would need actual PDF parsing or web scraping
        For now, this is a placeholder that generates similar questions

        Args:
            worksheet_url: str - URL to Corbett Maths worksheet
            topic: str - Topic name
            difficulty: str - Difficulty level

        Returns:
            dict with extracted questions
        """
        prompt = f"""Generate 10 mathematics questions similar to Corbett Maths worksheets.

Topic: {topic}
Difficulty: {difficulty}
Style: Corbett Maths format (clear, progressive difficulty, UK curriculum)

Create questions in the same JSON format as the worksheet generator.
Make them appropriate for UK GCSE foundation students."""

        try:
            logger.info(f"Generating Corbett Maths style questions: {topic}")

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are creating mathematics questions in the style of Corbett Maths - clear, well-structured UK GCSE questions."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.5,
                max_tokens=6000
            )

            content = response.choices[0].message.content
            result = self._parse_json_response(content)

            logger.info(f"Successfully generated {len(result.get('questions', []))} Corbett-style questions")
            return result

        except Exception as e:
            logger.error(f"Corbett worksheet parsing failed: {str(e)}", exc_info=True)
            raise Exception(f"Worksheet parsing failed: {str(e)}")

    def _parse_json_response(self, response_text):
        """
        Parse JSON from GPT-4 response
        Handles markdown code blocks and extracts JSON

        Args:
            response_text: str - Raw response from GPT-4

        Returns:
            dict - Parsed JSON data
        """
        # Extract JSON from markdown code blocks if present
        json_match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)
        if json_match:
            response_text = json_match.group(1)

        # Try to parse directly
        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            # If fails, try to find JSON-like structure
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(0))
            raise ValueError("Could not parse JSON from GPT-4 response")
