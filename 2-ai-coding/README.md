@'
# Online Course Recommender

## Objective

To build an AI-powered web application that recommends relevant online courses based on a user's interests, skill level, and learning goals using Python, Streamlit, and Generative AI APIs.

## Activities Completed

### 1. AI-Assisted Application Design & Code Generation

- Used Generative AI to scaffold the application structure and recommendation logic.
- Designed prompts to extract user intent (topic, difficulty level, and goals) and generate tailored course suggestions.
- Refined AI-generated code to improve output formatting and user interaction.

### 2. Program Developed

**Program: AI Online Course Recommender**

- Built an interactive web interface using Streamlit for entering learning preferences and displaying recommendations.
- Integrated the Groq API with an LLM to analyze user queries and generate structured course recommendations with explanations.
- Added input controls for topic, skill level, and learning preferences to personalize results.
- Displayed recommended courses along with difficulty level, key topics covered, and reasons why each course fits the user.

### 3. Bug Identification and Fixing

During development and testing, I encountered and resolved common integration and runtime issues:

- Missing Python dependencies (`streamlit`, `groq`) in the local environment.
- Invalid or missing API key configuration in environment variables.
- Unstructured or inconsistent LLM text responses that required prompt refinement.
- Empty or vague user inputs causing generic recommendations.

*Note: Add the exact bug you encountered (e.g., an API key error, module import error, or response parsing issue) and how you fixed it here.*

## Tools and Technologies Used

- Python
- Streamlit
- Groq API
- Large Language Models (LLMs)
- Prompt Engineering
- Visual Studio Code

## Skills Learned

- Building interactive AI web apps with Streamlit
- Integrating LLM APIs (Groq) into Python applications
- Prompt engineering for structured and relevant recommendations
- Debugging environment, dependency, and API runtime errors
- Input validation and output formatting

## Learning Outcome

Through this project, I learned how to combine a lightweight Python UI framework with an LLM API to build a practical recommendation tool. I understood how prompt design directly affects recommendation quality and why grounding outputs and validating user inputs are necessary for reliable results.

## Conclusion

Generative AI accelerates building personalized recommendation applications, while clear prompt structure, proper API error handling, and iterative testing ensure accurate and useful outputs for learners.
'@ | Set-Content -Path "2-ai-coding.md" -Encoding utf8; code "2-ai-coding.md"