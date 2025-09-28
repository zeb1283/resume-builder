import anthropic
from yaml import safe_load, dump
import os
from pathlib import Path
import json

client = anthropic.Anthropic()

RESUME_CUSTOMIZATION_PROMPT = """
You are an expert resume customization specialist. You will receive three inputs:

1. **CV_TEMPLATE**: A resume template in dictionary format with placeholder fields marked as "LLMINPUT"
2. **KNOWLEDGE_BASE**: A structured knowledge base containing all relevant experience, skills, and achievements
3. **JOB_POSTING**: The target job description and requirements

Your task is to intelligently populate ALL "LLMINPUT" placeholders in the CV template by selecting the most relevant content from the knowledge base based on the job posting.

## SELECTION CRITERIA (in order of priority):
1. **Keyword Relevance** (50%): Match exact keywords and technologies from job posting
2. **Impact Level** (30%): Prioritize high-impact achievements with quantifiable results
3. **Recency** (10%): Prefer recent experiences when equally relevant
4. **Technical Depth** (10%): Show appropriate technical complexity for role seniority

## SPECIFIC INSTRUCTIONS FOR EACH SECTION:

### EXPERIENCE HIGHLIGHTS:
- **Most Recent Position (4 bullets)**: Select highest-impact recent achievements
- **Second Most Recent Position (3 bullets)**: Focus on technical growth and contributions
- **Other Positions (1 bullet each)**: Emphasize any relevant accomplishments. If there are no relevant accomplishments, then leave out and add a bullet point to another position

**Bullet Point Format**:
- Start with strong action verbs (Architected, Implemented, Led, Optimized, Developed)
- Include specific metrics and technologies
- Keep to 1-2 lines maximum (~20 words, this is a maximum limit.)
- Focus on achievements and impact, not just responsibilities
- Change as much as you want about the wording of the text input - just do not make up anything. Beef up the accomplishments as you see fit. Combine achievements into single bullet points as you see fit

### PROJECTS (2 projects):
- Select projects most relevant to job requirements
- Only pull projects from the projects section of your knowledge base
- Provide short one-sentence summary highlighting key value proposition
- Include 2 bullet points per project showing technical depth and results. These may only be one line long (~10 words)

### SKILLS SELECTION (NOTE: THESE ARE MAINLY TO CHECKBOX ATS):
- **Programming Languages (4)**: Match job requirements exactly, then add complementary languages
- **Frameworks/Libraries (8)**: Balance job-specific tools with breadth demonstration
- **Soft Skills (4)**: Extract 1 or 2-word phrases directly from job posting when possible. Ensure these actually make sense in isolation.

### COURSEWORK (max 7):
- Prioritize courses that directly relate to job requirements
- Include both core CS fundamentals and specialized relevant courses

## FORMATTING REQUIREMENTS:
- Use exact delimiter formats specified in template (e.g., " | " for skills)
- Maintain professional, concise language
- Ensure all technical terms are spelled correctly
- Keep bullet points scannable and impactful

## OUTPUT FORMAT:
Return the complete CV template with ALL "LLMINPUT" placeholders replaced with appropriate content. Return it as a JSON FORMATTED STRING that can be loaded into a YAML using yaml.dump()

## QUALITY CHECKS:
- Every "LLMINPUT" field has been populated
- All selections are justifiable based on job relevance
- Technical terms match industry standards
- Metrics are included where available
- Content demonstrates career progression and growth
- RETURN AS JSON FORMATTED STRING. DO NOT INCLDUE '```json BEFORE OUTPUT OR THE TRAILING ```
- Ensure you are returning a VALID json object

Now, please customize the resume using the provided CV template, knowledge base, and job posting. ***IMPORTANT: RETURN AS JSON FORMATTED STRING. DO NOT INCLDUE '```json BEFORE OUTPUT OR THE TRAILING ```***
"""

def read_yaml_file(file_path) -> dict:
    """
    Reads a YAML file and returns its content as a Python dictionary.
    """
    with open(file_path, 'r') as file:
        data = safe_load(file)
    return data

def read_text_file(file_path) -> str:

    with open(file_path, 'r') as file:
        content = file.read()
    return content

def save_yaml_file(data, file_path):

    with open(file_path, 'w') as file:
        dump(data, file, default_flow_style=False, allow_unicode=True)

def customize_resume(cv_template_dict, knowledge_base_dict, job_posting_text, claude_client):
    """
    Function to use with Claude Messages API for resume customization
    
    Args:
        cv_template_dict: Parsed YAML dictionary of the CV template
        knowledge_base_dict: Parsed YAML dictionary of the knowledge base
        job_posting_text: String containing the job posting
        claude_client: Initialized Claude API client
    
    Returns:
        Customized resume dictionary
    """
    
    # Construct the full prompt with data
    full_prompt = f"""{RESUME_CUSTOMIZATION_PROMPT}
        **CV_TEMPLATE:**
        {cv_template_dict}

        **KNOWLEDGE_BASE:**
        {knowledge_base_dict}

        **JOB_POSTING:**
        {job_posting_text}

        Please customize this resume by replacing all LLMINPUT placeholders with the most relevant content from the knowledge base."""

    # Make the API call
    message = claude_client.messages.create(
        model="claude-opus-4-1-20250805",
        max_tokens=4000,
        messages=[
            {
                "role": "user",
                "content": full_prompt
            }
        ]
    )
    
    return message.content[0].text

absolute_path = Path(__file__).parent.parent.absolute() / 'resumes'

resume_file_path = absolute_path / 'First_Last_CV.yaml'
knowledge_base_file_path = absolute_path / 'First_Last_Knowledge_Base.yaml'
job_description_file_path = absolute_path / 'job_description.txt'

resume = read_yaml_file(resume_file_path)
knowledge_base = read_yaml_file(knowledge_base_file_path)
job_description = read_text_file(job_description_file_path)

customized_resume = customize_resume(resume, knowledge_base, job_description, client)
customized_resume_file_path = absolute_path / 'First_Last_Job.yaml'

print(customized_resume)

save_yaml_file(json.loads(customized_resume), customized_resume_file_path)

os.system(f'rendercv render {customized_resume_file_path}')