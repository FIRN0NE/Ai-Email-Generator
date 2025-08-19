import os
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.exceptions import OutputParserException
import json
import re

class Chain:
    def __init__(self, api_key, model_name="llama3-8b-8192"):
        self.llm = ChatGroq(
            temperature=0.7,
            groq_api_key=api_key,
            model_name=model_name
        )
        self.json_parser = JsonOutputParser()

    def extract_jobs(self, cleaned_text):
        # Clean the text further if needed
        cleaned_text = self._clean_text(cleaned_text)
        
        prompt_extract = PromptTemplate.from_template(
            """
            ### SCRAPED TEXT FROM WEBSITE:
            {page_data}
            
            ### INSTRUCTION:
            The scraped text is from the career's page of a website.
            Extract ALL job postings and return them as a valid JSON array.
            
            Each job object should have these keys:
            - role: string (job title/position)
            - experience: string (required experience level)
            - skills: array of strings (required technical skills)
            - description: string (job description)
            
            If you can't find specific information for a field, use "Not specified".
            Only return VALID JSON (array of objects), no other text.
            """
        )
        
        chain_extract = prompt_extract | self.llm
        retries = 3
        
        for attempt in range(retries):
            try:
                res = chain_extract.invoke({"page_data": cleaned_text})
                # Try to parse the JSON directly first
                try:
                    # Look for JSON in the response
                    json_match = re.search(r'\[.*\]', res.content, re.DOTALL)
                    if json_match:
                        json_str = json_match.group(0)
                        return json.loads(json_str)
                    else:
                        # If no JSON found, try to parse normally
                        return self.json_parser.parse(res.content)
                except:
                    # If direct parsing fails, use the output parser
                    return self.json_parser.parse(res.content)
            except (OutputParserException, json.JSONDecodeError) as e:
                if attempt == retries - 1:
                    raise OutputParserException(f"Failed to parse jobs after {retries} attempts: {str(e)}")
                continue

    def write_mail(self, job, links, tone="formal", length="Medium"):
        # Adjust temperature based on tone
        temperature_map = {
            "formal": 0.3,
            "concise": 0.2,
            "friendly": 0.7,
            "enthusiastic": 0.8,
            "professional": 0.4
        }
        
        # Adjust model temperature temporarily
        original_temp = self.llm.temperature
        self.llm.temperature = temperature_map.get(tone, 0.5)
        
        # Determine length instructions
        length_instructions = {
            "Short": "Keep it very brief (under 100 words).",
            "Medium": "Write a balanced email (150-250 words).",
            "Long": "Provide comprehensive details (300+ words)."
        }
        
        prompt_email = PromptTemplate.from_template(
            """
            ### JOB DESCRIPTION:
            {job_description}

            ### RELEVANT PORTFOLIO LINKS:
            {link_list}

            ### INSTRUCTION:
            You are Muhammad Fajri Ramadhan, an AI & Data Scientist. 
            You specialize in AI-driven data analytics, blockchain insights, and predictive modeling.
            
            Write a {tone} cold email to the hiring manager or appropriate contact 
            about the job opening shown above. 
            
            {length_instruction}
            
            Key points to include:
            1. Introduce yourself and your expertise briefly
            2. Show genuine interest in the company and position
            3. Highlight how your AI and data science background matches their needs
            4. Reference specific portfolio examples from the links provided
            5. Include a call-to-action (request meeting, call, etc.)
            6. Professional closing with your name and title
            
            Make it personalized and avoid generic templates.
            Return only the email content, no subject line or other text.
            """
        )
        
        try:
            chain_email = prompt_email | self.llm
            res = chain_email.invoke({
                "job_description": str(job),
                "link_list": links,
                "tone": tone,
                "length_instruction": length_instructions.get(length, "")
            })
            return res.content
        finally:
            # Restore original temperature
            self.llm.temperature = original_temp

    def _clean_text(self, text):
        """Helper method to clean input text"""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove common HTML entities
        text = re.sub(r'&[a-z]+;', ' ', text)
        return text.strip()